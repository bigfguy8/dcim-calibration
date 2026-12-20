import hashlib, re, pathlib

expected = {
    'SUPER_SHARP': {
        'lib_denoise_key': '0800E0D2',
        'lib_sharpgain_key': '08D0A752',
        'lib_sharpmini_key': '0000803E',
        'lib_sharpnessa_key': '08F8E7D2',
        'pref_camera_hdr_plus_key': '1',
    },
    'PIXEL_BINNING': {
        'pref_camera_resolution': 'medium',
        'pref_noise_model_key': '27',
        'lib_denoise_key': '0800E0D2',
        'pref_camera_hdr_plus_key': '0',
    },
}

for variant in ['SUPER_SHARP', 'PIXEL_BINNING']:
    xml_path = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\profiles') / f'LXX521_IMX682_LMC84_{variant}.xml'
    raw = xml_path.read_bytes()
    text = raw.decode('utf-8', errors='replace')
    sha = hashlib.sha256(raw).hexdigest()
    
    print(f'=== {variant} ===')
    print(f'SHA-256: {sha}')
    for key, val in expected[variant].items():
        m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
        actual = m.group(1) if m else 'NOT_FOUND'
        ok = actual == val
        status = 'PASS' if ok else 'FAIL'
        print(f'  {key}: actual={actual} expected={val} {status}')
    print()