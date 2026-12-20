#!/usr/bin/env python3
"""Deploy BSG GCam profiles to device via ADB."""
import subprocess, os

# Use raw strings for Windows paths
BSG_DIR = r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port"

# Profile XML files (actual filenames on disk)
profiles = [
    "LXX521_IMX682_LMC84_BSG_HDRPlus.xml",
    "LXX521_IMX682_LMC84_BSG_Night.xml",
    "LXX521_IMX682_LMC84_BSG_Video.xml",
    "LXX521_IMX682_LMC84_BSG_SuperSharp.xml",
    "LXX521_IMX682_LMC84_BSG_PixelBinning.xml",
]

# Rollback filenames (byte-identical to base)
rollback_files = [
    "LXX521_IMX682_LMC84_BSG_HDRPlus_Rollback_Current.xml",
    "LXX521_IMX682_LMC84_BSG_Night_Rollback_Current.xml",
    "LXX521_IMX682_LMC84_BSG_Video_Rollback_Current.xml",
    "LXX521_IMX682_LMC84_BSG_SuperSharp_Rollback_Current.xml",
    "LXX521_IMX682_LMC84_BSG_PixelBinning_Rollback_Current.xml",
]

print("=== Deploying BSG GCam profiles to device ===")
print()

# Deploy profile XML files
for p in profiles:
    local_path = os.path.join(BSG_DIR, "profiles", p)
    if os.path.exists(local_path):
        cmd = [
            "C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe",
            "push",
            local_path,
            f"/sdcard/LMC8.4/{p}"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  Pushed: {p}")
        else:
            print(f"  FAILED: {p}")
            print(f"  Error: {result.stderr}")
    else:
        print(f"  NOT FOUND: {local_path}")

print()

# Deploy rollback files
for r in rollback_files:
    local_path = os.path.join(BSG_DIR, "rollback", r)
    if os.path.exists(local_path):
        cmd = [
            "C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe",
            "push",
            local_path,
            f"/sdcard/LMC8.4/{r}"
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  Pushed rollback: {r}")
        else:
            print(f"  FAILED rollback: {r}")
            print(f"  Error: {result.stderr}")
    else:
        print(f"  Rollback NOT FOUND: {local_path}")

print()
print("=== Deployment complete ===")