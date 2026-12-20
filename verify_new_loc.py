import hashlib, subprocess, os

profiles = ["HDR1", "NITE", "VIDEO", "SHARP", "PXL", "HDRO"]

print("=== SHA-256 Verification: New Location ===")
print()

for name in profiles:
    # Phone new location
    result = subprocess.run(
        [r'C:\Users\l\android-sdk\platform-tools\adb.exe', 'shell', 'sha256sum', f"/sdcard/new/{name}.xml"],
        capture_output=True, text=True
    )
    phone_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    
    # Local file
    local_path = f"BSG_GCam_Port/profiles/{name}.xml"
    local_sha = hashlib.sha256(open(local_path, 'rb').read()).hexdigest() if os.path.exists(local_path) else "NOT_FOUND"
    
    match = "MATCH" if local_sha == phone_sha else "MISMATCH"
    print(f"{name}: local={local_sha[:16]}... phone={phone_sha[:16]}... {match}")

print()
print("=== Verification Complete ===")