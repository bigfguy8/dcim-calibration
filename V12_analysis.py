import hashlib, re, pathlib, subprocess

print('=== V12 Calibration Build Analysis ===')
print()

# Check base profile
base = pathlib.Path('profiles/LXX521_IMX682_LMC84_AllRounder.xml')
raw = base.read_bytes()
sha = hashlib.sha256(raw).hexdigest()
text = raw.decode('utf-8')
print(f'Base profile: {base.name}')
print(f'  Size: {len(raw)} bytes')
print(f'  SHA-256: {sha}')
print(f'  String entries: {len([e for e in text.splitlines() if "<string" in e])}')
print()

# Check what V11A changed
for key in ['pref_awb_key', 'pref_qjpg_key']:
    m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
    if m:
        print(f'  {key}: {m.group(1)}')

# Check V11B changes  
for key in ['pref_noise_model_key', 'pref_frames_hdr_key']:
    m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
    if m:
        print(f'  {key}: {m.group(1)}')

# Check V11C changes
for key in ['lib_sharpnessb_key', 'lib_sharpgain_key', 'lib_sharpmini_key']:
    m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
    if m:
        print(f'  {key}: {m.group(1)}')

print()

# Check deployed files on phone
result = subprocess.run(
    ['C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe', 'shell', 'ls', '/sdcard/LMC8.4/'],
    capture_output=True, text=True
)
print('Files on phone /sdcard/LMC8.4/:')
for line in result.stdout.splitlines():
    if '.xml' in line:
        print(f'  {line}')

print()

# Check current status
result2 = subprocess.run(
    ['C:\\Users\\l\\android-sdk\\platform-tools\\adb.exe', 'shell', 'dumpsys', 'package', 'com.google.android.GoogleCameraEngR18F1'],
    capture_output=True, text=True
)
if 'versionName=8.4.300.414775575.18' in result2.stdout:
    print('LMC 8.4 R18F1 confirmed on device')
else:
    print('LMC version check failed')