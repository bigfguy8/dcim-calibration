import re, pathlib

base = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml')
text = base.read_text('utf-8', errors='replace')

night_keys = ['lib_denoise_key', 'pref_camera_hdr_plus_key', 'lib_sharpnessa_key', 'lib_saturation2_key', 'pref_model_key_tele']
for key in night_keys:
    m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
    if m:
        print(f'  {key}: {m.group(1)} (present in base)')
    else:
        print(f'  {key}: NOT IN BASE')