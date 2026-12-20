import re, pathlib

base = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml')
text = base.read_text('utf-8')
unused = ['lib_denoise_key','lib_sharpnessa_key','lib_contrast_key','lib_saturation2_key',
           'pref_camera_hdr_plus_key','pref_color_key','pref_model_key_tele']
for key in unused:
    m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
    if m:
        print(f'  {key}: {m.group(1)}')
    else:
        print(f'  {key}: WILL BE NEW DELTA (not in base)')