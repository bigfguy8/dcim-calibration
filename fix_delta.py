#!/usr/bin/env python3
import pathlib

p = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\build_v11_lmc84.py")
data = p.read_bytes()

# Read as text for easy replacement
text = data.decode("utf-8")

# Find and replace the delta_info dict
old = '''delta_info = {
            "parse": val["parse"],
            "root_is_map": val["root_is_map"],
            "entry_count": val["entry_count"],
            "duplicate_keys": val["duplicate_keys"],'''

new = '''delta_info = {
            "parse": val["parse"],
            "root_is_map": val["root_is_map"],
            "entry_count": val["entry_count"],
            "duplicate_keys": val["duplicate_keys"],
            "delta_keys": val["delta_keys"],'''

if old in text:
    text = text.replace(old, new)
    p.write_text(text, encoding="utf-8")
    print("Fixed delta_info")
else:
    print("Pattern not found")
    # Show what's around the delta_info line
    idx = text.find("delta_info")
    if idx >= 0:
        print(f"Found at {idx}: {text[idx:idx+200]}")