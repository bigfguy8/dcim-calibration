import hashlib, re, pathlib
from pathlib import Path

BASE = Path(r"C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml")

expected = {
    "V11A": {"pref_awb_key": "52", "pref_qjpg_key": "100"},
    "V11B": {"pref_awb_key": "52", "pref_qjpg_key": "100", "pref_noise_model_key": "27", "pref_frames_hdr_key": "9"},
    "V11C": {"pref_awb_key": "52", "pref_qjpg_key": "100", "pref_noise_model_key": "27", "pref_frames_hdr_key": "9", "lib_sharpnessb_key": "08FAE7D2", "lib_sharpgain_key": "08D0A752", "lib_sharpmini_key": "0000803E"},
}

for variant in ["V11A", "V11B", "V11C"]:
    xml_path = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\profiles") / f"LXX521_IMX682_LMC84_{variant}.xml"
    raw = xml_path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    sha = hashlib.sha256(raw).hexdigest()
    
    print(f"=== {variant} ===")
    print(f"SHA-256: {sha}")
    for key, val in expected[variant].items():
        m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
        actual = m.group(1) if m else "NOT_FOUND"
        ok = actual == val
        print(f"  {key}: actual={actual} expected={val} {'PASS' if ok else 'FAIL'}")
    print()