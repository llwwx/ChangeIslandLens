"""Regressions for open boundary."""

import json
import unittest
from pathlib import Path

from changeislandlens import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="open_boundary"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class OpenBoundaryTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("open_boundary.report"))
        self.assertEqual(data, example())

    def test_distinguish_raster_border_from_masked_neighbor(self):
        result = analyze(example(), ROOT)
        self.assertEqual(result["summary"]["uncertain_components"], 1)
        part = result["details"]["components"][1]
        self.assertEqual(part["edges"], {"background": 1, "nodata": 1, "outside": 2})
        self.assertEqual(part["uncertain_edge_fraction"], 0.75)
        self.assertTrue(analyze(dict(example(), max_uncertain_edge_fraction=0.75), ROOT)["ok"])

    def test_eight_connected_corner_has_no_shared_edge(self):
        data = dict(example(), mask=[[1, 0], [0, 1]], connectivity=8)
        part = analyze(data, ROOT)["details"]["components"][0]
        self.assertEqual(sum(part["edges"].values()), 8)
        self.assertEqual(part["uncertain_edge_fraction"], 0.5)

    def test_enclosed_hole_counts_nodata_once_per_side(self):
        data = dict(example(), mask=[[1, 1, 1], [1, None, 1], [1, 1, 1]])
        part = analyze(data, ROOT)["details"]["components"][0]
        self.assertEqual(part["edges"], {"background": 0, "nodata": 4, "outside": 12})

    def test_empty_mask_and_invalid_cap(self):
        data = dict(example(), mask=[[None, 0]])
        self.assertEqual(analyze(data, ROOT)["summary"]["uncertain_components"], 0)
        for limit in (-0.1, 1.1, None, True):
            with self.assertRaises(ValueError):
                analyze(dict(data, max_uncertain_edge_fraction=limit), ROOT)
