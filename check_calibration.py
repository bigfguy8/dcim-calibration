import hashlib, subprocess, pathlib

adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"
phone_new = "/sdcard/new"

profiles_local = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles")
rollback_local = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback")

profile_names = ["HDR1", "NITE", "VIDEO", "SHARP", "PXL", "HDRO"]
rollback_names = ["HDR1_Rollback", "NITE_Rollback", "VIDEO_Rollback", "SHARP_Rollback", "PXL_Rollback", "HDRO_Rollback"]

print("=" * 60)
print("BSG GCam PORT CALIBRATION STATUS")
print("=" * 60)
print()

# 1. Local profile files
print("--- Local Profile Files ---")
for name in profile_names:
    f = profiles_local / f"{name}.xml"
    if f.exists():
        sha = hashlib.sha256(f.read_bytes()).hexdigest()
        size = f.stat().st_size
        print(f"  {name}.xml: {size} bytes, SHA-256={sha[:16]}...")
    else:
        print(f"  {name}.xml: NOT FOUND")

print()

# 2. Local rollback files
print("--- Local Rollback Files ---")
for name in rollback_names:
    f = rollback_local / f"{name}.xml"
    if f.exists():
        sha = hashlib.sha256(f.read_bytes()).hexdigest()
        print(f"  {name}.xml: SHA-256={sha[:16]}...")
    else:
        print(f"  {name}.xml: NOT FOUND")

print()

# 3. 64MP configs
print("--- 64MP Configuration Files ---")
lc_64 = profiles_local / "LXX521_IMX682_LMC84_LCM_64MP.xml"
bsg_64 = profiles_local / "LXX521_IMX682_LMC84_BSG_64MP.xml"

for label, f in [("LCM_64MP", lc_64), ("BSG_64MP", bsg_64)]:
    if f.exists():
        sha = hashlib.sha256(f.read_bytes()).hexdigest()
        size = f.stat().st_size
        print(f"  {label}.xml: {size} bytes, SHA-256={sha[:16]}...")
    else:
        print(f"  {label}.xml: NOT FOUND")

print()

# 4. 64MP rollback files
print("--- 64MP Rollback Files ---")
lc_64_rb = rollback_local / "LXX521_IMX682_LMC84_LCM_64MP_Rollback_Current.xml"
bsg_64_rb = rollback_local / "LXX521_IMX682_LMC84_BSG_64MP_Rollback_Current.xml"

for label, f in [("LCM_64MP_Rollback", lc_64_rb), ("BSG_64MP_Rollback", bsg_64_rb)]:
    if f.exists():
        sha = hashlib.sha256(f.read_bytes()).hexdigest()
        # Compare with base AllRounder
        base = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml")
        if base.exists():
            base_sha = hashlib.sha256(base.read_bytes()).hexdigest()
            match = "MATCH" if sha == base_sha else "MISMATCH"
            print(f"  {label}: SHA-256={sha[:16]}... vs AllRounder={base_sha[:16]}... {match}")
        else:
            print(f"  {label}: SHA-256={sha[:16]}...")
    else:
        print(f"  {label}: NOT FOUND")

print()

# 5. Phone verification
print("--- Phone /sdcard/new/ Verification ---")
print("Short-named profiles:")
for name in profile_names:
    result = subprocess.run(
        [adb, "shell", "sha256sum", f"{phone_new}/{name}.xml"],
        capture_output=True, text=True
    )
    phone_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    
    local_file = profiles_local / f"{name}.xml"
    local_sha = hashlib.sha256(local_file.read_bytes()).hexdigest() if local_file.exists() else "NOT_FOUND"
    
    match = "MATCH" if (local_sha != "NOT_FOUND" and local_sha == phone_sha) else "MISMATCH/NF"
    print(f"  {name}.xml: local={local_sha[:16] if local_sha != 'NOT_FOUND' else 'NF'}... phone={phone_sha[:16]}... {match}")

print()
print("64MP configs on phone:")
for short, label, local_path in [("LCM64", "LCM_64MP", lc_64),
                                    ("BSG64", "BSG_64MP", bsg_64)]:
    result = subprocess.run(
        [adb, "shell", "sha256sum", f"{phone_new}/{short}.xml"],
        capture_output=True, text=True
    )
    phone_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    
    local_sha = hashlib.sha256(local_path.read_bytes()).hexdigest() if local_path.exists() else "NOT_FOUND"
    match = "MATCH" if (local_sha != "NOT_FOUND" and local_sha == phone_sha) else "MISMATCH/NF"
    print(f"  {short}.xml: local={local_sha[:16] if local_sha != 'NOT_FOUND' else 'NF'}... phone={phone_sha[:16]}... {match}")

print()
print("=" * 60)
print("CALIBRATION CHECK COMPLETE")
print("=" * 60)