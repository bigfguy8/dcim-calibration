import pathlib, re

BASE = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml')
text = BASE.read_text(encoding='utf-8')

missing_keys = ['frame_count_b_photo_0', 'frame_count_b_ns_0']
for key in missing_keys:
    count = text.count(key)
    pattern = rf'name="{key}"'
    m_count = len(re.findall(pattern, text))
    print(f"{key}: total_occurrences={count}, name=attribute_occurrences={m_count}")

print("\nLines containing missing keys:")
for i, line in enumerate(text.splitlines()):
    for key in missing_keys:
        if key in line:
            print(f"  Line {i+1}: {line[:120]}")