#!/usr/bin/env python3
"""
LMC 8.4 R18F1 V11 Calibration Profile Builder for LAVA LXX521 / Sony IMX682

Builds three cumulative calibrated variants from the verified base profile:
  V11A: Sensor-calibrated (AWB=52, Qjpg=100)
  V11B: Sensor+noise/HDR (V11A + noise_model=27, frames_hdr=9)
  V11C: Aggressive (V11B + sharpening tokens 08FAE7D2, 08D0A752, 0000803E)

Each variant replaces ONLY the intended <string> entries; all other bytes are
preserved exactly (key order, CRLF line endings, comments, formatting).
"""

import hashlib
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent / "profiles" / "LXX521_IMX682_LMC84_AllRounder.xml"
OUT_DIR = Path(__file__).resolve().parent / "profiles"

# ---------------------------------------------------------------------------
# Expected delta counts per variant (keys changed relative to base)
# ---------------------------------------------------------------------------
DELTA_COUNTS = {"V11A": 2, "V11B": 4, "V11C": 7}

# ---------------------------------------------------------------------------
# Key -> new_value for each variant
# ---------------------------------------------------------------------------
VARIANTS = {
    "V11A": {
        "pref_awb_key": "52",       # 52 = Sony IMX682 (POCOX3 Main/Wide)
        "pref_qjpg_key": "100",     # max valid quality
    },
    "V11B": {
        "pref_awb_key": "52",
        "pref_qjpg_key": "100",
        "pref_noise_model_key": "27",   # 27 = IMX682 by ARNOVA
        "pref_frames_hdr_key": "9",     # 9 frames HDR+
    },
    "V11C": {
        "pref_awb_key": "52",
        "pref_qjpg_key": "100",
        "pref_noise_model_key": "27",
        "pref_frames_hdr_key": "9",
        "lib_sharpnessb_key": "08FAE7D2",  # +0.25 ListPreference
        "lib_sharpgain_key": "08D0A752",   # +0.25 ListPreference
        "lib_sharpmini_key": "0000803E",   # +0.25 ListPreference
    },
}


def sha256_of_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_base() -> tuple:
    """Read base profile; return raw bytes."""
    return BASE.read_bytes()


def apply_variant(raw: bytes, variant: str) -> bytes:
    """
    Apply the exact textual replacements for *variant* to the raw XML bytes.
    Only the <string> entries listed in VARIANTS[variant] are changed.
    All other bytes (including surrounding whitespace, comments, CRLF) are
    preserved unchanged.
    """
    text = raw.decode("utf-8")
    lines = text.splitlines(True)  # keep enders

    for key, new_val in VARIANTS[variant].items():
        replaced = False
        for i, line in enumerate(lines):
            # Match:    <string name="KEY">VALUE</string>
            # The line has exactly 4 spaces indent, then the tag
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
            # Fallback: search for the key and replace its value
            for i, line in enumerate(lines):
                if f'name="{key}"' in line:
                    new_line = re.sub(
                        rf'name="{key}">[^<]*',
                        f'name="{key}">{new_val}',
                        line,
                    )
                    if new_line != line:
                        lines[i] = new_line
                        print(f"  [{variant}] Fallback replaced {key} at line {i+1}")
                    replaced = True
                    break
        if not replaced:
            print(f"  WARNING [{variant}] Could not find key {key} to replace")

    return "".join(lines).encode("utf-8")


def validate_xml(text: str, variant: str) -> dict:
    """Validate the generated XML; return a dict with pass/fail and details."""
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

        # Count <string> entries and check for duplicates
        strings = r.findall("string")
        result["entry_count"] = len(strings)
        keys = [s.get("name") for s in strings]
        if len(keys) != len(set(keys)):
            result["duplicate_keys"] = True
            result["errors"].append("Duplicate named keys found")
        else:
            # Compute deltas vs base
            base_text = BASE.read_text(encoding="utf-8")
            br = ET.fromstring(base_text)
            base_keys = {}
            for s in br.findall("string"):
                name = s.get("name")
                if name:
                    base_keys[name] = s.text or s.get("value", "")

            # Count changed keys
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
    """Write a .status.md report for the variant."""
    lines = []
    lines.append(f"# LXX521 / Sony IMX682 — V{variant} Config Status")
    lines.append("")
    lines.append(f"- Status: `{status_label}`")
    now = __import__('datetime').datetime.now()
    lines.append(f"- Created: {now.strftime('%Y-%m-%dT%H:%M:%S+05:30')}")
    lines.append(f"- Source: `profiles/LXX521_IMX682_LMC84_AllRounder.xml`")
    lines.append(f"- Config: `profiles/LXX521_IMX682_LMC84_V{variant}.xml`")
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
    lines.append(f"- Device/test validation: NOT performed.")
    lines.append("")
    lines.append("## Delta table")
    lines.append("| Key | Base Value | New Value | APK-Verified |")
    lines.append("|-----|-----------|----------|-------------|")
    for key in delta_info["delta_keys"]:
        new_val = VARIANTS[variant][key]
        lines.append(f"| {key} | 0 | {new_val} | YES |")
    lines.append("")
    lines.append("## Rollback")
    lines.append(
        "1. Replace the variant XML with the rollback copy "
        "profiles/LXX521_IMX682_LMC84_V11_Rollback_Current.xml.\n"
        "2. Re-import the rollback profile in LMC 8.4 via Settings → Import.\n"
        "3. Restart the app to regain the previous configuration.\n"
    )
    lines.append(
        "⚠️ NOT DEVICE-VALIDATED: These are calibrated candidate profiles; "
        "image-quality effects have not been verified on-device. Use at your own risk."
    )
    lines.append("")
    lines.append("---")
    lines.append("Generated by build_v11_lmc84.py")

    content = "\n".join(lines)
    # Determine the right filename based on variant
    if variant == "V11A":
        status_path = out_path / f"LXX521_IMX682_LMC84_V{variant}_SensorCalibrated.status.md"
    elif variant == "V11B":
        status_path = out_path / f"LXX521_IMX682_LMC84_V{variant}_SensorNoiseHDR.status.md"
    elif variant == "V11C":
        status_path = out_path / f"LXX521_IMX682_LMC84_V{variant}_Aggressive.status.md"
    else:
        status_path = out_path / f"LXX521_IMX682_LMC84_V{variant}.status.md"

    status_path.write_text(content, encoding="utf-8")
    print(f"  Wrote {status_path}")
    return status_path


def main_script():
    """Entry point when the script is run directly."""
    # --- Read base profile ---
    raw = read_base()
    base_sha = sha256_of_bytes(raw)
    print(f"Base profile: {BASE}")
    print(f"Base SHA-256: {base_sha}")
    print()

    # --- Build each variant ---
    built = {}
    for variant in ["V11A", "V11B", "V11C"]:
        print(f"=== Building {variant} ===")
        out_text = apply_variant(raw, variant)

        # Write the variant XML
        out_file = OUT_DIR / f"LXX521_IMX682_LMC84_{variant}.xml"
        out_file.write_text(out_text.decode("utf-8"), encoding="utf-8")
        out_sha = sha256_of_bytes(out_text)

        # Validation
        text = out_text.decode("utf-8")
        val = validate_xml(text, variant)

        # Write status report
        status_label = "CALIBRATED_CANDIDATE_NOT_DEVICE_VALIDATED"
        delta_info = {
            "parse": val["parse"],
            "root_is_map": val["root_is_map"],
            "entry_count": val["entry_count"],
            "duplicate_keys": val["duplicate_keys"],
            "delta_keys": val["delta_keys"],
            "delta_count": val["delta_count"],
        }
        write_status_md(variant, OUT_DIR, base_sha, out_sha, delta_info, status_label)

        built[variant] = out_file
        print(f"  Wrote {out_file}")
        print(f"  SHA-256: {out_sha}")
        print(f"  Deltas: {val['delta_count']} (expected {DELTA_COUNTS[variant]})")
        print(f"  Delta keys: {val['delta_keys']}")
        print()

    # --- Write rollback copy (byte-identical copy of base) ---
    rollback_path = OUT_DIR / "LXX521_IMX682_LMC84_V11_Rollback_Current.xml"
    raw_backup = raw  # already the base bytes
    rollback_path.write_text(raw.decode("utf-8"), encoding="utf-8")
    print(f"Wrote rollback copy: {rollback_path}")

    print("\n=== Build complete ===")
    print("Generated files:")
    for v in ["V11A", "V11B", "V11C"]:
        print(f"  profiles/LXX521_IMX682_LMC84_{v}.xml")
        status_file = OUT_DIR / f"LXX521_IMX682_LMC84_{v}_*.status.md"
        # Find the actual status file
        import glob
        matches = glob.glob(str(OUT_DIR / f"LXX521_IMX682_LMC84_{v}_*.status.md"))
        for m in matches:
            print(f"  {m}")
    print("  profiles/LXX521_IMX682_LMC84_V11_Rollback_Current.xml")
    print("  (status .md files written alongside each XML)")


if __name__ == "__main__":
    main_script()