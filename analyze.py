import hashlib, pathlib, subprocess

print('=== LXX521 BSG GCam Build Analysis ===')
print()

# 1. Base profile analysis
base = pathlib.Path('profiles/LXX521_IMX682_LMC84_AllRounder.xml')
raw = base.read_bytes()
text = raw.decode('utf-8', errors='replace')
sha = hashlib.sha256(raw).hexdigest()
print(f'1. Base profile:')
print(f'   {base.name}: {len(raw)} bytes, SHA-256={sha}')
print(f'   String entries: {len([e for e in text.splitlines() if "<string" in e])}')
print()

# 2. Deployed profiles on phone
result = subprocess.run(
    ['C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe', 'shell', 'ls', '/sdcard/LMC8.4/'],
    capture_output=True, text=True
)
print(f'2. Files on phone /sdcard/LMC8.4/:')
for line in result.stdout.splitlines():
    if line.strip():
        print(f'   {line.strip()}')
print()

# 3. Device model
result = subprocess.run(
    ['C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe', 'shell', 'getprop', 'ro.product.model'],
    capture_output=True, text=True
)
print(f'3. Device model: {result.stdout.strip()}')
print()

# 4. LMC version
result = subprocess.run(
    ['C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe', 'shell', 'dumpsys', 'package', 'com.google.android.GoogleCameraEngR18F1'],
    capture_output=True, text=True
)
if 'versionName=8.4.300.414775575.18' in result.stdout:
    print(f'4. LMC version: Confirmed R18F1')
else:
    print(f'4. LMC version: Check failed')
print()

# 5. Check a few key APK values
result = subprocess.run(
    ['C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe', 'shell', 'cat', '/data/data/com.google.android.GoogleCameraEngR18F1/shared_prefs/com.google.android.GoogleCameraEngR18F1_preferences.xml'],
    capture_output=True, text=True
)
import re
for key in ['pref_awb_key', 'pref_qjpg_key', 'pref_noise_model_key', 'pref_frames_hdr_key']:
    m = re.search(rf'<string name="{key}">([^<]*)</string>', result.stdout)
    if m:
        print(f'   {key}: {m.group(1)}')
print()

# 6. Device characteristics
result = subprocess.run(
    ['C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe', 'shell', 'getprop', 'ro.product.board'],
    capture_output=True, text=True
)
print(f'6. Board: {result.stdout.strip()}')

result = subprocess.run(
    ['C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe', 'shell', 'getprop', 'ro.hwui.texture_cache_backend'],
    capture_output=True, text=True
)
print(f'   Texture cache: {result.stdout.strip()}')

result = subprocess.run(
    ['C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe', 'shell', 'getprop', 'ro.hwui.gradient_cache_backend'],
    capture_output=True, text=True
)
print(f'   Gradient cache: {result.stdout.strip()}')

print('\\n=== Analysis Complete ===')
PYEOF