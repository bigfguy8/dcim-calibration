#!/usr/bin/env python3
"""Reproducibility, delta and schema-gate checks for the BEST profile."""

from __future__ import annotations

import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parent
XML_DIR = REPO / "configs" / "xml"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
import make_best_profile as mbp  # noqa: E402
import validate_profile as vp  # noqa: E402


def _load(path: Path) -> dict[str, str]:
    root = ET.parse(path).getroot()
    return {element.attrib["name"]: (element.text or "") for element in root}


def _run(*args: object) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "make_best_profile.py"), *map(str, args)],
        capture_output=True,
        text=True,
    )


EXPECTED_CHANGED: dict[str, str] = {
    "pref_qjpg_key": "95",
    "lib_lumanoise_key": "1",
    "pref_noise_model_key": "1",
    "lib_preservinghigh_key": "1",
}
for _suffix in ("", "_2", "_3", "_4", "_5", "_front"):
    EXPECTED_CHANGED["pref_frames_hdr_key" + _suffix] = "2"
for _base in ("lib_denoise_key", "lib_denoisesmoothing_key", "lib_lumadenoise_key"):
    for _suffix in ("", "_2", "_3", "_4", "_5", "_front"):
        EXPECTED_CHANGED[_base + _suffix] = "1"
for _base, _value in (
    ("lib_sharpgain_key", "1.0"),
    ("lib_sharpmini_key", "0.5"),
    ("lib_sharpnessb_key", "1.1"),
):
    for _suffix in ("_2", "_3", "_4", "_5", "_front"):
        EXPECTED_CHANGED[_base + _suffix] = _value
for _suffix in ("_2", "_3", "_4", "_5"):
    EXPECTED_CHANGED["cw_rg_key" + _suffix] = "0.4500"


class BestProfileTests(unittest.TestCase):
    def test_best_profile_is_reproducible(self) -> None:
        result = _run("--check")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_best_profile_exact_delta_set(self) -> None:
        tex = _load(XML_DIR / "LXX521_TEX.xml")
        best = _load(XML_DIR / "LXX521_BEST.xml")
        self.assertEqual(set(tex), set(best))
        self.assertEqual(len(EXPECTED_CHANGED), 47)

        actual_changed = {
            key: best[key] for key in tex if best[key] != tex[key]
        }
        self.assertEqual(actual_changed, EXPECTED_CHANGED)
        self.assertNotIn("pref_preservinghigh_key", best)

    def test_main_only_and_preserved_keys(self) -> None:
        tex = _load(XML_DIR / "LXX521_TEX.xml")
        best = _load(XML_DIR / "LXX521_BEST.xml")
        for key in (
            "lib_lumanoise_key",
            "pref_noise_model_key",
            "lib_preservinghigh_key",
        ):
            self.assertEqual(best[key], "1")
            for suffix in ("_2", "_3", "_4", "_5", "_front"):
                self.assertEqual(best[f"{key}{suffix}"], tex[f"{key}{suffix}"])
                self.assertEqual(best[f"{key}{suffix}"], "0")

        for key in (
            "lib_sharpgain_key",
            "lib_sharpmini_key",
            "lib_sharpnessb_key",
            "cw_rg_key",
        ):
            self.assertEqual(best[key], tex[key])
        self.assertEqual(best["cw_rg_key"], "0.4")
        self.assertEqual(best["cw_rg_key_front"], tex["cw_rg_key_front"])
        self.assertEqual(best["cw_rg_key_front"], "0.5925")

        self.assertEqual(best["pref_frames_hdr_key_front"], "2")
        self.assertEqual(best["lib_sharpgain_key_2"], "1.0")
        self.assertEqual(best["lib_sharpmini_key_2"], "0.5")
        self.assertEqual(best["lib_sharpnessb_key_2"], "1.1")
        self.assertEqual(best["cw_rg_key_2"], "0.4500")

    def test_best_profile_adds_no_new_schema_violations(self) -> None:
        tex_path = XML_DIR / "LXX521_TEX.xml"
        best_path = XML_DIR / "LXX521_BEST.xml"
        tex_text = tex_path.read_text(encoding="utf-8")
        best_text = best_path.read_text(encoding="utf-8")
        self.assertEqual(mbp.find_new_violations(tex_text, best_text), [])

        tex_errors = vp.validate_profile(str(tex_path))["errors"]
        best_errors = vp.validate_profile(str(best_path))["errors"]
        self.assertEqual(len(tex_errors), 108)
        self.assertEqual(len(best_errors), 106)

    def test_new_schema_violation_blocks_generation(self) -> None:
        fake = [
            {
                "key": "cw_rg_key_2",
                "kind": "out_of_range",
                "message": "out of range cw_rg_key_2: 0.45 < 0.5725",
            }
        ]
        with tempfile.TemporaryDirectory(prefix="lxc_best_gate_") as tmp:
            output = Path(tmp) / "OUT.xml"
            stderr = io.StringIO()
            with mock.patch.object(
                mbp, "find_new_violations", return_value=fake
            ), contextlib.redirect_stderr(stderr):
                rc = mbp.main(
                    [
                        "--source",
                        str(XML_DIR / "LXX521_TEX.xml"),
                        "--output",
                        str(output),
                    ]
                )
            self.assertEqual(rc, 1)
            self.assertIn("new schema violation", stderr.getvalue())
            self.assertIn(fake[0]["message"], stderr.getvalue())
            self.assertFalse(output.exists())
            self.assertFalse((Path(tmp) / "OUT.status.md").exists())

    def test_custom_paths_and_check_detects_status_drift(self) -> None:
        repo_xml_before = (XML_DIR / "LXX521_BEST.xml").read_bytes()
        repo_status_before = (XML_DIR / "LXX521_BEST.status.md").read_bytes()
        with tempfile.TemporaryDirectory(prefix="lxc_best_paths_") as tmp:
            tmp_path = Path(tmp)
            source = tmp_path / "CUSTOM_TEX.xml"
            shutil.copyfile(XML_DIR / "LXX521_TEX.xml", source)
            output = tmp_path / "CUSTOM_BEST.xml"
            status = tmp_path / "CUSTOM_BEST.status.md"

            generated = _run("--source", source, "--output", output)
            self.assertEqual(generated.returncode, 0, generated.stderr)
            self.assertTrue(output.is_file())
            self.assertTrue(status.is_file())
            status_text = status.read_text(encoding="utf-8")
            self.assertTrue(status_text.startswith("# CUSTOM_BEST.xml - status"))
            self.assertIn("Derived from `CUSTOM_TEX.xml`", status_text)

            checked = _run(
                "--source", source, "--output", output, "--check"
            )
            self.assertEqual(checked.returncode, 0, checked.stderr)

            status.write_text(status_text + "\ndrift\n", encoding="utf-8")
            drifted = _run(
                "--source", source, "--output", output, "--check"
            )
            self.assertNotEqual(drifted.returncode, 0)
            self.assertIn("out of date", drifted.stderr)
            self.assertIn("CUSTOM_BEST.status.md", drifted.stderr)

            status.unlink()
            missing = _run(
                "--source", source, "--output", output, "--check"
            )
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("missing", missing.stderr)
            self.assertIn("CUSTOM_BEST.status.md", missing.stderr)

        self.assertEqual((XML_DIR / "LXX521_BEST.xml").read_bytes(), repo_xml_before)
        self.assertEqual(
            (XML_DIR / "LXX521_BEST.status.md").read_bytes(), repo_status_before
        )

    def test_family_value_tie_break_is_deterministic(self) -> None:
        pairs = [("_2", "b"), ("_3", "a"), ("_4", "b"), ("_5", "a"), ("_front", "c")]
        text = "<map>" + "".join(
            f'<string name="x{suffix}">{value}</string>' for suffix, value in pairs
        ) + "</map>"
        self.assertEqual(mbp._family_value(text, "x"), "a")


if __name__ == "__main__":
    unittest.main()
