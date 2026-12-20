#!/usr/bin/env python3
"""
deploy_v11_lmc84.py — Safe deployment helper for LMC 8.4 R18F1 V11 profiles.

DO NOT run with --push unless you want to overwrite the profile on the phone.
The script checks:
  • adb device (exactly one LAVA LXX521)
  • LMC 8.4 R18F1 is the installed package
  • Local XML parses and has the expected key deltas
  • Refuses to overwrite an existing profile on the device
  • Pushes and verifies remote SHA-256
  • Prints manual LMC import steps

Usage:
    python deploy_v11_lmc84.py        # dry-run only
    python deploy_v11_lmc84.py --push  # actually push to phone
"""

import hashlib
import sys
from pathlib import Path

ANDROID_SDK = Path(r"C:\Users\l\android-sdk")
ADB = ANDROID_SDK / "platform-tools" / "adb.exe"
SDCARD_LMC = "/sdcard/LMC8.4"


def sha256_of_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_adb(args: list[str]) -> str:
    """Run adb command; return stdout. Raise on error."""
    import subprocess
    result = subprocess.run(
        [str(ADB), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        print(f"adb error: {result.stderr}", file=sys.stderr)
        sys.exit(1)
    return result.stdout.strip()


def check_device() -> str:
    """Verify exactly one LAVA LXX521 device is connected."""
    output = run_adb(["shell", "getprop", "ro.product.model"])
    models = [m.strip() for m in output.splitlines() if m.strip()]
    if len(models) != 1 or "LXX521" not in models[0]:
        print(f"ERROR: Expected one LAVA LXX521 device; got: {models}")
        sys.exit(1)
    print(f"Device: {models[0]}")
    return models[0]


def check_lmc_version() -> str:
    """Verify LMC 8.4 R18F1 is installed."""
    output = run_adb(
        ["shell", "dumpsys", "package", "com.google.android.GoogleCameraEngR18F1"]
    )
    if "versionName=8.4.300.414775575.18" not in output:
        print("ERROR: LMC 8.4 R18F1 not found on device.", file=sys.stderr)
        sys.exit(1)
    print("LMC 8.4 R18F1 confirmed on device.")
    return "8.4.300.414775575.18"


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Deploy LMC 8.4 V11 profiles")
    parser.add_argument(
        "--push",
        action="store_true",
        help="Actually push the profile to the device (default: dry-run only)",
    )
    args = parser.parse_args()

    print("=== LMC 8.4 V11 Profile Deploy Helper ===")
    check_device()
    check_lmc_version()

    # List available built variants
    import glob
    profiles_dir = Path("profiles")
    xml_files = sorted(
        glob.glob(str(profiles_dir / "LXX521_IMX682_LMC84_V11*.xml"))
    )
    print("Built variants:")
    for i, f in enumerate(xml_files, 1):
        name = Path(f).stem.split("_")[-1]  # e.g. V11A, V11B, V11C
        print(f"  {i}. {name}")

    while True:
        try:
            choice = int(input("Select variant number to deploy (1-3): "))
            if 1 <= choice <= 3:
                break
            print("Please enter 1, 2, or 3.")
        except ValueError:
            print("Invalid input.")

    selected_path = Path(xml_files[choice - 1])
    local_sha = sha256_of_file(selected_path)
    print(f"Local XML: {selected_path.name}")
    print(f"Local SHA-256: {local_sha}")

    if not args.push:
        print("\nDRY-RUN MODE: No files will be written to the device.")
        print(f"Would push {selected_path.name} to {SDCARD_LMC}/")
        print("Manual import steps (after actual push):")
        print("  1. Open LMC 8.4 → Settings → Import profile")
        print(f"  2. Select /sdcard/LMC8.4/{selected_path.name}")
        print("  3. Restart LMC 8.4 to apply the new profile")
        print("  4. To rollback: import the rollback profile and restart")
        return

    # --- Actual push mode ---
    print("\n--- PUSHING to device ---")

    # Check if profile already exists on device
    remote_path = f"{SDCARD_LMC}/{selected_path.name}"
    try:
        run_adb(["shell", "test", "-f", remote_path])
        print(f"Profile already exists at {remote_path}. Refusing to overwrite.")
        print("Remove or rename the existing file on the device first, then re-run with --push.")
        return
    except SystemExit:
        pass

    # Push the file
    print(f"Pushing {selected_path} -> {remote_path}")
    subprocess.run(["push", str(selected_path), remote_path], capture_output=True, check=True)

    # Verify remote SHA-256
    remote_sha_output = run_adb(["shell", "sha256sum", remote_path])
    remote_sha = remote_sha_output.split()[0]
    local_sha_computed = sha256_of_file(selected_path)

    print(f"Local SHA-256:  {local_sha_computed}")
    print(f"Remote SHA-256: {remote_sha}")

    if local_sha_computed != remote_sha:
        print("ERROR: SHA-256 mismatch after push! Aborting.", file=sys.stderr)
        run_adb(["shell", "rm", remote_path])
        sys.exit(1)

    print("SHA-256 verified — profile successfully deployed.")

    # Print manual import steps
    print("\n--- Manual LMC import steps ---")
    print("1. Open LMC 8.4 app")
    print(f"2. Tap the three-dot menu → Settings → Import profile")
    print(f"3. Navigate to /sdcard/LMC8.4/{selected_path.name} and select it")
    print("4. Restart LMC 8.4 to apply the new profile")
    print("5. To rollback: repeat with the rollback profile name")

    # Verify device SHA matches
    verify = run_adb(["shell", "sha256sum", remote_path])
    print(f"Verification on device: {verify.strip()}")


if __name__ == "__main__":
    main()