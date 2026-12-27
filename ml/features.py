"""Shared tokenization, feature extraction, whitelist rules, and scoring."""

import json
import math
import os
import re

_PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES_CONFIG_PATH = os.path.join(_PROJECT_DIR, "config", "classifier_rules.json")


def _load_whitelist_patterns() -> list[re.Pattern]:
    with open(RULES_CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    return [re.compile(p) for p in cfg.get("whitelist_patterns", [])]


WHITELIST_PATTERNS = _load_whitelist_patterns()
CLEAN_REGEX = re.compile(r"[^a-z0-9\s%]")


def normalize_template_key(title: str, text: str) -> str:
    """Normalizes digits and whitespace so templated variants stay in the same split."""
    combined = f"{title} {text}".lower().strip()
    combined = re.sub(r"\d+", "#", combined)
    return re.sub(r"\s+", " ", combined)


def extract_features(title: str, text: str) -> set[str]:
    """Extracts unique word, bigram, and 3-4 character subword features from title and text."""
    combined = f"{title} {text}".strip().lower()
    words = CLEAN_REGEX.sub(" ", combined).split()
    feats: set[str] = set()

    for i, w in enumerate(words):
        is_long_num = w.isdigit() and len(w) >= 3
        if not is_long_num and len(w) > 2:
            feats.add(f"w:{w}")

        if i < len(words) - 1:
            w_next = words[i + 1]
            next_long_num = w_next.isdigit() and len(w_next) >= 3
            if not is_long_num and not next_long_num:
                feats.add(f"bi:{w}_{w_next}")

        if not w.isdigit() and len(w) >= 3:
            for length in (3, 4):
                if len(w) >= length:
                    for start in range(len(w) - length + 1):
                        sub = w[start : start + length]
                        if not sub.isdigit():
                            feats.add(f"sub:{sub}")

    return feats


def is_whitelisted_text(title: str, text: str) -> bool:
    """Returns True if the notification matches a mission-critical safety pattern."""
    combined = f"{title} {text}".strip()
    return any(pattern.search(combined) for pattern in WHITELIST_PATTERNS)


def sigmoid_score(feats: set[str], weights: dict[str, float], bias: float) -> float:
    """Computes logistic spam probability from pre-scaled feature weights."""
    score = bias + sum(weights.get(f, 0.0) for f in feats)
    clamped = max(min(score, 15.0), -15.0)
    return 1.0 / (1.0 + math.exp(-clamped))
