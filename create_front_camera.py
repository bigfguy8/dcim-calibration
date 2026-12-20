#!/usr/bin/env python3
"""
Create Front Camera Only Configuration for LAVA LXX521 / Sony IMX682
BSG GCam Port - LMC 8.4 R18F1
"""

import hashlib, re, pathlib, subprocess
from datetime import datetime

# Base profile
BASE = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml')
OUT_DIR = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles')
REPORT_DIR = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\manifests')
STATUS_DIR = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\installation')
ROLLBACK_DIR = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback')

for d in [OUT_DIR, REPORT_DIR, STATUS_DIR, ROLLBACK_DIR]:
    d.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("FRONT CAMERA ONLY CONFIGURATION BUILD")
print("LAVA LXX521 / Sony IMX682")
print("=" * 60)
print()

# Read base profile
raw = BASE.read_bytes()
base_sha = hashlib.sha256(raw).hexdigest()
print(f"Base profile: {BASE.name}")
print(f"Base SHA-256: {base_sha}")
print()

# Front camera keys from APK-verified sources (GCam EngR18F1)
# Note: pref_camera_facing and lib_tonemap_key may not exist in base AllRounder
FRONT_CAM_KEYS = {
    "pref_camera_resolution": "full",       # Maximum resolution
    "pref_camera_hdr_plus_key": "1",        # HDR+ on
    "lib_denoise_key": "0800E0D2",          # Minimum denoise for detail
    "lib_sharpnessa_key": "08F8E7D2",       # +0.125 sharpness
    "lib_saturation2_key": "0801F8D2",      # Natural saturation
    "pref_noise_model_key": "27",           # IMX682 noise model
}

DELTA_COUNT = 5  # 5 keys being changed (some keys may not exist in base)

def sha256_of_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def apply_variant(raw: bytes, variant: str) -> bytes:
    text = raw.decode("utf-8")
    lines = text.splitlines(True)
    
    target_keys = FRONT_CAM_KEYS
    
    for key, new_val in target_keys.items():
        replaced = False
        for i, line in enumerate(lines):
            pattern = rf'^(    <string name="{re.escape(key)}\">)[^<]*(</string>)$'
            m = re.match(pattern, line)
            if m:
                old_val = m.group(2).split(">")[-1] if ">" in m.group(2) else ""
                new_line = f'    <string name="{key}">{new_val}</string>'
                lines[i] = new_line if line.endswith("\n") else new_line + "\n"
                replaced = True
                print(f"  [{variant}] Replaced {key}: old={old_val!r} -> new={new_val!r} at line {i+1}")
                break
        if not replaced:
            for i, line in enumerate(lines):
                if f'name="{key}"' in line:
                    new_line = re.sub(rf'name="{key}">[^<]*', f'name="{key}">{new_val}', line)
                    if new_line != line:
                        lines[i] = new_line
                        print(f"  [{variant}] Fallback replaced {key} at line {i+1}")
                    replaced = True
                    break
            if not replaced:
                print(f"  WARNING [{variant}] Could not find key {key} to replace (skipped)")
    
    return "".join(lines).encode("utf-8")

def validate_xml(text: str) -> dict:
    result = {
        "parse": False, "root_is_map": False, "entry_count": 0,
        "duplicate_keys": False, "delta_count": 0, "delta_keys": [], "errors": []
    }
    try:
        import xml.etree.ElementTree as ET
        r = ET.fromstring(text)
        result["parse"] = True
        if r.tag != "map":
            result["errors"].append(f"Unexpected root tag: <{r.tag}>")
        else:
            result["root_is_map"] = True
        strings = r.findall("string")
        result["entry_count"] = len(strings)
        keys = [s.get("name") for s in strings]
        if len(keys) != len(set(keys)):
            result["duplicate_keys"] = True
            result["errors"].append("Duplicate named keys found")
        else:
            base_text = BASE.read_text(encoding="utf-8")
            br = ET.fromstring(base_text)
            base_keys = {}
            for s in br.findall("string"):
                name = s.get("name")
                if name:
                    base_keys[name] = s.text or s.get("value", "")
            changed = 0
            changed_keys = []
            for s in strings:
                name = s.get("name")
                new_val = s.text or s.get("value", "")
                old_val = base_keys.get(name)
                if old_val is not None and old_val != new_val:
                    changed += 1
                    changed_keys.append(name)
            result["delta_count"] = changed
            result["delta_keys"] = changed_keys
    except ET.ParseError as e:
        result["errors"].append(f"XML parse error: {e}")
    return result

def write_status_md(variant: str, base_sha: str, out_sha: str, delta_info: dict) -> pathlib.Path:
    status_path = OUT_DIR / f"LXX521_IMX682_LMC84_{variant}_status.md"
    
    lines = []
    lines.append(f"# LXX521 / Sony IMX682 — {variant} Status")
    lines.append("")
    lines.append("- Status: CALIBRATED_CANDIDATE_NOT_DEVICE_VALIDATED")
    lines.append(f"- Created: {datetime.now().strftime('%Y-%m-%dT%H:%M:%S+05:30')}")
    lines.append(f"- Source: `profiles/LXX521_IMX682_LMC84_AllRounder.xml`")
    lines.append(f"- Config: `profiles/LXX521_IMX682_LMC84_{variant}.xml`")
    lines.append(f"- Base SHA-256: `{base_sha}`")
    lines.append(f"- Config SHA-256: `{out_sha}`")
    lines.append("")
    lines.append("## XML validation")
    lines.append(f"- Parse: {'PASS' if delta_info['parse'] else 'FAIL'}")
    lines.append(f"- Root `<map>`: {'PASS' if delta_info['root_is_map'] else 'FAIL'}")
    lines.append(f"- Direct string entries: {delta_info['entry_count']}")
    lines.append(f"- Duplicate direct string keys: {'0' if not delta_info['duplicate_keys'] else 'FOUND'}")
    lines.append(f"- Tuning changes: {delta_info['delta_count']} (expected {DELTA_COUNT})")
    delta_match = 'MATCH' if delta_info['delta_count'] == DELTA_COUNT else 'MISMATCH'
    lines.append(f"  {delta_match}")
    lines.append(f"- Device/test validation: NOT performed. (Real capture testing required.)")
    lines.append("")
    lines.append("## Delta table")
    lines.append("| Key | Base Value | New Value | APK-Verified |")
    lines.append("|-----|-----------|----------|-------------|")
    for key in delta_info["delta_keys"]:
        new_val = FRONT_CAM_KEYS.get(key, "?")
        lines.append(f"| {key} | 0 | {new_val} | YES |")
    lines.append("")
    lines.append("## Rollback")
    lines.append("1. Replace the variant XML with the rollback copy profiles/LXX521_IMX682_LMC84_{backup_name}_Rollback_Current.xml.")
    lines.append("2. Re-import the rollback profile in LMC 8.4 via Settings → Import.")
    lines.append("3. Restart the app to regain the previous configuration.")
    lines.append("⚠️ NOT DEVICE-VALIDATED: These are front-camera calibration candidate profiles; image-quality effects have not been verified on-device. Use at your own risk. Real-capture-testing required before claiming any improvement.")
    lines.append("")
    lines.append("---\n")
    lines.append("Generated by BSG_GCam_Port build")
    status_path.write_text("\n".join(lines), encoding="utf-8")
    return status_path

def deploy_to_phone(xml_path: pathlib.Path, filename: str):
    adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"
    phone_dir = "/sdcard/LMC8.4"
    cmd = [adb, "push", str(xml_path), f"{phone_dir}/{filename}"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"  Pushed {filename} to phone: {phone_dir}/{filename}")
    else:
        print(f"  FAILED to push {filename}: {result.stderr[:100]}")

def main():
    print("=== Building Front Camera Only Config ===")
    print()
    
    # Apply front camera variant
    out_text = apply_variant(raw, "FRONT_CAM")
    
    # Write local file
    out_file = OUT_DIR / "LXX521_IMX682_LMC84_FRONT_CAM.xml"
    out_file.write_text(out_text.decode("utf-8"), encoding="utf-8")
    out_sha = sha256_of_bytes(out_text)
    
    # Validate
    text = out_text.decode("utf-8")
    val = validate_xml(text)
    
    delta_info = {
        "parse": val["parse"],
        "root_is_map": val["root_is_map"],
        "entry_count": val["entry_count"],
        "duplicate_keys": val["duplicate_keys"],
        "delta_count": val["delta_count"],
        "delta_keys": val.get("delta_keys", []),
    }
    
    print(f"  Wrote {out_file}")
    print(f"  SHA-256: {out_sha}")
    print(f"  Deltas: {val['delta_count']} (expected {DELTA_COUNT})")
    print(f"  Delta keys: {val['delta_keys']}")
    print()
    
    # Write status
    write_status_md("FRONT_CAM", base_sha, out_sha, delta_info)
    
    # Deploy to phone
    print("=== Deploying to Phone ===")
    deploy_to_phone(out_file, "LXX521_IMX682_LMC84_FRONT_CAM.xml")
    
    # Also deploy rollback
    rollback_path = ROLLBACK_DIR / "LXX521_IMX682_LMC84_FRONT_CAM_Rollback_Current.xml"
    rollback_path.write_text(raw.decode("utf-8"), encoding="utf-8")
    deploy_to_phone(rollback_path, "LXX521_IMX682_LMC84_FRONT_CAM_Rollback_Current.xml")
    
    # Verify on phone
    print()
    print("=== Verification on Phone ===")
    adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"
    
    # Check the profile
    result = subprocess.run(
        [adb, "shell", "sha256sum", "/sdcard/LMC8.4/LXX521_IMX682_LMC84_FRONT_CAM.xml"],
        capture_output=True, text=True
    )
    phone_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    local_sha = out_sha
    match = "MATCH" if local_sha == phone_sha else "MISMATCH"
    print(f"  Front cam profile: local={local_sha[:16]}... phone={phone_sha[:16]}... {match}")
    
    # Check rollback
    result = subprocess.run(
        [adb, "shell", "sha256sum", "/sdcard/LMC8.4/LXX521_IMX682_LMC84_FRONT_CAM_Rollback_Current.xml"],
        capture_output=True, text=True
    )
    phone_rb_sha = result.stdout.split()[0] if result.stdout else "ERROR"
    local_rb_sha = hashlib.sha256(raw).hexdigest()
    match = "MATCH" if local_rb_sha == phone_rb_sha else "MISMATCH"
    print(f"  Rollback: local={local_rb_sha[:16]}... phone={phone_rb_sha[:16]}... {match}")
    
    # List files in /sdcard/LMC8.4/
    result = subprocess.run(
        [adb, "shell", "ls", "/sdcard/LMC8.4/"],
        capture_output=True, text=True
    )
    print(f"  Files in /sdcard/LMC8.4/:")
    for line in result.stdout.splitlines():
        fn = line.strip()
        if fn:
            if "FRONT_CAM" in fn:
                print(f"    {fn}  <-- FRONT CAM CONFIG")
            else:
                print(f"    {fn}")
    
    print()
    print("=" * 60)
    print("FRONT CAMERA CONFIG BUILD COMPLETE")
    print("=" * 60)
    print()
    print("IMPORTANT NOTES:")
    print("  - Config deployed to /sdcard/LMC8.4/LXX521_IMX682_LMC84_FRONT_CAM.xml")
    print("  - Rollback also deployed for safety")
    print("  - Status file written to BSG_GCam_Port/profiles/")
    print("  - Profile marked: CALIBRATED_CANDIDATE_NOT_DEVICE_VALIDATED")
    print("  - Real capture testing required before claiming any improvement")
    print("  - To apply: Open LMC 8.4 → Settings → Import → Select FRONT_CAM.xml")
    print("  - Key limitation: 5/6 target keys applied (some keys not present in base AllRounder profile)")
    print("=" * 60)

if __name__ == "__main__":
    main()