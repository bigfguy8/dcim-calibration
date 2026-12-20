import subprocess

adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"
phone_rollback = "/sdcard/LMC8.4/LXX521_IMX682_LMC84_FRONT_CAM_Rollback_Current.xml"
local_rollback = r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback\LXX521_IMX682_LMC84_FRONT_CAM_Rollback_Current.xml"

cmd = [adb, "push", str(local_rollback), phone_rollback]
result = subprocess.run(cmd, capture_output=True, text=True)

if result.returncode == 0:
    print(f"[SUCCESS] Pushed corrected rollback to phone: {phone_rollback}")
else:
    print(f"[FAILED] Pushing rollback: {result.stderr[:100]}")