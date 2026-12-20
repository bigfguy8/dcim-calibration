import hashlib, subprocess, pathlib

adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"
phone_new = "/sdcard/new"

profiles_64mp = [
    "LXX521_IMX682_LMC84_LCM_64MP.xml",
    "LXX521_IMX682_LMC84_BSG_64MP.xml",
]

rollbacks_64mp = [
    "LXX521_IMX682_LMC84_LCM_64MP_Rollback_Current.xml",
    "LXX521_IMX682_LMC84_BSG_64MP_Rollback_Current.xml",
]

print("=== SHA-256 Verification: 64MP Configs at /sdcard/new/ ===")
print()

# Verify 64MP profiles
for name in profiles_64mp:
    # Phone new location
    result = subprocess.run(
        [adb, "shell", "sha256sum", f"{phone_new}/{name}"],
        capture_output=True, text=True
    )
    phone_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    
    # Local file
    local_path = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles") / name
    local_sha = hashlib.sha256(local_path.read_bytes()).hexdigest() if local_path.exists() else "NOT_FOUND"
    
    match = "MATCH" if local_sha == phone_sha else "MISMATCH"
    print(f"  {name}: local={local_sha[:16]}... phone={phone_sha[:16]}... {match}")

print()

# Verify 64MP rollbacks
for name in rollbacks_64mp:
    # Phone new location
    result = subprocess.run(
        [adb, "shell", "sha256sum", f"{phone_new}/{name}"],
        capture_output=True, text=True
    )
    phone_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    
    # Local file
    local_path = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback") / name
    local_sha = hashlib.sha256(local_path.read_bytes()).hexdigest() if local_path.exists() else "NOT_FOUND"
    
    match = "MATCH" if local_sha == phone_sha else "MISMATCH"
    print(f"  {name}: local={local_sha[:16]}... phone={phone_sha[:16]}... {match}")

print()

# Verify short-named BSG profiles (already verified earlier, but let's confirm)
print("=== SHA-256 Verification: Short-named BSG profiles at /sdcard/new/ ===")
profiles_short = ["HDR1", "NITE", "VIDEO", "SHARP", "PXL", "HDRO"]
for name in profiles_short:
    result = subprocess.run(
        [adb, "shell", "sha256sum", f"{phone_new}/{name}.xml"],
        capture_output=True, text=True
    )
    phone_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    
    local_path = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles") / f"{name}.xml"
    local_sha = hashlib.sha256(local_path.read_bytes()).hexdigest() if local_path.exists() else "NOT_FOUND"
    
    match = "MATCH" if local_sha == phone_sha else "MISMATCH"
    print(f"  {name}.xml: local={local_sha[:16]}... phone={phone_sha[:16]}... {match}")

print()
print("=== Verification Complete ===")