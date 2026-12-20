import hashlib, re, pathlib
from pathlib import Path
import xml.etree.ElementTree as ET

BASE = Path(r"C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml")
raw = BASE.read_bytes()
text = raw.decode("utf-8")

# Apply V11A changes
lines = text.splitlines(True)
for i, line in enumerate(lines):
    if 'name="pref_awb_key"' in line:
        lines[i] = line.replace('0', '5', 1)  # just test prefix
    if 'name="pref_qjpg_key"' in line:
        lines[i] = line.replace('97', '100', 1)
text_modified = "".join(lines)

# Try parsing
try:
    r = ET.fromstring(text_modified)
    print("Parse OK")
    strings = r.findall("string")
    print(f"Entries: {len(strings)}")
    keys = [s.get("name") for s in strings]
    print(f"Unique keys: {len(set(keys))}")
    # Find changed keys
    base_text = text
    br = ET.fromstring(base_text)
    base_keys = {}
    for s in br.findall("string"):
        name = s.get("name")
        if name:
            base_keys[name] = s.text or s.get("value", "")
    changed = []
    for s in strings:
        name = s.get("name")
        new_val = s.text or s.get("value", "")
        old_val = base_keys.get(name)
        if old_val is not None and old_val != new_val:
            changed.append(name)
    print(f"Changed keys: {changed}")
except Exception as e:
    print(f"Error: {e}")

# Also try the original
try:
    r2 = ET.fromstring(text)
    print("Original parse OK")
except Exception as e:
    print(f"Original error: {e}")