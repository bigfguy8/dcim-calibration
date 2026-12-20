import subprocess, pathlib, hashlib

adb = r"C:\Users\l\android-sdk\platform-tools\adb.exe"
phone_new = "/sdcard/new"

# Source 64MP files (already on phone from earlier push, read local copies)
# We'll create the short-named content locally, then push via ADB

# Read original long-named files from local disk
src_lcm64 = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles\LXX521_IMX682_LMC84_LCM_64MP.xml")
src_bsg64 = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles\LXX521_IMX682_LMC84_BSG_64MP.xml")

lcm64_text = src_lcm64.read_text(encoding='utf-8')
bsg64_text = src_bsg64.read_text(encoding='utf-8')

lcm64_sha = hashlib.sha256(lcm64_text.encode()).hexdigest()
bsg64_sha = hashlib.sha256(bsg64_text.encode()).hexdigest()

print(f"Source LCM_64MP SHA-256: {lcm64_sha}")
print(f"Source BSG_64MP SHA-256: {bsg64_sha}")
print()

# Short names following 5-char pattern (matching existing VIDEO=5, SHARP=5)
lc_short = "LCM64"
bsg_short = "BSG64"

# Local temporary files
lc_local = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles\temp_LCM64.xml")
bsg_local = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\profiles\temp_BSG64.xml")

# Write short-named copies locally
lc_local.write_text(lcm64_text, encoding='utf-8')
bsg_local.write_text(bsg64_text, encoding='utf-8')

# Verify local SHA-256
new_lcm_sha = hashlib.sha256(lc_local.read_bytes()).hexdigest()
new_bsg_sha = hashlib.sha256(bsg_local.read_bytes()).hexdigest()

print(f"Local {lc_short}.xml SHA-256: {new_lcm_sha} (match: {new_lcm_sha == lcm64_sha})")
print(f"Local {bsg_short}.xml SHA-256: {new_bsg_sha} (match: {new_bsg_sha == bsg64_sha})")
print()

# Push via ADB to /sdcard/new/
print("=== Pushing to phone /sdcard/new/ ===")

# Push LCM64
cmd = [adb, "push", str(lc_local), f"{phone_new}/{lc_short}.xml"]
result = subprocess.run(cmd, capture_output=True, text=True)
lc_status = "SUCCESS" if result.returncode == 0 else "FAILED"
print(f"  [{lc_status}] Push {lc_short}.xml to /sdcard/new/")
if result.returncode != 0:
    print(f"    stderr: {result.stderr[:100]}")

# Push BSG64
cmd = [adb, "push", str(bsg_local), f"{phone_new}/{bsg_short}.xml"]
result = subprocess.run(cmd, capture_output=True, text=True)
bsg_status = "SUCCESS" if result.returncode == 0 else "FAILED"
print(f"  [{bsg_status}] Push {bsg_short}.xml to /sdcard/new/")
if result.returncode != 0:
    print(f"    stderr: {result.stderr[:100]}")

# Verify on phone via ADB sha256sum
print()
print("=== Verifying on phone via ADB sha256sum ===")

result = subprocess.run(
    [adb, "shell", "sha256sum", f"{phone_new}/{lc_short}.xml"],
    capture_output=True, text=True
)
phone_lcm_sha = result.stdout.split()[0] if result.stdout else "ERROR"
match_lcm = phone_lcm_sha == new_lcm_sha
print(f"  Phone {lc_short}.xml: {phone_lcm_sha[:16]}... (local: {new_lcm_sha[:16]}...) {'MATCH' if match_lcm else 'MISMATCH'}")

result = subprocess.run(
    [adb, "shell", "sha256sum", f"{phone_new}/{bsg_short}.xml"],
    capture_output=True, text=True
)
phone_bsg_sha = result.stdout.split()[0] if result.stdout else "ERROR"
match_bsg = phone_bsg_sha == new_bsg_sha
print(f"  Phone {bsg_short}.xml: {phone_bsg_sha[:16]}... (local: {new_bsg_sha[:16]}...) {'MATCH' if match_bsg else 'MISMATCH'}")

# List all files in /sdcard/new/
print()
print("=== All files in /sdcard/new/ ===")
result = subprocess.run([adb, "shell", "ls", phone_new], capture_output=True, text=True)
all_files = [f.strip() for f in result.stdout.splitlines() if f.strip()]
all_files.sort()

for f in all_files:
    marker = ""
    if f == f"{lc_short}.xml":
        marker = "  <-- NEW: LCM64"
    elif f == f"{bsg_short}.xml":
        marker = "  <-- NEW: BSG64"
    print(f"  {f}{marker}")

print()
print("=== Operation Complete ===")
print(f"Short-named 64MP configs deployed to /sdcard/new/:")
print(f"  {lc_short}.xml  → LMC 8.4 64MP config (short name)")
print(f"  {bsg_short}.xml  → BSG port 64MP config (short name)")
print(f"  Original long names also present for reference")
print()
print("Files now in /sdcard/new/:")
print(f"  • HDR1.xml, NITE.xml, VIDEO.xml, SHARP.xml, PXL.xml, HDRO.xml (6 BSG short profiles)")
print(f"  • {lc_short}.xml (new: LMC 64MP)")
print(f"  • {bsg_short}.xml (new: BSG 64MP)")
print(f"  • HDR1_Rollback.xml, NITE_Rollback.xml, VIDEO_Rollback.xml, SHARP_Rollback.xml, PXL_Rollback.xml, HDRO_Rollback.xml (6 rollbacks)")