import hashlib, re, pathlib

expected = {
    'BSG_HDRPlus': {
        'lib_denoise_key': '0800E0D2',
        'pref_camera_hdr_plus_key': '1',
        'lib_sharpnessa_key': '08F8E7D2',
        'lib_saturation2_key': '0801F8D2',
        'pref_camera_resolution': 'full',
        'pref_noise_model_key': '27',
    },
    'BSG_Night': {
        'lib_denoise_key': '0800E0D2',
        'pref_camera_hdr_plus_key': '1',
        'lib_sharpnessa_key': '08C0A752',
        'lib_saturation2_key': '0801F8D2',
        'pref_noise_model_key': '27',
        'pref_camera_resolution': 'full',
    },
    'BSG_Video': {
        'lib_denoise_key': '0800E0D2',
        'pref_camera_hdr_plus_key': '0',
        'lib_sharpnessa_key': '0800E0D2',
        'lib_saturation2_key': '0800E0D2',
        'pref_camera_resolution': 'full',
        'pref_model_key_tele': '11',
    },
    'BSG_SuperSharp': {
        'lib_denoise_key': '0800E0D2',
        'pref_camera_hdr_plus_key': '1',
        'lib_sharpnessa_key': '08F8E7D2',
        'lib_sharpgain_key': '08D0A752',
        'lib_sharpmini_key': '0000803E',
        'pref_camera_resolution': 'full',
        'pref_model_key_tele': '11',
    },
    'BSG_PixelBinning': {
        'pref_camera_resolution': 'medium',
        'pref_noise_model_key': '27',
        'lib_denoise_key': '0800E0D2',
        'pref_camera_hdr_plus_key': '0',
        'pref_model_key_tele': '11',
    },
}

for variant in ['BSG_HDRPlus', 'BSG_Night', 'BSG_Video', 'BSG_SuperSharp', 'BSG_PixelBinning']:
    xml_path = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles') / f'LXX521_IMX682_LMC84_{variant}.xml'
    raw = xml_path.read_bytes()
    text = raw.decode('utf-8', errors='replace')
    sha = hashlib.sha256(raw).hexdigest()
    
    print(f'=== {variant} ===')
    print(f'SHA-256: {sha}')
    for key, val in expected[variant].items():
        m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
        actual = m.group(1) if m else 'NOT_FOUND'
        status = 'PASS' if actual == val else 'FAIL'
        print(f'  {key}: actual={actual} expected={val} {status}')