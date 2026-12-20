import subprocess, re

aapt2 = r"C:\Users\l\android-sdk\build-tools\34.0.0\aapt2.exe"
apk = r"C:\Users\l\dyad-apps\dcim-calibration\LXX521_GCam_Patch\apk\GCam_EngR18F1_original.apk"

def run(*a): return subprocess.check_output([aapt2,*a],text=True,encoding='utf-8',errors='replace')

# Check pref_camera_hdr_plus_key
xml = run('dump','xmltree',apk,'--file','res/xml/camera_preferences.txt')
# Actually let's check resources for HDR plus key
res = run('dump','resources',apk)
print("=== pref_camera_hdr_plus_key ===")
for line in res.splitlines():
    if 'hdr_plus' in line.lower() or 'HDR+' in line:
        print(line)

# Check model_entryvalues
print("\n=== model_entryvalues ===")
# 0x7f030002 was the model array earlier
# Let's check 0x7f030171/0x7f030172 which might be used
res2 = run('dump','resources',apk)
for line in res2.splitlines():
    if 'model_entry' in line.lower():
        print(line)

# Check saturation2_key and contrast_key in XML
print("\n=== Checking base XML for unused keys ===")
with open(r'C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml','r') as f:
    text = f.read()
unused = ['lib_denoise_key','lib_sharpnessa_key','lib_contrast_key','lib_saturation2_key',
           'pref_camera_hdr_plus_key','pref_color_key','pref_model_key_tele',
           'pref_iso_noise_key','pref_iso_noise_coeff_key']
for key in unused:
    m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
    if m:
        print(f'  {key}: {m.group(1)}')
    else:
        print(f'  {key}: NOT FOUND (would be new delta)')