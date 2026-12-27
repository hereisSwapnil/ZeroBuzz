"""Dataset loaders and stratified, template-grouped train/validation splitting."""

import csv
import json
import os
import random

from ml.anonymizer import anonymize_text
from ml.features import normalize_template_key
from ml.seed_corpus import SEED_NOTIFICATIONS, build_synthetic_samples


def load_device_history(device_dir: str, raw_dir: str) -> list[dict]:
    """Loads anonymized device history and user feedback JSON files."""
    all_records: dict[str, dict] = {}
    loaded_files = 0

    for directory in (device_dir, raw_dir):
        if not os.path.exists(directory):
            continue
        json_files = sorted(
            f for f in os.listdir(directory)
            if f.endswith(".json") and not f.startswith("public_corpora")
        )
        for jf in json_files:
            file_path = os.path.join(directory, jf)
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = json.load(f)
                items = content.get("records", []) if isinstance(content, dict) else content
                if not isinstance(items, list):
                    continue

                count = 0
                for r in items:
                    title = r.get("title", "")
                    text = r.get("text", "")
                    if not text and not title:
                        continue

                    anon_title = anonymize_text(title)
                    anon_text = anonymize_text(text)
                    key = (anon_title + " " + anon_text).lower().strip()
                    corrected = "corrected_label" in r
                    if not corrected and "label" not in r:
                        continue
                    priority = (corrected, int(r.get("timestamp", 0)))
                    if key in all_records and priority <= all_records[key]["priority"]:
                        continue
                    all_records[key] = {
                        "priority": priority,
                        "corrected": corrected,
                        "pkg": r.get("pkg") or r.get("package", "com.user.device"),
                        "channel": r.get("channel", "user_history"),
                        "title": anon_title,
                        "text": anon_text,
                        "label": int(r["corrected_label"] if corrected else r["label"]),
                    }
                    count += 1

                if count > 0:
                    loaded_files += 1
                    print(f"Loaded {count} records from device file: {jf}")
            except Exception as exc:
                raise ValueError(f"Invalid dataset {jf}") from exc

    records = list(all_records.values())
    for record in records:
        del record["priority"]
    print(f"Total unique device records compiled: {len(records)} across {loaded_files} files from data/device/")
    return records


def load_online_corpora(raw_dir: str) -> list[dict]:
    """Loads public UCI SMS Spam and Hugging Face SMS/OTP corpora."""
    online_dir = os.path.join(raw_dir, "online_corpora")
    if not os.path.exists(online_dir):
        return []

    records: list[dict] = []

    uci_file = os.path.join(online_dir, "uci_sms_spam.tsv")
    if os.path.exists(uci_file):
        uci_count = 0
        with open(uci_file, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                parts = line.strip().split("\t", 1)
                if len(parts) == 2 and len(parts[1]) > 10:
                    lbl_str, txt = parts
                    records.append({
                        "pkg": "com.online.corpus.uci",
                        "channel": "sms_notification",
                        "title": "",
                        "text": txt,
                        "label": 1 if lbl_str.lower() == "spam" else 0,
                    })
                    uci_count += 1
        print(f"Loaded {uci_count} samples from UCI SMS Spam Collection.")

    otp_file = os.path.join(online_dir, "hf_sms_otp.csv")
    if os.path.exists(otp_file):
        otp_count = 0
        with open(otp_file, "r", encoding="utf-8", errors="ignore") as f:
            for row in csv.DictReader(f):
                txt = (row.get("sms_text") or "").strip()
                if len(txt) > 10:
                    records.append({
                        "pkg": "android.telephony.otp",
                        "channel": "otp",
                        "title": "",
                        "text": txt,
                        "label": 0,
                    })
                    otp_count += 1
                    if otp_count >= 3000:
                        break
        print(f"Loaded {otp_count} authentication & OTP samples from Hugging Face.")

    spam_file = os.path.join(online_dir, "hf_spam_messages.csv")
    if os.path.exists(spam_file):
        spam_count = 0
        with open(spam_file, "r", encoding="utf-8", errors="ignore") as f:
            for row in csv.DictReader(f):
                lbl = (row.get("label") or "").strip().lower()
                txt = (row.get("text") or "").strip()
                if lbl == "spam" and len(txt) > 10:
                    records.append({
                        "pkg": "com.online.marketing.promo",
                        "channel": "marketing_deals",
                        "title": "",
                        "text": txt,
                        "label": 1,
                    })
                    spam_count += 1
                    if spam_count >= 3000:
                        break
        print(f"Loaded {spam_count} promotional spam samples from Hugging Face.")

    return records


def build_datasets(device_dir: str, raw_dir: str, processed_dir: str, val_ratio: float = 0.20, seed: int = 42):
    """Compiles all sources, saves processed artifacts, and returns (train_dataset, val_dataset)."""
    real_records = list(SEED_NOTIFICATIONS)
    real_records.extend(load_device_history(device_dir, raw_dir))
    real_records.extend(load_online_corpora(raw_dir))
    synthetic_records = build_synthetic_samples()

    full_dataset = real_records + synthetic_records
    os.makedirs(processed_dir, exist_ok=True)
    combined_path = os.path.join(processed_dir, "combined_notification_dataset.json")
    with open(combined_path, "w", encoding="utf-8") as f:
        json.dump(full_dataset, f, indent=2)
    print(f"Total compiled dataset: {len(full_dataset)} samples saved to: {combined_path}")

    train_real, val_dataset = _split_train_val(real_records, val_ratio=val_ratio, seed=seed)
    val_keys = {normalize_template_key(i.get("title", ""), i.get("text", "")) for i in val_dataset}
    train_dataset = list(train_real) + [
        item for item in synthetic_records
        if normalize_template_key(item.get("title", ""), item.get("text", "")) not in val_keys
    ]

    rng = random.Random(seed)
    rng.shuffle(train_dataset)

    val_path = os.path.join(processed_dir, "val_split.json")
    with open(val_path, "w", encoding="utf-8") as f:
        json.dump(val_dataset, f, indent=2, ensure_ascii=False)
    print(f"Split dataset -> Train: {len(train_dataset)} samples | Held-out Val: {len(val_dataset)} samples")
    return train_dataset, val_dataset


def _split_train_val(real_dataset: list[dict], val_ratio: float, seed: int):
    rng = random.Random(seed)
    groups = {}
    for item in real_dataset:
        key = normalize_template_key(item["title"], item["text"])
        groups.setdefault(key, []).append(item)

    # Keep conflicting labels together and always fit explicit preferences.
    train_items, val_items = [], []
    strata = {0: [], 1: []}
    for group in groups.values():
        if any(row.get("corrected") for row in group):
            train_items.extend(group)
        else:
            majority = int(sum(row["label"] for row in group) * 2 >= len(group))
            strata[majority].append(group)

    for bucket in strata.values():
        rng.shuffle(bucket)
        count = max(1, int(len(bucket) * val_ratio)) if len(bucket) > 1 else 0
        for index, group in enumerate(bucket):
            (val_items if index < count else train_items).extend(group)

    rng.shuffle(train_items)
    rng.shuffle(val_items)
    return train_items, val_items
