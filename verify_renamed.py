import hashlib, subprocess, os

profiles = ["HDR1", "NITE", "VIDEO", "SHARP", "PXL", "HDRO"]

print("=== SHA-256 Verification: Local vs Phone ===")
print()

for name in profiles:
    # Local
    local_path = f"BSG_GCam_Port/profiles/{name}.xml"
    if os.path.exists(local_path):
        local_sha = hashlib.sha256(open(local_path, 'rb').read()).hexdigest()
    else:
        local_sha = "NOT_FOUND"
    
    # Phone
    result = subprocess.run(
        [r'C:\Users\l\android-sdk\platform-tools\adb.exe', 'shell', 'sha256sum', f"/sdcard/LMC8.4/{name}.xml"],
        capture_output=True, text=True
    )
    phone_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    
    match = "MATCH" if local_sha == phone_sha else "MISMATCH"
    print(f"{name}: local={local_sha[:16]}... phone={phone_sha[:16]}... {match}")