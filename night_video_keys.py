import re, pathlib

base = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml')
text = base.read_text('utf-8', errors='replace')

video_keys = [
    'lib_denoise_key', 'pref_camera_hdr_plus_key', 'lib_sharpnessa_key', 
    'lib_saturation2_key', 'pref_model_key_tele', 'pref_camera_resolution',
    'pref_camera_hdrplus_option_available_key', 'pref_noise_model_key',
    'lib_lumadhs_l2_pro_key', 'lib_lumadmsabre_l5a_key',
    'lib_cg5_key_2', 'lib_cg5_key_3', 'lib_cg5_key_4', 'lib_cg5_key_5',
    'pref_gammacurve_preset_key_3', 'pref_gammacurve_preset_key_4', 'pref_gammacurve_preset_key_5',
]
for key in video_keys:
    m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
    if m:
        print(f'  {key}: {m.group(1)}')
    else:
        print(f'  {key}: NOT IN BASE')