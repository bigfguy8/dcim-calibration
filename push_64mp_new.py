import subprocess, pathlib

adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"
phone_new = "/sdcard/new"
phone_lmc84 = "/sdcard/LMC8.4"

# Files to push to /sdcard/new/
files_to_push = [
    # 64MP profiles
    pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles\LXX521_IMX682_LMC84_LCM_64MP.xml"),
    pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles\LXX521_IMX682_LMC84_BSG_64MP.xml"),
    # 64MP rollbacks
    pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback\LXX521_IMX682_LMC84_LCM_64MP_Rollback_Current.xml"),
    pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback\LXX521_IMX682_LMC84_BSG_64MP_Rollback_Current.xml"),
]

for f in files_to_push:
    filename = f.name
    cmd = [adb, "push", str(f), f"{phone_new}/{filename}"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    status = "SUCCESS" if result.returncode == 0 else "FAILED"
    print(f"[{status}] Push {filename} to /sdcard/new/")
    if result.returncode != 0:
        print(f"  stderr: {result.stderr[:100]}")

print()
print("=== Verify /sdcard/new/ contents ===")
result = subprocess.run([adb, "shell", "ls", phone_new], capture_output=True, text=True)
print("Files in /sdcard/new/:")
for line in result.stdout.splitlines():
    if line.strip():
        print(f"  {line.strip()}")

# Also check /sdcard/LMC8.4/ for the 64MP files
result2 = subprocess.run([adb, "shell", "ls", phone_lmc84], capture_output=True, text=True)
print()
print("Files in /sdcard/LMC8.4/ (64MP related):")
for line in result2.stdout.splitlines():
    if line.strip():
        fn = line.strip()
        if any(x in fn for x in ["LCM_64MP", "BSG_64MP", "Rollback"]):
            print(f"  {fn}")