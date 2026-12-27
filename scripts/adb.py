"""Shared ADB command execution and device discovery helpers."""

import subprocess
import sys


def run_cmd(cmd, cwd=None):
    """Runs a shell/list command and returns stripped stdout, or None on error."""
    if isinstance(cmd, list):
        res = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    else:
        res = subprocess.run(cmd, shell=True, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        cmd_str = " ".join(cmd) if isinstance(cmd, list) else cmd
        print(f"❌ Error executing: {cmd_str}")
        if res.stderr:
            print(res.stderr.strip())
        return None
    return res.stdout.strip()


def get_connected_device() -> str:
    """Returns the only connected ADB device ID or exits with a helpful message."""
    out = run_cmd(["adb", "devices"])
    if not out:
        print("❌ No Android device found. Make sure USB Debugging is enabled.")
        sys.exit(1)

    devices = [
        line.split("\t")[0]
        for line in out.splitlines()[1:]
        if "\tdevice" in line
    ]
    if not devices:
        print("❌ No Android device found. Make sure USB Debugging is enabled.")
        sys.exit(1)

    if len(devices) != 1:
        sys.exit("Connect one Android device before syncing.")
    device_id = devices[0]
    print(f"📱 Connected Device: {device_id}")
    return device_id
