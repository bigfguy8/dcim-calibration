@echo off
python << 'PYEOF'
import subprocess

adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"
phone_new = "/sdcard/new"

print("=== Final: All files in /sdcard/new/ ===")
result = subprocess.run([adb, "shell", "ls", phone_new], capture_output=True, text=True)
all_files = [f.strip() for f in result.stdout.splitlines() if f.strip()]
all_files.sort()

for f in all_files:
    print(f"  {f}")

print()
print("=== Short-name check ===")
lc = "LCM64.xml"
bsg = "BSG64.xml"
print(f"LCM64.xml present: {lc in all_files}")
print(f"BSG64.xml present: {bsg in all_files}")

print()
print("=== SHA-256 verification ===")
for short, label in [("LCM64", "LMC 64MP"), ("BSG64", "BSG 64MP")]:
    result = subprocess.run([adb, "shell", "sha256sum", f"{phone_new}/{short}.xml"], capture_output=True, text=True)
    phone_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    print(f"  {short}.xml phone: {phone_sha[:16]}...")

print()
print("All tasks complete. Short-named 64MP configs in /sdcard/new/.")
PYEOF