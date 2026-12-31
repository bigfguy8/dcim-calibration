#!/usr/bin/env python3
"""Generate ``LXX521_BEST.xml`` (best all-round daylight profile) from ``LXX521_TEX.xml``.

The BEST profile composes the evidence-backed tuning already present in the
repository on top of the canonical V4.1 texture-first baseline:

* balanced computational stack from the AI profile (multi-frame HDR+,
  denoise + smoothing, luma denoise, moderate sharpening, JPEG 95);
* legacy best-tuned noise handling (luma-noise threshold, noise model,
  high-frequency preservation) corroborated by the candidate profiles,
  applied to the main keys only because the variant slots are schema-locked
  at ``0``;
* the IMX682 report's conservative warm-cast reduction on the numbered
  ``cw_rg_key`` slots (``_2``..``_5``) and its sharpening targets, applied
  to the variant slots while TEX's main-sensor keys and the front slot stay
  untouched.

The delta set is intentionally small and reviewable:

==========================================  ===========  ==========
Key family                                  TEX          BEST
==========================================  ===========  ==========
pref_frames_hdr_key*                        0            2
pref_qjpg_key                               97           95
lib_denoise_key*                            0            1
lib_denoisesmoothing_key*                   0            1
lib_lumadenoise_key*                        0            1
lib_lumanoise_key (main)                    0            1
pref_noise_model_key (main)                 0            1
lib_preservinghigh_key (main)               0            1
lib_sharpgain_key (variants)                0            1.0
lib_sharpmini_key (variants)                0            0.5
lib_sharpnessb_key (variants)               0            1.1
cw_rg_key (_2.._5)                          0.5925       0.4500
==========================================  ===========  ==========

This profile is **NOT DEVICE-VALIDATED**: no on-device A/B capture
comparison exists for it. Every other key is copied verbatim from TEX,
including the main-sensor sharpness keys (value ``2``), the main
``cw_rg_key`` (``0.4``), the schema-locked variant slots of the luma-noise /
noise-model / preserving-high families, the front ``cw_rg_key`` (``0.5925``),
colour rendering, HDR region and feature gates.

Schema validation uses ``scripts/validate_profile.py`` and rejects only
violations that are new relative to the source/TEX baseline (compared by
``(kind, key)`` signature), since TEX itself still has pre-existing schema
errors.

Usage:
    python3 scripts/make_best_profile.py [--source PATH] [--output PATH] [--check]
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

try:
    from .validate_profile import find_new_violations
except ImportError:
    from validate_profile import find_new_violations

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = REPO_ROOT / "configs" / "xml" / "LXX521_TEX.xml"
DEFAULT_OUTPUT = REPO_ROOT / "configs" / "xml" / "LXX521_BEST.xml"
STATUS_PATH = DEFAULT_OUTPUT.with_suffix(".status.md")

_VARIANT_SUFFIX = r"(?:_front|_pro|_ldr|_[2-9])"
_SUFFIX = rf"{_VARIANT_SUFFIX}?"
_NUMBERED_SUFFIX = r"_[2-9]"
_SCOPE_SUFFIX = {
    "all": _SUFFIX,
    "main": "",
    "variants": _VARIANT_SUFFIX,
    "numbered": _NUMBERED_SUFFIX,
}


@dataclass(frozen=True)
class Delta:
    key: str
    old: str
    new: str
    rationale: str
    scope: str = "all"


DELTAS: tuple[Delta, ...] = (
    Delta(
        "pref_frames_hdr_key", "0", "2",
        "enable 2-frame HDR+ merge (AI + legacy best-tuned)",
    ),
    Delta(
        "pref_qjpg_key", "97", "95",
        "JPEG quality 95; smaller files, no visible loss (AI + legacy best-tuned)",
    ),
    Delta(
        "lib_denoise_key", "0", "1",
        "enable luminance/chroma denoise (AI + legacy + IMX682 report)",
    ),
    Delta(
        "lib_denoisesmoothing_key", "0", "1",
        "smooth denoise transitions (AI + legacy best-tuned)",
    ),
    Delta(
        "lib_lumadenoise_key", "0", "1",
        "enable luma denoise at high ISO (AI + legacy + IMX682 report)",
    ),
    Delta(
        "lib_lumanoise_key", "0", "1",
        "main key: raise luma-noise threshold to schema floor 1.0 "
        "(legacy best-tuned + DSLR/AllInOne candidates; variant slots schema-locked at 0)",
        scope="main",
    ),
    Delta(
        "pref_noise_model_key", "0", "1",
        "main key: enable the noise-model path "
        "(legacy best-tuned; variant slots schema-locked at 0)",
        scope="main",
    ),
    Delta(
        "lib_preservinghigh_key", "0", "1",
        "main key: preserve high-frequency detail at full resolution "
        "(legacy best-tuned + candidates; schema floor 1.0; variant slots schema-locked at 0)",
        scope="main",
    ),
    Delta(
        "lib_sharpgain_key", "0", "1.0",
        "variant slots: balanced sharpening gain; main key kept at TEX 2",
        scope="variants",
    ),
    Delta(
        "lib_sharpmini_key", "0", "0.5",
        "variant slots: light micro-sharpening; main key kept at TEX 2",
        scope="variants",
    ),
    Delta(
        "lib_sharpnessb_key", "0", "1.1",
        "variant slots: balanced edge definition; main key kept at TEX 2",
        scope="variants",
    ),
    Delta(
        "cw_rg_key", "0.5925", "0.4500",
        "reduce warm cast on numbered 0.5925 slots per IMX682 report; "
        "main and front slots kept",
        scope="numbered",
    ),
)


def _pattern(key: str, scope: str) -> re.Pattern[str]:
    suffix = _SCOPE_SUFFIX[scope]
    return re.compile(
        rf'(<string name="{re.escape(key)}{suffix}">)([^<]*)(</string>)'
    )


def apply_deltas(source_text: str) -> tuple[str, list[dict[str, object]]]:
    changes: list[dict[str, object]] = []
    output = source_text
    for delta in DELTAS:
        pattern = _pattern(delta.key, delta.scope)
        applied: list[str] = []

        def replace(match: re.Match[str]) -> str:
            current = match.group(2)
            if current != delta.old:
                return match.group(0)
            name = re.search(r'name="([^"]+)"', match.group(1))
            if name:
                applied.append(name.group(1))
            return f"{match.group(1)}{delta.new}{match.group(3)}"

        output = pattern.sub(replace, output)
        if not applied:
            raise SystemExit(
                f"[-] {delta.key}: no key with value {delta.old!r} found in source"
            )
        changes.append(
            {
                "key": delta.key,
                "changed_keys": applied,
                "old": delta.old,
                "new": delta.new,
                "rationale": delta.rationale,
                "scope": delta.scope,
                "variants_only": delta.scope == "variants",
            }
        )
    return output, changes


def _parse_map(text: str) -> dict[str, str]:
    import xml.etree.ElementTree as ET

    root = ET.fromstring(text)
    if root.tag != "map":
        raise SystemExit(f"[-] unexpected root element: <{root.tag}>")
    if len(list(root)) < 100:
        raise SystemExit("[-] profile looks truncated (<100 keys)")
    values: dict[str, str] = {}
    for element in root:
        if "name" not in element.attrib:
            raise SystemExit(f"[-] element without name: <{element.tag}>")
        name = element.attrib["name"]
        if name in values:
            raise SystemExit(f"[-] duplicate key: {name}")
        values[name] = element.text or ""
    return values


def validate_profile(text: str) -> None:
    """Structural check; schema gating happens via find_new_violations."""
    _parse_map(text)


def _value_of(text: str, key: str) -> str:
    match = re.search(
        rf'<string name="{re.escape(key)}">([^<]*)</string>', text
    )
    return match.group(1) if match else "missing"


def _family_value(source_text: str, key: str) -> str:
    """Return the value shared by the numbered/front variants of ``key``.

    Ties are resolved lexicographically so output is deterministic.
    """
    pattern = re.compile(
        rf'<string name="{re.escape(key)}(?:_front|_[2-9])">([^<]*)</string>'
    )
    values = pattern.findall(source_text)
    if not values:
        return "unknown"
    counts = Counter(values)
    most_common = max(counts.values())
    return min(value for value, count in counts.items() if count == most_common)


def _write_text(path: Path, text: str) -> None:
    """Keep the existing file's newline style so reruns change content only."""
    newline = "\r\n" if path.is_file() and b"\r\n" in path.read_bytes() else "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline=newline) as handle:
        handle.write(text)


def render_status(
    changes: list[dict[str, object]],
    source: Path,
    source_text: str,
    output_name: str = DEFAULT_OUTPUT.name,
) -> str:
    lines = [
        f"# {output_name} - status",
        "",
        f"Derived from `{source.name}` by `scripts/make_best_profile.py`.",
        "Best all-round daylight profile for MGC 8.9 (BSG).",
        "",
        "**Validation status: NOT DEVICE-VALIDATED.** No on-device A/B capture",
        "comparison has been run for this profile (see",
        "`analysis_results/final_calibration/final_report/IMX682_FINAL_REPORT.md` section 8).",
        "The delta set composes repository evidence; verify quality gates with",
        "`capture.sh` + `analyze.py` + `report.py` before treating it as proven.",
        "",
        "## Deltas",
        "",
        "| Key family | TEX | BEST | Keys changed | Rationale |",
        "| :--- | :--- | :--- | ---: | :--- |",
    ]
    for change in changes:
        lines.append(
            "| `{key}` | {old} | {new} | {count} | {why} |".format(
                key=change["key"],
                old=change["old"],
                new=change["new"],
                count=len(change["changed_keys"]),
                why=change["rationale"],
            )
        )
    lines.extend(
        [
            "",
            "## Family detail",
            "",
            f"- Sharpness main keys stay at TEX `{_value_of(source_text, 'lib_sharpgain_key')}`"
            f"/`{_value_of(source_text, 'lib_sharpmini_key')}`"
            f"/`{_value_of(source_text, 'lib_sharpnessb_key')}`; variant slots"
            " (`_2`-`_5`, `_front`) move to `1.0` / `0.5` / `1.1`.",
            f"- `cw_rg_key` main stays at TEX `{_value_of(source_text, 'cw_rg_key')}` and"
            f" `cw_rg_key_front` stays at TEX `{_value_of(source_text, 'cw_rg_key_front')}`"
            " (no front-camera data); the numbered"
            f" `{_family_value(source_text, 'cw_rg_key')}` slots (`_2`-`_5`) move to"
            " `0.4500` per the IMX682 report"
            " (warm cast is sensor-level; R-G < 4.0 may not be reachable).",
            "- `lib_lumanoise_key`, `pref_noise_model_key`, and"
            " `lib_preservinghigh_key` change their main keys only; numbered/front"
            " slots stay at TEX `0` because the schema locks those variants to `0`.",
            "- `pref_preservinghigh_key` is absent from TEX and is not added.",
            "",
            "## Evidence",
            "",
            "- `scripts/make_ai_profile.py` / `configs/xml/LXX521_AI.status.md`:",
            "  balanced multi-frame, denoise and sharpness tuning.",
            "- `scripts/generate_best_tuned_config.py`: legacy LMC 8.4 best-tuned",
            "  parameter set (reference only; not deployed by this pipeline).",
            "- `analysis_results/final_calibration/final_report/IMX682_FINAL_REPORT.md`:",
            "  4-key candidate (`cw_rg_key 0.5925 -> 0.4500`, sharpening `0 -> 2`)",
            "  and the warm-cast / clipping / noise measurements.",
            "- `configs/candidates/LXX521/`: candidate agreement on luma noise,",
            "  noise model and high-frequency preservation.",
            "",
            "## Preserved",
            "",
            f"- `pref_camera_hdr_plus_key` = `{_value_of(source_text, 'pref_camera_hdr_plus_key')}`,"
            f" `pref_hdrregion_key*` = `{_family_value(source_text, 'pref_hdrregion_key')}`",
            "- `lib_saturation_key*`, `lib_saturation2_key*`, `pref_satCCT_B_key*`,",
            "  contrast, AWB and colour-matrix keys unchanged",
            "- All lens, tone-preset and feature-gate keys not listed above",
            "",
            "## Reproduce",
            "",
            "```bash",
            "python3 scripts/make_best_profile.py --check",
            "```",
            "",
            "## Quality gates (verify on device)",
            "",
            "- MTF50 center >= 0.30 cy/px, edge >= 0.22 cy/px",
            "- Mean luma 100-140 DN, highlight clipping < 1%",
            "- Green sigma <= 1.5 DN @ ISO 100 and <= 12 DN @ ISO 3200",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail (1) if the output is missing or differs from a fresh build",
    )
    args = parser.parse_args(argv)

    if not args.source.is_file():
        print(f"[-] source profile not found: {args.source}", file=sys.stderr)
        return 2

    source_text = args.source.read_text(encoding="utf-8")
    output_text, changes = apply_deltas(source_text)
    validate_profile(output_text)
    if _parse_map(output_text).keys() != _parse_map(source_text).keys():
        print("[-] delta changed the profile key set", file=sys.stderr)
        return 1

    new_violations = find_new_violations(source_text, output_text)
    if new_violations:
        print(
            f"[-] {len(new_violations)} new schema violation(s) relative to"
            f" {args.source.name}:",
            file=sys.stderr,
        )
        for violation in new_violations:
            print(f"[-]   {violation['message']}", file=sys.stderr)
        return 1

    status_path = args.output.with_suffix(".status.md")
    expected_status = render_status(
        changes, args.source, source_text, output_name=args.output.name
    )
    if args.check:
        if not args.output.is_file():
            print(f"[-] missing {args.output}", file=sys.stderr)
            return 1
        if args.output.read_text(encoding="utf-8") != output_text:
            print(f"[-] {args.output} is out of date", file=sys.stderr)
            return 1
        if not status_path.is_file():
            print(f"[-] missing {status_path}", file=sys.stderr)
            return 1
        if status_path.read_text(encoding="utf-8") != expected_status:
            print(f"[-] {status_path} is out of date", file=sys.stderr)
            return 1
        print(f"[*] {args.output.name} is up to date")
        return 0

    _write_text(args.output, output_text)
    _write_text(status_path, expected_status)
    print(f"[*] wrote {args.output}")
    print(f"[*] wrote {status_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
