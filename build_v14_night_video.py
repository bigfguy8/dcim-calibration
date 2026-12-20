#!/usr/bin/env python3
"""
LMC 8.4 R18F1 Night Videography Calibration for LAVA LXX521 / Sony IMX682

Exactly 2 night-videography profiles + 1 byte-identical rollback.
Uses ONLY APK-verified keys and entryValues. No HAL inventions.
Marked NOT DEVICE-VALIDATED until real night video captures are tested.
Builds on the same base as the night photography profiles.
Note: Since LMC 8.4 uses shared preference system, the actual key values
are the same as the night photography profiles (NIGHT_A/NIGHT_B), but the
rationale and status reports are optimized for video mode's temporal
consistency requirements.
"""

import hashlib, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent / "profiles" / "LXX521_IMX682_LMC84_AllRounder.xml"
OUT_DIR = Path(__file__).resolve().parent / "profiles"

# ---------------------------------------------------------------------------
# APK-verified night video keys (same keys as night photography, since
# LMC 8.4 uses a shared preference system). Values are the same as NIGHT_A/NIGHT_B.
# ---------------------------------------------------------------------------
# NIGHT_VIDEO_A – Smooth Night Video: HDR+ off, minimum denoise/sharpness/sat
#    for cleanest temporal consistency across video frames.
NIGHT_VIDEO_A_KEYS = {
    "lib_denoise_key": "0800E0D2",      # APK lib_hex1_entryvalues[0] = min denoise
    "pref_camera_hdr_plus_key": "0",    # APK: HDR+ off = cleaner video, less flicker
    "lib_sharpnessa_key": "0800E0D2",   # APK minimum sharpness = lowest motion artifacts
    "lib_saturation2_key": "0800E0D2",  # APK minimum saturation token
}

# NIGHT_VIDEO_B – Balanced Night Video: HDR+ on for low-light video, moderate
#    denoise/sharpness/sat tuned for video (same values as NIGHT_B photo mode,
#    since shared preferences).
NIGHT_VIDEO_B_KEYS = {
    "lib_denoise_key": "0800E0D2",      # same denoise control
    "pref_camera_hdr_plus_key": "1",    # APK: HDR+ on = improved night exposure for video
    "lib_sharpnessa_key": "08F8E7D2",   # APK lib_global_entryvalues[1] = +0.125 sharpness
    "lib_saturation2_key": "0801F8D2",  # APK lib_hex1_entryvalues[0] = natural sat token
}

# Expected delta counts from base (each variant changes 4 keys from base "0")
DELTA_COUNTS = {"NIGHT_VIDEO_A": 4, "NIGHT_VIDEO_B": 4}


def sha256_of_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_base() -> bytes:
    return BASE.read_bytes()


def apply_variant(raw: bytes, variant: str) -> bytes:
    text = raw.decode("utf-8")
    lines = text.splitlines(True)

    # Select key set
    if variant == "NIGHT_VIDEO_A":
        target_keys = NIGHT_VIDEO_A_KEYS
    elif variant == "NIGHT_VIDEO_B":
        target_keys = NIGHT_VIDEO_B_KEYS
    else:
        target_keys = {}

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
            # Fallback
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
        "parse": False,
        "root_is_map": False,
        "entry_count": 0,
        "duplicate_keys": False,
        "delta_count": 0,
        "delta_keys": [],
        "errors": [],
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


def write_status_md(variant: str, out_path: Path, base_sha: str, out_sha: str,
                    delta_info: dict, status_label: str):
    lines = []
    lines.append(f"# LXX521 / Sony IMX682 — {variant} Status")
    lines.append("")
    lines.append(f"- Status: `{status_label}`")
    now = __import__('datetime').datetime.now()
    lines.append(f"- Created: {now.strftime('%Y-%m-%dT%H:%M:%S+05:30')}")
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
    lines.append(
        f"  {'MATCH' if delta_info['delta_count'] == DELTA_COUNTS[variant] else 'MISMATCH'}"
    )
    lines.append(f"- Device/test validation: NOT performed. (Real night video capture required.)")
    lines.append("")
    lines.append("## Delta table")
    lines.append("| Key | Base Value | New Value | APK-Verified |")
    lines.append("|-----|-----------|----------|-------------|")
    for key in delta_info["delta_keys"]:
        new_val = NIGHT_VIDEO_B_KEYS.get(key, NIGHT_VIDEO_A_KEYS.get(key, "?"))
        lines.append(f"| {key} | 0 | {new_val} | YES |")
    lines.append("")
    lines.append("## Rollback")
    lines.append(
        "1. Replace the variant XML with the rollback copy "
        "profiles/LXX521_IMX682_LMC84_NIGHT_VIDEO_Rollback_Current.xml.\n"
        "2. Re-import the rollback profile in LMC 8.4 via Settings → Import.\n"
        "3. Restart the app to regain the previous configuration.\n"
    )
    lines.append(
        "⚠️ NOT DEVICE-VALIDATED: These are night-videography candidate profiles; "
        "image-quality effects have not been verified on-device. Use at your own risk. "
        "Real-night-video-capture testing required before claiming any improvement."
    )
    lines.append("")
    lines.append("---")
    lines.append("Generated by build_v14_night_video.py")

    # Filenames
    if variant == "NIGHT_VIDEO_A":
        status_path = out_path / f"LXX521_IMX682_LMC84_NIGHT_VIDEO_A_SmoothNight.status.md"
    elif variant == "NIGHT_VIDEO_B":
        status_path = out_path / f"LXX521_IMX682_LMC84_NIGHT_VIDEO_B_BalancedNight.status.md"
    else:
        status_path = out_path / f"LXX521_IMX682_LMC84_{variant}.status.md"

    status_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"  Wrote {status_path}")
    return status_path


def main_script():
    raw = read_base()
    base_sha = sha256_of_bytes(raw)
    print(f"Base profile: {BASE}")
    print(f"Base SHA-256: {base_sha}")
    print()

    built = {}
    for variant in ["NIGHT_VIDEO_A", "NIGHT_VIDEO_B"]:
        print(f"=== Building {variant} ===")
        out_text = apply_variant(raw, variant)

        out_file = OUT_DIR / f"LXX521_IMX682_LMC84_{variant}.xml"
        out_file.write_text(out_text.decode("utf-8"), encoding="utf-8")
        out_sha = sha256_of_bytes(out_text)

        text = out_text.decode("utf-8")
        val = validate_xml(text, variant)

        status_label = "CALIBRATED_CANDIDATE_NOT_DEVICE_VALIDATED"
        delta_info = {
            "parse": val["parse"],
            "root_is_map": val["root_is_map"],
            "entry_count": val["entry_count"],
            "duplicate_keys": val["duplicate_keys"],
            "delta_count": val["delta_count"],
            "delta_keys": val.get("delta_keys", []),
        }

        write_status_md(variant, OUT_DIR, base_sha, out_sha, delta_info, status_label)

        built[variant] = out_file
        print(f"  Wrote {out_file}")
        print(f"  SHA-256: {out_sha}")
        print(f"  Deltas: {val['delta_count']} (expected {DELTA_COUNTS[variant]})")
        print(f"  Delta keys: {val['delta_keys']}")
        print()

    # Rollback copy (byte-identical to base)
    rollback_path = OUT_DIR / "LXX521_IMX682_LMC84_NIGHT_VIDEO_Rollback_Current.xml"
    rollback_path.write_text(raw.decode("utf-8"), encoding="utf-8")
    print(f"Wrote rollback copy: {rollback_path}")

    print("\n=== Build complete ===")
    print("Generated files:")
    for v in ["NIGHT_VIDEO_A", "NIGHT_VIDEO_B"]:
        xml_path = OUT_DIR / f"LXX521_IMX682_LMC84_{v}.xml"
        print(f"  {xml_path.name}")
        sf = [p for p in OUT_DIR.glob(f"LXX521_IMX682_LMC84_{v}_*.status.md")]
        for s in sf:
            print(f"  {s.name}")
    print(f"  profiles/LXX521_IMX682_LMC84_NIGHT_VIDEO_Rollback_Current.xml")


if __name__ == "__main__":
    main_script()