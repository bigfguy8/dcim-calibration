import hashlib
from pathlib import Path

# Verify the fix
base_file = Path(r"C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml")
rollback_file = Path(r"C:\Users\l\dyad-apps\dcim-calibration\BSG_GCam_Port\rollback\LXX521_IMX682_LMC84_FRONT_CAM_Rollback_Current.xml")

base_sha = hashlib.sha256(base_file.read_bytes()).hexdigest()
rollback_sha = hashlib.sha256(rollback_file.read_bytes()).hexdigest()

print(f"Base AllRounder SHA-256: {base_sha}")
print(f"Rollback SHA-256:        {rollback_sha}")
print(f"ROLLBACK NOW MATCHES BASE: {base_sha == rollback_sha}")