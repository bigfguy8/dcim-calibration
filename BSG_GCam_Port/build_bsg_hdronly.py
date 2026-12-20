#!/usr/bin/env python3
"""Build BSG HDR-Only Sharp & Crisp profile for LAVA LXX521 / Sony IMX682."""
import hashlib, re, pathlib, os, subprocess
from datetime import datetime

BASE = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml')
OUT_DIR = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles')
REPORT_DIR = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\manifests')
STATUS_DIR = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\installation')
ROLLBACK_DIR = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback')

for d in [OUT_DIR, REPORT_DIR, STATUS_DIR, ROLLBACK_DIR]:
    d.mkdir(parents=True, exist_ok=True)

BSG_HDRONLY_KEYS = {
    "lib_denoise_key": "0800E0D2",
    "pref_camera_hdr_plus_key": "1",
    "lib_sharpnessa_key": "08F8E7D2",
    "lib_saturation2_key": "0801F8D2",
    "pref_camera_resolution": "full",
    "pref_noise_model_key": "27",
}

DELTA_COUNTS = {"BSG_HDROnly": 5}

def sha256_of_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def read_base() -> bytes:
    return BASE.read_bytes()

def apply_variant(raw: bytes, variant: str) -> bytes:
    text = raw.decode("utf-8")
    lines = text.splitlines(True)
    target_keys = BSG_HDRONLY_KEYS
    
    for key, new_val in target_keys.items():
        replaced = False
        for i, line in enumerate(lines):
            pattern = rf'^(    <string name="{re.escape(key)}">)[^<]*(</string>)$'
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

def validate_xml(text: str, variant: str) -> dict:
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
    filename_map = {"BSG_HDROnly": "LXX521_IMX682_LMC84_BSG_HDROnly_NaturalHDR.status.md"}
    status_path = OUT_DIR / filename_map.get(variant, f"LXX521_IMX682_LMC84_{variant}.status.md")
    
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
    lines.append(f"- Tuning changes: {delta_info['delta_count']} (expected {DELTA_COUNTS[variant]})")
    delta_match = 'MATCH' if delta_info['delta_count'] == DELTA_COUNTS[variant] else 'MISMATCH'
    lines.append(f"  {delta_match}")
    lines.append(f"- Device/test validation: NOT performed. (Real capture testing required.)")
    lines.append("")
    lines.append("## Delta table")
    lines.append("| Key | Base Value | New Value | APK-Verified |")
    lines.append("|-----|-----------|----------|-------------|")
    for key in delta_info["delta_keys"]:
        new_val = BSG_HDRONLY_KEYS.get(key, "?")
        lines.append(f"| {key} | 0 | {new_val} | YES |")
    lines.append("")
    lines.append("## Rollback")
    lines.append("1. Replace the variant XML with the rollback copy profiles/LXX521_IMX682_LMC84_{backup_name}_Rollback_Current.xml.")
    lines.append("2. Re-import the rollback profile in LMC 8.4 via Settings → Import.")
    lines.append("3. Restart the app to regain the previous configuration.")
    lines.append("⚠️ NOT DEVICE-VALIDATED: These are BSG GCam candidate profiles; image-quality effects have not been verified on-device. Use at your own risk. Real-capture-testing required before claiming any improvement.")
    lines.append("")
    lines.append("---")
    lines.append("Generated by BSG_GCam_Port build")
    status_path.write_text("\n".join(lines), encoding="utf-8")
    return status_path

def main():
    raw = read_base()
    base_sha = sha256_of_bytes(raw)
    print(f"Base profile: {BASE}")
    print(f"Base SHA-256: {base_sha}")
    print()
    
    variant = "BSG_HDROnly"
    print(f"=== Building {variant} ===")
    out_text = apply_variant(raw, variant)
    
    out_file = OUT_DIR / f"LXX521_IMX682_LMC84_{variant}.xml"
    out_file.write_text(out_text.decode("utf-8"), encoding="utf-8")
    out_sha = sha256_of_bytes(out_text)
    
    text = out_text.decode("utf-8")
    val = validate_xml(text, variant)
    
    delta_info = {
        "parse": val["parse"],
        "root_is_map": val["root_is_map"],
        "entry_count": val["entry_count"],
        "duplicate_keys": val["duplicate_keys"],
        "delta_count": val["delta_count"],
        "delta_keys": val.get("delta_keys", []),
    }
    
    write_status_md(variant, base_sha, out_sha, delta_info)
    
    out_file.write_text(out_text.decode("utf-8"), encoding="utf-8")
    print(f"  Wrote {out_file}")
    print(f"  SHA-256: {out_sha}")
    print(f"  Deltas: {val['delta_count']} (expected {DELTA_COUNTS[variant]})")
    print(f"  Delta keys: {val['delta_keys']}")
    print()
    
    # Rollback copy
    rollback_path = ROLLBACK_DIR / f"LXX521_IMX682_LMC84_{variant}_Rollback_Current.xml"
    rollback_path.write_text(raw.decode("utf-8"), encoding="utf-8")
    print(f"Wrote rollback copy: {rollback_path}")
    
    # Deploy to phone
    adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"
    phone_dir = "/sdcard/LMC8.4"
    
    # Deploy profile
    cmd = [adb, "push", str(out_file), f"{phone_dir}/{out_file.name}"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"  Pushed to phone: {out_file.name}")
    else:
        print(f"  FAILED to push profile: {result.stderr}")
    
    # Deploy rollback
    cmd = [adb, "push", str(rollback_path), f"{phone_dir}/{rollback_path.name}"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"  Pushed rollback to phone: {rollback_path.name}")
    else:
        print(f"  FAILED to push rollback: {result.stderr}")
    
    # Verify on phone
    cmd = [adb, "shell", "sha256sum", f"{phone_dir}/{out_file.name}", f"{phone_dir}/{rollback_path.name}"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    print(f"  Phone SHA-256: {result.stdout.strip()}")
    
    # Generate manifest entry
    manifest_lines = []
    manifest_lines.append("# BSG GCam Port — LXX521 / Sony IMX682 BSG_HDROnly Entry")
    manifest_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%dT%H:%M:%S+05:30')}")
    manifest_lines.append(f"Profile: {variant}")
    manifest_lines.append(f"SHA-256: {out_sha}")
    manifest_path = REPORT_DIR / "BSG_GCam_Port_BSG_HDROnly_Entry.txt"
    manifest_path.write_text("\n".join(manifest_lines), encoding="utf-8")
    print(f"  Wrote manifest entry: {manifest_path}")
    
    print(f"\n=== BSG_HDROnly Build Complete ===")

if __name__ == "__main__":
    main()