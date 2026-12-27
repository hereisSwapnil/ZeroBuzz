#!/usr/bin/env python3
"""
Interactive & sample notification tester for ZeroBuzz.

Tests whether a notification is classified as BUZZ (Allowed) or UNBUZZ (Silenced)
using the exported ml/model_weights.json and prints the top contributing features.

Usage:
  python3 ml/test_notification.py
  python3 ml/test_notification.py --title "Flash Sale!" --text "Flat 60% off on shoes today."
"""

import argparse
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from ml.features import extract_features, is_whitelisted_text, sigmoid_score

WEIGHTS_PATH = os.path.join(BASE_DIR, "model_weights.json")

SAMPLE_NOTIFICATIONS = [
    {
        "title": "Flash Sale: Flat 60% OFF on Sneakers!",
        "text": "Hurry! Offer ends in 2 hours. Shop now and get extra cashback.",
        "channel": "default",
    },
    {
        "title": "Your HDFC Bank OTP is 492810",
        "text": "Use 492810 to complete your payment of Rs 1,250. Do not share with anyone.",
        "channel": "otp",
    },
    {
        "title": "Pre-Approved Personal Loan of Rs 5,00,000",
        "text": "Instant cash in your bank account with zero paperwork. Apply in 60 seconds!",
        "channel": "default",
    },
    {
        "title": "Order Dispatched",
        "text": "Your package containing Wireless Mouse has been shipped via BlueDart.",
        "channel": "orders",
    },
]


def load_model() -> dict:
    if not os.path.exists(WEIGHTS_PATH):
        print(f"❌ Model weights not found at {WEIGHTS_PATH}. Run 'just train' first.")
        sys.exit(1)
    with open(WEIGHTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def predict_notification(title: str, text: str, model: dict) -> None:
    bias = model.get("bias", 0.0)
    threshold = model.get("threshold", 0.50)
    weights = model.get("features", {})

    whitelisted = is_whitelisted_text(title, text)
    feats = extract_features(title, text)

    if whitelisted:
        prob = 0.0
        is_unbuzz = False
    else:
        prob = sigmoid_score(feats, weights, bias)
        is_unbuzz = prob >= threshold

    verdict = "🔇 UNBUZZ (Silenced / Promo)" if is_unbuzz else "🔔 BUZZ (Allowed / Legitimate)"
    print(f"\nTitle:   {title}")
    if text:
        print(f"Text:    {text}")
    print(f"Result:  {verdict}  (spam probability = {prob:.4f}, whitelisted = {whitelisted})")

    if not whitelisted:
        matched = sorted(
            ((f, weights[f]) for f in feats if f in weights),
            key=lambda x: abs(x[1]),
            reverse=True,
        )[:6]
        if matched:
            top_str = ", ".join(f"{feat} ({w:+.2f})" for feat, w in matched)
            print(f"Top features: {top_str} | bias = {bias:+.2f}")


def main():
    parser = argparse.ArgumentParser(description="Test if a notification is BUZZ or UNBUZZ")
    parser.add_argument("--title", type=str, help="Notification title")
    parser.add_argument("--text", type=str, default="", help="Notification body text")
    args = parser.parse_args()

    model = load_model()

    if args.title:
        predict_notification(args.title, args.text, model)
    else:
        print("=" * 60)
        print("⚡ ZEROBUZZ SAMPLE NOTIFICATION TEST")
        print("=" * 60)
        for sample in SAMPLE_NOTIFICATIONS:
            predict_notification(sample["title"], sample["text"], model)


if __name__ == "__main__":
    main()
