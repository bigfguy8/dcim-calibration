import re

line1 = '    <string name="pref_camera_resolution">full</string>'
line2 = '    <string name="pref_model_key_tele">11</string>'

pattern = rf'^(    <string name="{re.escape("pref_camera_resolution")}">)[^<]*(</string>)$'

m = re.match(pattern, line1)
print(f'pref_camera_resolution match: {m}')
if m:
    print(f'  group 1: {m.group(1)!r}')
    print(f'  group 2: {m.group(2)!r}')

pattern2 = rf'^(    <string name="{re.escape("pref_model_key_tele")}">)[^<]*(</string>)$'
m2 = re.match(pattern2, line2)
print(f'pref_model_key_tele match: {m2}')
if m2:
    print(f'  group 1: {m2.group(1)!r}')
    print(f'  group 2: {m2.group(2)!r}')