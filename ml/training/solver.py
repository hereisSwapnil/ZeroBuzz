"""Train on indexed sparse rows and select the best deployable checkpoint."""

from collections import Counter
import math
import random
import re

from ml.features import extract_features, is_whitelisted_text


def encode(train, validation):
    rows = [sorted(extract_features(r["title"], r["text"])) for r in train]
    counts = Counter(f for row in rows for f in row)
    names = sorted(f for f, n in counts.items() if n >= 3 and not re.search(r"\d{3,}|swapnil", f))
    index = {f: i for i, f in enumerate(names)}
    idf = [1 + math.log((1 + len(train)) / (1 + counts[f])) for f in names]
    samples = []
    for row, item in zip(rows, train):
        active = [(index[f], idf[index[f]]) for f in row if f in index]
        samples.append((active, item["label"], item.get("corrected", False)))
    holdout = []
    for item in validation:
        title, text = item["title"], item["text"]
        if not is_whitelisted_text(title, text):
            indices = sorted(index[f] for f in extract_features(title, text) if f in index)
            holdout.append((indices, item["label"]))
    return names, counts, idf, samples, holdout


def compact(names, counts, idf, weights, limit=2500):
    scaled = [round(w * scale, 4) for w, scale in zip(weights, idf)]
    ranked = sorted(
        (i for i, w in enumerate(scaled) if abs(w) >= 0.0001),
        key=lambda i: abs(scaled[i]) * math.log1p(counts[names[i]]),
        reverse=True,
    )
    return {i: scaled[i] for i in ranked[:limit]}


def fit(train, validation, seed=42, epochs=30, patience=5):
    if not train or not validation:
        raise ValueError("Training and validation data are both required")
    names, counts, idf, samples, holdout = encode(train, validation)
    positives = sum(r["label"] for r in validation)
    rng = random.Random(seed)
    weights = [0.0] * len(names)
    bias = 0.0
    best = (-1, 0)
    best_epoch = 0
    for epoch in range(1, epochs + 1):
        rng.shuffle(samples)
        rate = 0.008 / math.sqrt(epoch)
        decay = 1 - rate * 0.002
        for active, label, corrected in samples:
            score = bias + sum(weights[i] * scale for i, scale in active)
            probability = 1 / (1 + math.exp(-max(-30, min(30, score))))
            step = rate * (label - probability) * (3 if corrected else 1)
            for i, scale in active:
                weights[i] = weights[i] * decay + step * scale
            bias += step

        deployed = compact(names, counts, idf, weights)
        rounded_bias = round(bias, 4)
        dense = [deployed.get(i, 0.0) for i in range(len(names))]
        tp = fp = 0
        for indices, label in holdout:
            if rounded_bias + sum(dense[i] for i in indices) >= 0:
                tp += label
                fp += 1 - label
        f1 = 2 * tp / max(1, positives + tp + fp)
        if (f1, -fp) > best:
            best = (f1, -fp)
            best_epoch = epoch
            checkpoint = {names[i]: w for i, w in deployed.items()}, rounded_bias
        elif epoch - best_epoch >= patience:
            break
    print(f"Selected epoch {best_epoch}/{epoch}, compact validation F1 {best[0]:.2%}")
    return checkpoint
