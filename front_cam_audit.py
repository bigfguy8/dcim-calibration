import hashlib, subprocess, pathlib, re, os

# Verify front cam config integrity
print("=== FRONT CAMERA CONFIG INTEGRITY CHECK ===")
print()

# Local file SHA
lc_file = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles\LXX521_IMX682_LMC84_FRONT_CAM.xml")
lc_sha = hashlib.sha256(lc_file.read_bytes()).hexdigest()
print(f"Local FRONT_CAM.xml SHA-256: {lc_sha}")

# Rollback SHA
rb_file = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback\LXX521_IMX682_LMC84_FRONT_CAM_Rollback_Current.xml")
rb_sha = hashlib.sha256(rb_file.read_bytes()).hexdigest()
print(f"Rollback SHA-256: {rb_sha}")

# Base profile SHA
base_file = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml")
base_sha = hashlib.sha256(base_file.read_bytes()).hexdigest()
print(f"Base AllRounder SHA-256: {base_sha}")

# Check: rollback should match base
print(f"Rollback matches base: {rb_sha == base_sha}")

# Phone verification
adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"
try:
    result = subprocess.run(
        [adb, "shell", "sha256sum", "/sdcard/LMC8.4/LXX521_IMX682_LMC84_FRONT_CAM.xml"],
        capture_output=True, text=True
    )
    phone_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    print(f"Phone FRONT_CAM.xml SHA-256: {phone_sha}")
    print(f"Local matches phone: {lc_sha == phone_sha}")
    print(f"Rollback matches phone: {rb_sha == phone_sha}")
except Exception as e:
    print(f"Phone check error: {e}")

print()

# Check the key values in the front cam config
print("=== KEY VALUE ANALYSIS ===")
text = lc_file.read_text(encoding='utf-8')

# Check specific key values that should be front-camera optimized
keys_to_check = [
    "pref_camera_resolution",
    "pref_camera_hdr_plus_key", 
    "lib_denoise_key",
    "lib_sharpnessa_key",
    "lib_saturation2_key",
    "pref_noise_model_key",
    "pref_raw_key_front",
    "pref_camera_raw_output_key",
    "pref_manual_iso_noise_key_front",
]

for key in keys_to_check:
    # Search for the key
    pattern = rf'name="{key}"'
    matches = re.findall(pattern, text)
    if matches:
        # Get the value
        val_pattern = rf'name="{key}">([^<]*)</string>'
        val_match = re.search(val_pattern, text)
        if val_match:
            val = val_match.group(1)
            print(f"  {key}: {val}")
        else:
            print(f"  {key}: found but value parse error")
    else:
        print(f"  {key}: NOT FOUND in config")

print()
print("=== AUDIT COMPLETE - IDENTIFIED ISSUES ===")