#!/usr/bin/env python3
import pathlib

p = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\build_v11_lmc84.py")
data = p.read_bytes()
text = data.decode("utf-8")

# Fix the filename generation - remove the V prefix since variant already has it
old = """f"LXX521_IMX682_LMC84_V{variant}_SensorCalibrated.status.md"""
new = """f"LXX521_IMX682_LMC84_{variant}_SensorCalibrated.status.md"""

old2 = """f"LXX521_IMX682_LMC84_V{variant}_SensorNoiseHDR.status.md"""
new2 = """f"LXX521_IMX682_LMC84_{variant}_SensorNoiseHDR.status.md"""

old3 = """f"LXX521_IMX682_LMC84_V{variant}_Aggressive.status.md"""
new3 = """f"LXX521_IMX682_LMC84_{variant}_Aggressive.status.md"""

count = 0
if old in text:
    text = text.replace(old, new)
    count += 1
if old2 in text:
    text = text.replace(old2, new2)
    count += 1
if old3 in text:
    text = text.replace(old3, new3)
    count += 1

if count > 0:
    p.write_text(text, encoding="utf-8")
    print(f"Fixed {count} filename patterns")
else:
    print("No patterns found")