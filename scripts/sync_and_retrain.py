"""Snapshot ZeroBuzz's private files. With --all, train, evaluate and update in place."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.anonymizer import anonymize_text
from scripts.adb import get_connected_device

DEVICE = ROOT / "data/device"


def fetch(device, name):
    adb = ["adb", "-s", device, "shell", "run-as", "com.zerobuzz"]
    files = subprocess.check_output(adb + ["ls", "files"], text=True).splitlines()
    if name not in files:
        return []
    rows = json.loads(subprocess.check_output(adb + ["cat", "files/" + name]))
    if not isinstance(rows, list):
        raise ValueError(f"Invalid app snapshot: {name}")
    result = []
    for row in rows:
        item = {key: anonymize_text(row[key]) for key in ("title", "text")}
        item["timestamp"] = int(row["timestamp"])
        if name == "user_corrections.json":
            if row["corrected_label"] not in (0, 1):
                raise ValueError("Invalid correction")
            item["corrected_label"] = int(row["corrected_label"])
        else:
            item["is_blocked"] = row["is_blocked"]
            item["is_user_overridden"] = row["is_user_overridden"]
        result.append(item)
    return result


def snapshot(device):
    history = fetch(device, "notification_history.json")
    feedback = fetch(device, "user_corrections.json")
    if not history and not feedback:
        raise RuntimeError("No ZeroBuzz records found. Existing snapshot left intact.")
    DEVICE.mkdir(parents=True, exist_ok=True)
    path = DEVICE / f"app_{device}.json"
    previous = json.loads(path.read_text()) if path.exists() else {}
    records = previous.get("records", []) + feedback
    # Keep the latest correction even when the phone no longer retains it.
    latest = {(r["title"], r["text"]): r for r in sorted(records, key=lambda r: r["timestamp"])}
    with NamedTemporaryFile("w", dir=DEVICE, delete=False) as out:
        json.dump({"history": history, "records": list(latest.values())}, out)
    Path(out.name).replace(path)
    print(f"Fetched {len(history)} notifications and {len(feedback)} corrections.", flush=True)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    device = get_connected_device()
    path = snapshot(device)
    if args.all:
        subprocess.run([sys.executable, "-m", "ml.train"], cwd=ROOT, check=True)
        subprocess.run([sys.executable, "-m", "ml.evaluate", "--snapshot", str(path)], cwd=ROOT, check=True)
        subprocess.run(["./gradlew", "assembleDebug"], cwd=ROOT / "android", check=True)
        apk = ROOT / "android/app/build/outputs/apk/debug/app-debug.apk"
        subprocess.run(["adb", "-s", device, "install", "--user", "0", "-r", str(apk)], check=True)


if __name__ == "__main__":
    main()
