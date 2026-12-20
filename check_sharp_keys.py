import re, pathlib

base = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml')
text = base.read_text('utf-8', errors='replace')

# Check which sharpness-related keys are in base at "0"
sharp_keys = ['lib_sharpnessa_key', 'lib_sharpgain_key', 'lib_sharpmini_key', 'lib_denoise_key', 'lib_contrast_key']
for key in sharp_keys:
    m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
    if m:
        print(f'  {key}: {m.group(1)} (in base at "0")')
    else:
        print(f'  {key}: NOT IN BASE')

# Check resolution key
m = re.search(r'<string name="pref_camera_resolution">([^<]*)</string>', text)
if m:
    print(f'  pref_camera_resolution: {m.group(1)} (in base)')
else:
    print(f'  pref_camera_resolution: NOT IN BASE')

# Check model key
m = re.search(r'<string name="pref_model_key_tele">([^<]*)</string>', text)
if m:
    print(f'  pref_model_key_tele: {m.group(1)} (in base)')
else:
    print(f'  pref_model_key_tele: NOT IN BASE')