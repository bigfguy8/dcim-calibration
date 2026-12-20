#!/usr/bin/env python3
import pathlib

p = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\build_v12_lmc84.py")
data = p.read_bytes()
text = data.decode("utf-8")

# Add delta_keys to the result dict initialization
old = '''    "parse": False,
        "root_is_map": False,
        "entry_count": 0,
        "duplicate_keys": False,
        "delta_count": 0,
        "delta_keys": [],'''

new = '''    "parse": False,
        "root_is_map": False,
        "entry_count": 0,
        "duplicate_keys": False,
        "delta_count": 0,
        "delta_keys": [],'''

# Actually, the delta_keys is already in the initial dict. The issue is that
# it's not being set in the delta_info passed to write_status_md.
# Let me check the actual issue.

# The problem is that delta_info is built from val dict, and val["delta_keys"]
# only gets set in the else branch of validate_xml. Let me add it unconditionally.

# Find and fix the delta_info construction
old2 = '''    except ET.ParseError as e:
        result["errors"].append(f"XML parse error: {e}")

    return result'''

new2 = '''    except ET.ParseError as e:
        result["errors"].append(f"XML parse error: {e}")

    # Ensure delta_keys always exists
    if "delta_keys" not in result:
        result["delta_keys"] = []

    return result'''

if old2 in text:
    text = text.replace(old2, new2)
    p.write_text(text, encoding="utf-8")
    print("Fixed delta_keys issue")
else:
    print("Pattern not found, showing what's around delta_keys")
    idx = text.find("delta_keys")
    if idx >= 0:
        print(f"Found at {idx}: {text[idx:idx+200]}")