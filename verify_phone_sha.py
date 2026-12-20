import hashlib, subprocess

local_path = r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles\LXX521_IMX682_LMC84_BSG_HDROnly.xml'
local_sha = hashlib.sha256(open(local_path, 'rb').read()).hexdigest()

result = subprocess.run(
    [r'C:\Users\l\android-sdk\platform-tools\adb.exe', 'shell', 'sha256sum', '/sdcard/LMC8.4/LXX521_IMX682_LMC84_BSG_HDROnly.xml'],
    capture_output=True, text=True
)
phone_sha = result.stdout.split()[0]

print(f'Local:  {local_sha}')
print(f'Phone:  {phone_sha}')
match = 'YES' if local_sha == phone_sha else 'NO'
print(f'Match:  {match}')