#!/usr/bin/env python3
"""Rename BSG GCam profiles to short names and deploy to phone."""
import os, shutil, hashlib, subprocess, pathlib

# Source and target directories
src_dir = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles')
rollback_src = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback')

# Phone directory
phone_base = "/sdcard/LMC8.4"

# Define rename mapping: old_name -> short_name
rename_map = {
    "LXX521_IMX682_LMC84_BSG_HDRPlus.xml": "HDR1.xml",
    "LXX521_IMX682_LMC84_BSG_Night.xml": "NITE.xml",
    "LXX521_IMX682_LMC84_BSG_Video.xml": "VIDEO.xml",
    "LXX521_IMX682_LMC84_BSG_SuperSharp.xml": "SHARP.xml",
    "LXX521_IMX682_LMC84_BSG_PixelBinning.xml": "PXL.xml",
    "LXX521_IMX682_LMC84_BSG_HDROnly.xml": "HDRO.xml",
}

# Also rollback files
rollback_rename_map = {
    "LXX521_IMX682_LMC84_BSG_HDRPlus_Rollback_Current.xml": "HDR1_Rollback.xml",
    "LXX521_IMX682_LMC84_BSG_Night_Rollback_Current.xml": "NITE_Rollback.xml",
    "LXX521_IMX682_LMC84_BSG_Video_Rollback_Current.xml": "VIDEO_Rollback.xml",
    "LXX521_IMX682_LMC84_BSG_SuperSharp_Rollback_Current.xml": "SHARP_Rollback.xml",
    "LXX521_IMX682_LMC84_BSG_PixelBinning_Rollback_Current.xml": "PXL_Rollback.xml",
    "LXX521_IMX682_LMC84_BSG_HDROnly_Rollback_Current.xml": "HDRO_Rollback.xml",
}

print("=== BSG Profile Renaming Project ===")
print()

# 1. Rename files on PC (profiles directory)
print("=== Renaming profiles on PC ===")
for old_name, short_name in rename_map.items():
    old_path = src_dir / old_name
    new_path = src_dir / short_name
    
    if old_path.exists():
        # Check if new name already exists
        if new_path.exists():
            print(f"  SKIP: {short_name} already exists, removing {old_name}")
            os.remove(old_path)
        else:
            shutil.move(str(old_path), str(new_path))
            print(f"  RENAMED: {old_name} -> {short_name}")
    else:
        print(f"  NOT FOUND: {old_name}")

print()

# 2. Rename rollback files on PC
print("=== Renaming rollback files on PC ===")
for old_name, short_name in rollback_rename_map.items():
    old_path = rollback_src / old_name
    new_path = rollback_src / short_name
    
    if old_path.exists():
        if new_path.exists():
            print(f"  SKIP: {short_name} already exists, removing {old_name}")
            os.remove(old_path)
        else:
            shutil.move(str(old_path), str(new_path))
            print(f"  RENAMED: {old_name} -> {short_name}")
    else:
        print(f"  NOT FOUND: {old_name}")

print()

# 3. Deploy renamed profiles to phone
print("=== Deploying renamed profiles to phone ===")
adb = r"C:\Users\l\android-sdk\platform-tools\adb"

for short_name in rename_map.values():
    local_path = src_dir / short_name
    if local_path.exists():
        cmd = [adb, "push", str(local_path), f"{phone_base}/{short_name}"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  Pushed: {short_name}")
        else:
            print(f"  FAILED: {short_name} - {result.stderr}")

print()

# 4. Rename rollback files on phone
print("=== Deploying renamed rollbacks to phone ===")
for short_name in rollback_rename_map.values():
    local_path = rollback_src / short_name
    if local_path.exists():
        cmd = [adb, "push", str(local_path), f"{phone_base}/{short_name}"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  Pushed rollback: {short_name}")
        else:
            print(f"  FAILED rollback: {short_name} - {result.stderr}")

print()

# 5. Verify phone files
print("=== Verifying phone files ===")
result = subprocess.run([adb, "shell", "ls", phone_base], capture_output=True, text=True)
print("Files on phone /sdcard/LMC8.4/:")
for line in result.stdout.splitlines():
    if line.strip():
        print(f"  {line.strip()}")

print()
print("=== Renaming Project Complete ===")