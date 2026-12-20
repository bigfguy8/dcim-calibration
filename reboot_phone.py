import subprocess
import time

adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"

print("=== Rebooting Phone ===")
result = subprocess.run([adb, "reboot"], capture_output=True, text=True)
print(f"Exit code: {result.returncode}")
if result.stdout:
    print(f"stdout: {result.stdout[:200]}")
if result.stderr:
    print(f"stderr: {result.stderr[:200]}")

# Wait a moment and check if device is back
print("Waiting 10 seconds for device to reboot...")
time.sleep(10)

print()
print("=== Checking Device Status ===")
result = subprocess.run([adb, "devices"], capture_output=True, text=True)
print(f"ADB devices output: {result.stdout}")
if result.stderr:
    print(f"ADB stderr: {result.stderr[:200]}")

# Try some ADB commands
print()
print("=== Testing ADB Commands ===")
result = subprocess.run([adb, "shell", "echo", "test"], capture_output=True, text=True)
print(f"Shell echo test: {result.stdout.strip()}")

result = subprocess.run([adb, "shell", "ls", "/sdcard/"], capture_output=True, text=True)
print(f"SD card listing: {result.stdout[:200]}")