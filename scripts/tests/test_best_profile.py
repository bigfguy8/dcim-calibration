#!/usr/bin/env python3
"""Reproducibility and structural checks for the BEST profile."""

from __future__ import annotations

import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
REPO = SCRIPTS.parent
XML_DIR = REPO / "configs" / "xml"


def _load(path: Path) -> dict[str, str]:
    root = ET.parse(path).getroot()
    return {element.attrib["name"]: (element.text or "") for element in root}


class BestProfileTests(unittest.TestCase):
    def test_best_profile_is_reproducible(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "make_best_profile.py"), "--check"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_best_profile_deltas_and_preserved_main_keys(self) -> None:
        tex = _load(XML_DIR / "LXX521_TEX.xml")
        best = _load(XML_DIR / "LXX521_BEST.xml")
        self.assertEqual(set(tex), set(best))

        self.assertEqual(best["pref_frames_hdr_key"], "2")
        self.assertEqual(best["pref_frames_hdr_key_front"], "2")
        self.assertEqual(best["pref_qjpg_key"], "95")
        for key in (
            "lib_denoise_key",
            "lib_denoisesmoothing_key",
            "lib_lumadenoise_key",
            "lib_lumanoise_key",
            "pref_noise_model_key",
            "lib_preservinghigh_key",
        ):
            self.assertEqual(best[key], "1")
            self.assertEqual(best[f"{key}_2"], "1")

        for key in (
            "lib_sharpgain_key",
            "lib_sharpmini_key",
            "lib_sharpnessb_key",
            "cw_rg_key",
        ):
            self.assertEqual(best[key], tex[key])
        self.assertEqual(best["lib_sharpgain_key_2"], "1.0")
        self.assertEqual(best["lib_sharpmini_key_2"], "0.5")
        self.assertEqual(best["lib_sharpnessb_key_2"], "1.1")
        self.assertEqual(best["cw_rg_key_2"], "0.4500")
        self.assertEqual(best["cw_rg_key_front"], "0.4500")
        self.assertNotIn("pref_preservinghigh_key", best)


if __name__ == "__main__":
    unittest.main()
