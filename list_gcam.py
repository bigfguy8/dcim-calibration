import os
path = r'C:\Users\l\dyad-apps\dcim-calibration\LXX521_GCam_Patch'
print("=== LXX521 GCam Patch Directory ===")
print()
for root, dirs, files in os.walk(path):
    # Skip deep drawable directories, only show top-level and key files
    level = root.replace(path, '').count(os.sep)
    if level == 0:
        print(f"Directory: {os.path.basename(root)}/")
    sub_indent = "  " * (level + 1)
    for f in files:
        full = os.path.join(root, f)
        rel = os.path.relpath(full, path)
        size = os.path.getsize(full)
        # Show all files but group by type
        if any(x in rel.lower() for x in ['xml', 'apk', 'hash', 'report', 'cfg', 'cfg', 'bsg', 'config']):
            print(f"{sub_indent}{size:>6}  {rel}")
print()
# Also list all top-level items
for item in os.listdir(path):
    full = os.path.join(path, item)
    if os.path.isfile(full):
        size = os.path.getsize(full)
        print(f"  {size:>6}  {item} (file)")
    elif os.path.isdir(full):
        print(f"  {item}/ (directory)")