import re, pathlib
p = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml")
raw = p.read_bytes()
text = raw.decode("utf-8")
keys = ['pref_awb_key','pref_qjpg_key','pref_noise_model_key','pref_frames_hdr_key','lib_sharpnessb_key','lib_sharpgain_key','lib_sharpmini_key']
for key in keys:
    pattern = f'<string name="{key}">'
    for m in re.finditer(re.escape(pattern), text):
        start = m.start()
        end = text.find('>', start)
        if end == -1: continue
        close = text.find(f'</string>', end)
        if close == -1: continue
        value = text[end+1:close]
        line_num = text[:start].count('\n') + 1
        print(f'{key}: value={value!r} line={line_num}')