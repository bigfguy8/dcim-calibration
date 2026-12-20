import hashlib, re, pathlib
from pathlib import Path

BASE = Path(r"C:\Users\l\dyad-apps\dcim-calibration\profiles\LXX521_IMX682_LMC84_AllRounder.xml")

# Keys that should remain "0" in all variants
preserved_keys = [
    "lib_lumadhs_l2_pro_key",
    "lib_lumadls_l4_key_front",
    "pref_double_tap_key",
    "lib_contrast_2_key_front",
    "lib_saturation2_key",
    "lib_gainlarge_key_5",
    "lib_darkenlight_key_front",
    "lib_gainlarge_key_3",
    "lib_gainlarge_key_4",
    "lib_lumadms_l1_key",
    "lib_gainlarge_key_2",
    "lib_dehazedexpo_key_2",
    "lib_dehazedexpo_key_3",
    "bl0_key_front",
    "pref_max_focus_value_key",
    "lib_lumadms_l1_key",
    "lib_lumadmsabre_l5a_key",
    "pref_noise_modeler_manual_b_2_key_front",
    "pref_noise_modeler_manual_d_2_key_front",
    "pref_switch_to_previous_mode_command_string",
    "cw_rg_key_2",
    "cw_rg_key_3",
    "cw_rg_key_4",
    "cw_rg_key_5",
    "lib_hightlight2_key_2",
    "lib_hightlight2_key_3",
    "lib_hightlight2_key_4",
    "lib_hightlight2_key_5",
    "lib_volumeprocessing1_key_front",
    "lib_lumadmsabre_l5a_key_front",
    "lib_lumadh_l5_pro_key",
    "lib_smoothingnew_key_front",
    "pref_gammacurve_preset_key_5",
    "lib_lumadm_l4_key",
    "lib_lumadhs_l5_pro_key",
    "pref_gammacurve_preset_key_3",
    "pref_gammacurve_preset_key_4",
    "lib_chromaa_key_front",
    "lib_brightnessintensity_key_4",
    "lib_brightnessintensity_key_3",
    "lib_brightnessintensity_key_5",
    "lib_hdr2_key_front",
    "pref_camera_hdrplus_option_available_key",
    "lib_lumadlsabre_l1a_key_2",
    "lib_lumadlsabre_l1a_key_3",
    "lib_lumadlsabre_l1a_key_4",
    "lib_lumadlsabre_l1a_key_5",
    "lib_lumadh_l1_key_front",
    "lib_lumadls_l5_pro_key",
    "lib_lumadms_l4_key_front",
    "lib_cg5_key_3",
    "lib_cg5_key_2",
    "lib_contrast_1_pro_key",
    "lib_sabrecontrast_key_5",
    "lib_sabrecontrast_key_4",
    "lib_sabrecontrast_key_3",
    "lib_lumadls_l2_pro_key",
    "lib_lumadmsabre_l4b_key",
    "lib_sabrecontrast_key_2",
    "lib_cg6_key",
    "lib_cg5_key_5",
    "h_bg_key_front",
    "lib_cg5_key_4",
    "lib_hdrratio2_key_front",
    "lib_temporal_radius_key_front",
    "lib_hardjpgquality_key_front",
    "lib_temporalbin_key_2",
    "pref_noise_modeler_manual_c_3_key_5",
    "lib_light_key_front",
    "pref_raw_key_id4",
    "pref_noise_modeler_manual_c_3_key_3",
    "pref_noise_modeler_manual_c_3_key_4",
    "pref_noise_modeler_manual_b_1_key",
    "pref_noise_modeler_manual_d_1_key",
    "pref_noise_modeler_manual_b_3_key",
    "pref_noise_modeler_manual_d_3_key",
    "pref_model_key_front",
    "pref_camera_model_back_key",
    "pref_awb_back_key",
    "pref_enable_awb_key",
    "pref_camera_id_front_key",
    "active_cam_id_front_key",
    "h_bg_key",
    "h_bg_key_2",
    "gr_5_key",
    "pref_switch_to_previous_mode_command_string",
]

for variant in ["V11A", "V11B", "V11C"]:
    xml_path = pathlib.Path(r"C:\Users\l\dyad-apps\dcim-calibration\profiles") / f"LXX521_IMX682_LMC84_{variant}.xml"
    raw = xml_path.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    
    print(f"=== {variant} ===")
    all_ok = True
    for key in preserved_keys:
        m = re.search(rf'<string name="{key}">([^<]*)</string>', text)
        actual = m.group(1) if m else "NOT_FOUND"
        if actual != "0":
            all_ok = False
            print(f"  WARNING {key}: {actual} (expected 0)")
    if all_ok:
        print(f"  All {len(preserved_keys)} preserved keys are '0' ✓")
    print()