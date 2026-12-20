#!/usr/bin/env python3
"""Move all BSG GCam profiles from /sdcard/LMC8.4/ to /sdcard/new/"""
import subprocess, os

# Step 1: Create new directory on phone
print("=== Step 1: Create new directory on phone ===")
result = subprocess.run(
    [r'C:\Users\l\android-sdk\platform-tools\adb.exe', 'shell', 'mkdir', '-p', '/sdcard/new'],
    capture_output=True, text=True
)
print(f"  mkdir result: stdout={result.stdout.strip()} stderr={result.stderr.strip()}")
print()

# Step 2: Define BSG profile files to move
bsg_short_names = [
    "HDR1.xml", "HDR1_Rollback.xml",
    "NITE.xml", "NITE_Rollback.xml",
    "VIDEO.xml", "VIDEO_Rollback.xml",
    "SHARP.xml", "SHARP_Rollback.xml",
    "PXL.xml", "PXL_Rollback.xml",
    "HDRO.xml", "HDRO_Rollback.xml",
]

print("=== Step 2: Identify BSG profiles ===")
print(f"BSG files to move: {len(bsg_short_names)}")

print()
print("=== Step 3: Move BSG profiles from /sdcard/LMC8.4/ to /sdcard/new/ ===")
for bsg_file in bsg_short_names:
    # Use adb shell mv command
    cmd = [
        r'C:\Users\l\android-sdk\platform-tools\adb.exe',
        'shell',
        'mv',
        f'/sdcard/LMC8.4/{bsg_file}',
        f'/sdcard/new/{bsg_file}'
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    status = "SUCCESS" if result.returncode == 0 else "FAILED"
    print(f"  [{status}] mv /sdcard/LMC8.4/{bsg_file} -> /sdcard/new/{bsg_file}")
    if result.returncode != 0:
        print(f"    stderr: {result.stderr[:120]}")

print()
print("=== Step 4: Verify moved files ===")
result = subprocess.run(
    [r'C:\Users\l\android-sdk\platform-tools\adb.exe', 'shell', 'ls', '/sdcard/new/'],
    capture_output=True, text=True
)
print("Files in /sdcard/new/:")
for line in result.stdout.splitlines():
    if line.strip():
        print(f"  {line.strip()}")

# Also verify they're gone from LMC8.4
result = subprocess.run(
    [r'C:\Users\l\android-sdk\platform-tools\adb.exe', 'shell', 'ls', '/sdcard/LMC8.4/'],
    capture_output=True, text=True
)
print()
print("BSG files still in /sdcard/LMC8.4/ (should be minimal):")
bsg_remaining = 0
for line in result.stdout.splitlines():
    file = line.strip()
    if file in bsg_short_names:
        bsg_remaining += 1
print(f"  BSG files remaining: {bsg_remaining}/{len(bsg_short_names)}")

print()
print("=== Step 5: Remember new path ===")
print("NEW BSG CONFIG PATH: /sdcard/new/")
print("OLD BSG CONFIG PATH: /sdcard/LMC8.4/ (BSG files moved out)")
print()
print("=== Operation Complete ===")