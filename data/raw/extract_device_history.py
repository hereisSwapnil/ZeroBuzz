#!/usr/bin/env python3
"""
Device Notification & History Extractor for ZeroBuzz.

Extracts real-world notification and message records from a connected Android phone via ADB:
  1. Android Dumpsys (active notifications currently on the device)
  2. Device Incoming Telephony/SMS Provider (with TRAI regulatory header classifications)
"""

from datetime import datetime
import json
import os
import re
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(os.path.dirname(BASE_DIR))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from ml.anonymizer import anonymize_text
from scripts.adb import get_connected_device

DEVICE_DATA_DIR = os.path.join(PROJECT_DIR, "data", "device")
os.makedirs(DEVICE_DATA_DIR, exist_ok=True)
OUT_PATH = os.path.join(DEVICE_DATA_DIR, "device_extracted_history.json")


def _extract_dumpsys_notifications(device: str, seen_texts: set[str]) -> list[dict]:
    print("🔍 Querying active notifications via dumpsys...")
    res_dump = subprocess.run(
        ["adb", "-s", device, "shell", "dumpsys", "notification", "--noredact"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        errors="ignore",
    )

    records: list[dict] = []
    cur_pkg = None
    cur_title = ""
    cur_text = ""

    for line in res_dump.stdout.splitlines():
        line_s = line.strip()
        if "NotificationRecord(" in line_s and "pkg=" in line_s:
            pkg_m = re.search(r"pkg=([a-zA-Z0-9_\.]+)", line_s)
            if pkg_m:
                cur_pkg = pkg_m.group(1)
        if "tickerText=" in line_s and cur_pkg:
            txt_m = re.search(r"tickerText=(.*)", line_s)
            if txt_m and txt_m.group(1) != "null":
                cur_text = txt_m.group(1).strip()
        if "android.title=" in line_s:
            title_m = re.search(r"android\.title=String \((.*?)\)", line_s)
            if title_m:
                cur_title = title_m.group(1).strip()
        if "android.text=" in line_s and cur_pkg and cur_title:
            text_m = re.search(r"android\.text=String \((.*?)\)", line_s)
            if text_m:
                cur_text = text_m.group(1).strip()

            combined = f"{cur_title} {cur_text}".lower().strip()
            if len(combined) > 5 and combined not in seen_texts:
                seen_texts.add(combined)
                is_promo = any(w in combined for w in ["sale", "off", "deal", "discount", "loan", "free", "hurry"])
                records.append({
                    "pkg": cur_pkg,
                    "app": cur_pkg.split(".")[-1].capitalize(),
                    "channel": "active_dumpsys",
                    "importance": 3,
                    "title": anonymize_text(cur_title),
                    "text": anonymize_text(cur_text),
                    "label": 1 if is_promo else 0,
                    "category": "ACTIVE_PUSH_NOTIFICATION",
                })
            cur_pkg = None
            cur_title = ""
            cur_text = ""

    print(f"Retrieved {len(records)} active notifications from dumpsys.")
    return records


def _classify_sms(addr: str, body: str) -> tuple[bool, str]:
    if addr.endswith("-P") or "-P-" in addr:
        return True, "COMMERCIAL_MARKETING_PROMO"
    if any(k in addr.upper() for k in ("RWD", "DEAL", "OFFER", "SALE", "PROMO")):
        return True, "DISCOUNT_PROMO"

    lower = body.lower()
    has_promo = any(w in lower for w in (
        "hurry", "flat off", "% off", "discount code", "coupon code", "win up to",
        "limited time offer", "cashback up to", "exclusive deal", "free delivery",
        "buy 1 get 1", "sale is live", "pre-approved loan", "lowest emi", "instant loan",
    ))
    has_essential = any(w in lower for w in (
        "otp", "debited", "credited", "balance", "spent", "sent to your",
        "alert:", "firing", "incident", "assigned to you", "blocked", "account", "valid till",
    ))

    if has_promo and not has_essential:
        return True, "IN_APP_MARKETING_PROMO"
    if has_essential:
        return False, "BANKING_SECURITY_OR_OTP"
    if addr.endswith(("-S", "-T", "-G")):
        return False, "SERVICE_COMMUNICATION"
    return False, "GENERAL_NOTIFICATION"


def _extract_sms_messages(device: str, seen_texts: set[str]) -> tuple[list[dict], int, int]:
    print("🔍 Querying device telephony message provider...")
    res_sms = subprocess.run(
        [
            "adb", "-s", device, "shell",
            'content query --uri content://sms --projection body:address:type:date --where "type=1"',
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        errors="ignore",
    )
    raw_lines = res_sms.stdout.splitlines()
    print(f"Retrieved {len(raw_lines)} incoming entries from device.")

    records: list[dict] = []
    promo_count = 0
    essential_count = 0

    for line in raw_lines:
        m = re.search(r"body=(.*?),\s*address=([A-Za-z0-9_\-+]+),\s*type=1", line)
        if not m:
            continue
        body = m.group(1).strip()
        addr = m.group(2).strip()
        if len(body) < 15 or body.startswith(("YESPRODUPI", "GET_TOKEN")):
            continue

        clean_key = body.lower().strip()
        if clean_key in seen_texts:
            continue
        seen_texts.add(clean_key)

        is_promo, cat = _classify_sms(addr, body)
        label = 1 if is_promo else 0
        if label == 1:
            promo_count += 1
        else:
            essential_count += 1

        title = addr
        text_content = body
        if ":" in body[:30]:
            parts = body.split(":", 1)
            if len(parts[0]) < 25:
                title = f"{addr}: {parts[0].strip()}"
                text_content = parts[1].strip()

        records.append({
            "pkg": "com.android.mms",
            "app": addr,
            "channel": "sms_notification",
            "importance": 3 if label == 0 else 2,
            "title": anonymize_text(title),
            "text": anonymize_text(text_content),
            "label": label,
            "category": cat,
        })

    return records, promo_count, essential_count


def extract_from_device():
    print("=" * 60)
    print("EXTRACTING NOTIFICATION & MESSAGE HISTORY FROM DEVICE")
    print("=" * 60)

    device = get_connected_device()
    seen_texts: set[str] = set()

    extracted = _extract_dumpsys_notifications(device, seen_texts)
    sms_records, promo_count, essential_count = _extract_sms_messages(device, seen_texts)
    extracted.extend(sms_records)

    print(f"Total Unique Device Records: {len(extracted)}")
    print(f"  - Promotional (Label 1): {promo_count}")
    print(f"  - Essential (Label 0):   {essential_count}")

    payload = {
        "extracted_at": datetime.now().isoformat(),
        "total_records": len(extracted),
        "notes": "Extracted from connected device via dumpsys and telephony provider with TRAI regulatory verification.",
        "records": extracted,
    }
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"✅ Successfully saved to: {OUT_PATH}")


if __name__ == "__main__":
    extract_from_device()
