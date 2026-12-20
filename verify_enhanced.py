import hashlib, re, pathlib

expected = {
    'BSG_HDRPlusV2': {
        'lib_denoise_key': '0800E0D2',
        'pref_camera_hdr_plus_key': '1',
        'lib_sharpnessa_key': '08C0A752',
        'lib_saturation2_key': '0801F8D2',
        'pref_camera_resolution': 'full',
        'pref_noise_model_key': '27',
    },
    'BSG_NightV2': {
        'lib_denoise_key': '0801F8D2',
        'pref_camera_hdr_plus_key': '1',
        'lib_sharpnessa_key': '08C0A752',
        'lib_saturation2_key': '0801F8D2',
        'pref_noise_model_key': '27',
        'pref_camera_resolution': 'full',
    },
    'BSG_VideoV2': {
        'lib_denoise_key': '0800E0D2',
        'pref_camera_hdr_plus_key': '0',
        'lib_sharpnessa_key': '0800E0D2',
        'lib_saturation2_key': '0800E0D2',
        'pref_camera_resolution': 'full',
        'pref_model_key_tele': '11',
    },
    'BSG_Portrait': {
        'lib_denoise_key': '0800E0D2',
        'pref_camera_hdr_plus_key': '1',
        'lib_sharpnessa_key': '08F8E7D2',
        'lib_saturation2_key': '0801F8D2',
        'pref_camera_resolution': 'full',
        'pref_noise_model_key': '27',
        'pref_model_key_tele': '11',
    },
    'BSG_Sports': {
        'lib_denoise_key': '0800E0D2',
        'pref_camera_hdr_plus_key': '0',
        'lib_sharpnessa_key': '0800E0D2',
        'lib_saturation2_key': '0800E0D2',
        'pref_camera_resolution': 'full',
        'pref_model_key_tele': '11',
    },
}

for variant in ['BSG_HDRPlusV2', 'BSG_NightV2', 'BSG_VideoV2', 'BSG_Portrait', 'BSG_Sports']:
    xml_path = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles') / f'LXX521_IMX682_LMC84_{variant}.xml'
    raw = xml_path.read_bytes()
    text = raw.decode('utf-8', errors='replace')
    
    print(f'=== {variant} ===')
    for key, val in expected[variant].items():
        m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
        actual = m.group(1) if m else 'NOT_FOUND'
        status = 'PASS' if actual == val else 'FAIL'
        print(f'  {key}: actual={actual} expected={val} {status}')