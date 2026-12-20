import hashlib, subprocess

adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"

# Check phone rollback SHA
result = subprocess.run(
    [adb, "shell", "sha256sum", "/sdcard/LMC8.4/LXX521_IMX682_LMC84_FRONT_CAM_Rollback_Current.xml"],
    capture_output=True, text=True
)
phone_rb_sha = result.stdout.split()[0] if result.stdout else "ERROR"
print(f"Phone rollback SHA-256: {phone_rb_sha}")

# Local rollback SHA (after fix)
local_rb_path = r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback\LXX521_IMX682_LMC84_FRONT_CAM_Rollback_Current.xml"
with open(local_rb_path, 'rb') as f:
    local_rb_sha = hashlib.sha256(f.read()).hexdigest()
print(f"Local rollback SHA-256 (after fix): {local_rb_sha}")

print(f"Match: {phone_rb_sha == local_rb_sha if phone_rb_sha != 'ERROR' else 'N/A'}")