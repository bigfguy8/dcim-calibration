# LXX521_BEST.xml - status

Derived from `LXX521_TEX.xml` by `scripts/make_best_profile.py`.
Best all-round daylight profile for MGC 8.9 (BSG).

**Validation status: NOT DEVICE-VALIDATED.** No on-device A/B capture
comparison has been run for this profile (see
`analysis_results/final_calibration/final_report/IMX682_FINAL_REPORT.md` section 8).
The delta set composes repository evidence; verify quality gates with
`capture.sh` + `analyze.py` + `report.py` before treating it as proven.

## Deltas

| Key family | TEX | BEST | Keys changed | Rationale |
| :--- | :--- | :--- | ---: | :--- |
| `pref_frames_hdr_key` | 0 | 2 | 6 | enable 2-frame HDR+ merge (AI + legacy best-tuned) |
| `pref_qjpg_key` | 97 | 95 | 1 | JPEG quality 95; smaller files, no visible loss (AI + legacy best-tuned) |
| `lib_denoise_key` | 0 | 1 | 6 | enable luminance/chroma denoise (AI + legacy + IMX682 report) |
| `lib_denoisesmoothing_key` | 0 | 1 | 6 | smooth denoise transitions (AI + legacy best-tuned) |
| `lib_lumadenoise_key` | 0 | 1 | 6 | enable luma denoise at high ISO (AI + legacy + IMX682 report) |
| `lib_lumanoise_key` | 0 | 1 | 1 | main key: raise luma-noise threshold to schema floor 1.0 (legacy best-tuned + DSLR/AllInOne candidates; variant slots schema-locked at 0) |
| `pref_noise_model_key` | 0 | 1 | 1 | main key: enable the noise-model path (legacy best-tuned; variant slots schema-locked at 0) |
| `lib_preservinghigh_key` | 0 | 1 | 1 | main key: preserve high-frequency detail at full resolution (legacy best-tuned + candidates; schema floor 1.0; variant slots schema-locked at 0) |
| `lib_sharpgain_key` | 0 | 1.0 | 5 | variant slots: balanced sharpening gain; main key kept at TEX 2 |
| `lib_sharpmini_key` | 0 | 0.5 | 5 | variant slots: light micro-sharpening; main key kept at TEX 2 |
| `lib_sharpnessb_key` | 0 | 1.1 | 5 | variant slots: balanced edge definition; main key kept at TEX 2 |
| `cw_rg_key` | 0.5925 | 0.4500 | 4 | reduce warm cast on numbered 0.5925 slots per IMX682 report; main and front slots kept |

## Family detail

- Sharpness main keys stay at TEX `2`/`2`/`2`; variant slots (`_2`-`_5`, `_front`) move to `1.0` / `0.5` / `1.1`.
- `cw_rg_key` main stays at TEX `0.4` and `cw_rg_key_front` stays at TEX `0.5925` (no front-camera data); the numbered `0.5925` slots (`_2`-`_5`) move to `0.4500` per the IMX682 report (warm cast is sensor-level; R-G < 4.0 may not be reachable).
- `lib_lumanoise_key`, `pref_noise_model_key`, and `lib_preservinghigh_key` change their main keys only; numbered/front slots stay at TEX `0` because the schema locks those variants to `0`.
- `pref_preservinghigh_key` is absent from TEX and is not added.

## Evidence

- `scripts/make_ai_profile.py` / `configs/xml/LXX521_AI.status.md`:
  balanced multi-frame, denoise and sharpness tuning.
- `scripts/generate_best_tuned_config.py`: legacy LMC 8.4 best-tuned
  parameter set (reference only; not deployed by this pipeline).
- `analysis_results/final_calibration/final_report/IMX682_FINAL_REPORT.md`:
  4-key candidate (`cw_rg_key 0.5925 -> 0.4500`, sharpening `0 -> 2`)
  and the warm-cast / clipping / noise measurements.
- `configs/candidates/LXX521/`: candidate agreement on luma noise,
  noise model and high-frequency preservation.

## Preserved

- `pref_camera_hdr_plus_key` = `auto`, `pref_hdrregion_key*` = `5`
- `lib_saturation_key*`, `lib_saturation2_key*`, `pref_satCCT_B_key*`,
  contrast, AWB and colour-matrix keys unchanged
- All lens, tone-preset and feature-gate keys not listed above

## Reproduce

```bash
python3 scripts/make_best_profile.py --check
```

## Quality gates (verify on device)

- MTF50 center >= 0.30 cy/px, edge >= 0.22 cy/px
- Mean luma 100-140 DN, highlight clipping < 1%
- Green sigma <= 1.5 DN @ ISO 100 and <= 12 DN @ ISO 3200
