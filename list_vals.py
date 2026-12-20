import re, pathlib

base = pathlib.Path(r'C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml')
text = base.read_text('utf-8', errors='replace')

entries = re.findall(r'<string name="([^"]+)">([^<]*)</string>', text)
unique_vals = set()
for name, val in entries:
    unique_vals.add(val)

print(f'Total unique string values: {len(unique_vals)}')
print()
# Show non-obvious ones
for val in sorted(unique_vals, key=lambda v: (len(v), v)):
    if val and val not in ('0', 'auto', 'full', '1', '-1', '-2', '-'):
        print(f'  "{val}"')