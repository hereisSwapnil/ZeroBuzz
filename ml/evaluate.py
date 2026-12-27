#!/usr/bin/env python3
"""
Benchmark & Evaluation Script for ZeroBuzz SemanticClassifier.

Evaluates exported model_weights.json on:
  1. Held-out validation split (data/processed/val_split.json)
  2. Unseen real-world challenge suite (zero overlap with ml/seed_corpus.py)
Reports both Full Pipeline (Whitelist + ML) and ML-Only metrics.
"""

import argparse
import json
import os
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from ml.features import CLEAN_REGEX, extract_features, is_whitelisted_text, sigmoid_score

WEIGHTS_PATH = os.path.join(BASE_DIR, "model_weights.json")
VAL_SPLIT_PATH = os.path.join(PROJECT_DIR, "data", "processed", "val_split.json")
REPORT_PATH = os.path.join(BASE_DIR, "eval_report.json")

UNSEEN_CHALLENGE_SAMPLES = [
    # Legitimate alerts & hard negatives (expected_spam = False)
    {"title": "Boarding Gate Changed to B14", "text": "Your IndiGo flight 6E-412 to Bengaluru now departs from Gate B14 at 18:45.", "channel": "default", "expected_spam": False},
    {"title": "2 missed calls from Mom", "text": "You missed 2 calls from Mom at 4:12 PM.", "channel": "default", "expected_spam": False},
    {"title": "Google Calendar: Design Review", "text": "Starts in 10 minutes in Meet Room 2.", "channel": "default", "expected_spam": False},
    {"title": "Electricity Bill Due Tomorrow", "text": "BESCOM bill of Rs 1,480 for Consumer ID 829104 is due on 15 Dec.", "channel": "default", "expected_spam": False},
    {"title": "Order Cancelled: Wireless Mouse", "text": "Your cancellation request has been processed. Refund will reflect in 3 business days.", "channel": "default", "expected_spam": False},
    {"title": "Aarav sent 3 photos", "text": "Check out the pictures from today's trek.", "channel": "default", "expected_spam": False},
    {"title": "Software Update Ready", "text": "Android security patch is downloaded and ready to install tonight.", "channel": "default", "expected_spam": False},
    {"title": "Appointment Confirmed", "text": "Dr. Mehta's clinic confirmed your dental checkup for Saturday at 11:00 AM.", "channel": "default", "expected_spam": False},
    {"title": "UPI Mandate Executed", "text": "AutoPay of Rs 199 for iCloud storage succeeded.", "channel": "default", "expected_spam": False},
    {"title": "Train 12007 Shatabdi Express", "text": "Platform updated to Platform 4. Coach C3 Seat 22.", "channel": "default", "expected_spam": False},
    {"title": "Package at Security Gate", "text": "MyGate: A parcel from BlueDart was left at the main gate.", "channel": "default", "expected_spam": False},
    {"title": "Login Verification Code", "text": "Use 441920 to sign in to GitHub from a new browser.", "channel": "default", "expected_spam": False},

    # Promotional / engagement / clickbait spam (expected_spam = True)
    {"title": "Looking forward to that dinner of yours", "text": "Order now from top restaurants around you.", "channel": "default", "expected_spam": True},
    {"title": "One app, your whole checkup", "text": "Book full body health checkup at 70% off with free home sample pickup.", "channel": "default", "expected_spam": True},
    {"title": "Weekend plans sorted!", "text": "Discover trending events, comedy shows, and concerts near you tonight.", "channel": "default", "expected_spam": True},
    {"title": "Your cart misses you", "text": "Items you browsed yesterday are selling fast. Complete checkout today.", "channel": "default", "expected_spam": True},
    {"title": "Unlock Pro Features Today", "text": "Go ad-free and get unlimited cloud exports with 50% off annual billing.", "channel": "default", "expected_spam": True},
    {"title": "Credit limit upgrade available", "text": "You may qualify for a lifetime-free card with 5X reward points on travel.", "channel": "default", "expected_spam": True},
    {"title": "Rainy evening treats", "text": "Hot samosas and filter coffee delivered fast. Extra savings with code RAIN20.", "channel": "default", "expected_spam": True},
    {"title": "You have unclaimed reward coins!", "text": "Redeem 250 bonus points before midnight on electronics and fashion.", "channel": "default", "expected_spam": True},
    {"title": "Catch up on what you missed", "text": "3 creators you follow posted new reels while you were away.", "channel": "default", "expected_spam": True},
    {"title": "Festive Wardrobe Refresh", "text": "New seasonal arrivals starting at Rs 399. Limited stock remaining.", "channel": "default", "expected_spam": True},
    {"title": "Instant Cash in 2 Minutes", "text": "Check your personal credit line up to Rs 3,00,000 with minimal documents.", "channel": "default", "expected_spam": True},
    {"title": "Don't miss tonight's live stream deals", "text": "Hourly price drops on earbuds, watches, and kitchen essentials.", "channel": "default", "expected_spam": True},
]


def evaluate_dataset(samples: list[dict], model: dict, use_whitelist: bool = True) -> dict:
    bias = model.get("bias", 0.0)
    threshold = model.get("threshold", 0.50)
    weights = model.get("features", {})

    tp = fp = tn = fn = 0
    latencies: list[float] = []
    details: list[dict] = []

    for s in samples:
        title = s.get("title", "")
        text = s.get("text", "")
        expected = bool(s["expected_spam"]) if "expected_spam" in s else bool(int(s["label"]) == 1)

        start_t = time.perf_counter()
        if use_whitelist and is_whitelisted_text(title, text):
            whitelisted = True
            prob = 0.0
            pred_spam = False
        else:
            whitelisted = False
            feats = extract_features(title, text)
            prob = sigmoid_score(feats, weights, bias)
            pred_spam = prob >= threshold
        latency_us = round((time.perf_counter() - start_t) * 1_000_000, 2)
        latencies.append(latency_us)

        if expected and pred_spam:
            tp += 1
        elif not expected and not pred_spam:
            tn += 1
        elif not expected and pred_spam:
            fp += 1
        else:
            fn += 1

        details.append({
            "title": title,
            "prob": round(prob, 4),
            "whitelisted": whitelisted,
            "predicted_spam": pred_spam,
            "expected_spam": expected,
            "correct": pred_spam == expected,
            "latency_us": latency_us,
        })

    total = len(samples)
    acc = round(((tp + tn) / total) * 100.0, 2) if total else 0.0
    prec = round((tp / (tp + fp)) * 100.0, 2) if (tp + fp) else 0.0
    rec = round((tp / (tp + fn)) * 100.0, 2) if (tp + fn) else 0.0
    f1 = round((2 * prec * rec / (prec + rec)), 2) if (prec + rec) else 0.0
    avg_latency = round(sum(latencies) / len(latencies), 1) if latencies else 0.0

    return {
        "metrics": {
            "total_test_samples": total,
            "accuracy_percent": acc,
            "precision_percent": prec,
            "recall_percent": rec,
            "f1_score": f1,
            "avg_latency_microseconds": avg_latency,
            "avg_latency_milliseconds": round(avg_latency / 1000.0, 4),
        },
        "confusion_matrix": {
            "true_positive": tp,
            "true_negative": tn,
            "false_positive": fp,
            "false_negative": fn,
        },
        "sample_evaluations": details,
    }


def audit_snapshot(path, model):
    """Report aggregate decisions only. Past automatic actions are unlabeled."""
    with open(path, encoding="utf-8") as source:
        snapshot = json.load(source)
    history = snapshot["history"]
    blocked = 0
    changed = 0
    for row in history:
        title, text = row["title"], row["text"]
        prediction = not is_whitelisted_text(title, text) and sigmoid_score(
            extract_features(title, text), model["features"], model["bias"]
        ) >= model["threshold"]
        blocked += prediction
        changed += prediction != row["is_blocked"]
    feedback = [dict(row, label=row["corrected_label"]) for row in snapshot["records"]]
    matrix = evaluate_dataset(feedback, model)["confusion_matrix"]
    matched = matrix["true_positive"] + matrix["true_negative"]
    print(f"History replay: {blocked}/{len(history)} blocked, {changed} decisions changed.")
    print(f"Training corrections matched: {matched}/{len(feedback)}")


def run_evaluation(snapshot=None):
    with open(WEIGHTS_PATH, "r", encoding="utf-8") as f:
        model = json.load(f)

    if snapshot:
        audit_snapshot(snapshot, model)

    for _ in range(50):
        _ = CLEAN_REGEX.sub(" ", "Warmup notification title and message text").lower().split()

    unseen_full = evaluate_dataset(UNSEEN_CHALLENGE_SAMPLES, model, use_whitelist=True)
    unseen_ml_only = evaluate_dataset(UNSEEN_CHALLENGE_SAMPLES, model, use_whitelist=False)

    report = {
        "unseen_challenge_full_pipeline": unseen_full,
        "unseen_challenge_ml_only": {
            "metrics": unseen_ml_only["metrics"],
            "confusion_matrix": unseen_ml_only["confusion_matrix"],
        },
    }

    if os.path.exists(VAL_SPLIT_PATH):
        with open(VAL_SPLIT_PATH, "r", encoding="utf-8") as f:
            val_samples = json.load(f)
        val_full = evaluate_dataset(val_samples, model, use_whitelist=True)
        val_ml_only = evaluate_dataset(val_samples, model, use_whitelist=False)
        report["held_out_validation_full_pipeline"] = {
            "metrics": val_full["metrics"],
            "confusion_matrix": val_full["confusion_matrix"],
        }
        report["held_out_validation_ml_only"] = {
            "metrics": val_ml_only["metrics"],
            "confusion_matrix": val_ml_only["confusion_matrix"],
        }

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("✅ Evaluation complete:")
    if "held_out_validation_full_pipeline" in report:
        vm = report["held_out_validation_full_pipeline"]["metrics"]
        vml = report["held_out_validation_ml_only"]["metrics"]
        print(f"   Held-out Val ({vm['total_test_samples']} samples):")
        print(f"     Full (ML + Whitelist): Acc {vm['accuracy_percent']}% | P {vm['precision_percent']}% | R {vm['recall_percent']}% | F1 {vm['f1_score']}%")
        print(f"     ML-Only:               Acc {vml['accuracy_percent']}% | P {vml['precision_percent']}% | R {vml['recall_percent']}% | F1 {vml['f1_score']}%")

    um = unseen_full["metrics"]
    uml = unseen_ml_only["metrics"]
    print(f"   Unseen Challenge ({um['total_test_samples']} samples):")
    print(f"     Full (ML + Whitelist): Acc {um['accuracy_percent']}% | P {um['precision_percent']}% | R {um['recall_percent']}% | F1 {um['f1_score']}% | Latency {um['avg_latency_microseconds']} µs")
    print(f"     ML-Only:               Acc {uml['accuracy_percent']}% | P {uml['precision_percent']}% | R {uml['recall_percent']}% | F1 {uml['f1_score']}%")
    print(f"   Saved report to: {REPORT_PATH}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot")
    run_evaluation(parser.parse_args().snapshot)
