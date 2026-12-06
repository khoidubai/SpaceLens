"""Synthetic plane/calibration tests do not imply real-room dimensions are known."""
import importlib.util
import json
from pathlib import Path
import unittest

HAS_RUNTIME = all(importlib.util.find_spec(name) is not None for name in ("numpy", "scipy", "jsonschema"))
if HAS_RUNTIME:
    import numpy as np
    from jsonschema import Draft202012Validator
    from jsonschema.exceptions import ValidationError
    from ml.reconstruction.room import camera_height_scale, estimate_room, fit_planes, reference_scale


@unittest.skipUnless(HAS_RUNTIME, "Geometry environment required")
class RoomTests(unittest.TestCase):
    def points(self):
        x, z = np.meshgrid(np.linspace(-1, 1, 20), np.linspace(1, 3, 20))
        return np.column_stack([x.ravel(), np.ones(x.size), z.ravel()])

    def test_partial_room_never_fabricates_dimensions_or_semantics(self):
        result = estimate_room(self.points())
        self.assertEqual(result["estimated_room_dimensions_m"], {"width": None, "depth": None, "height": None})
        self.assertFalse(result["estimation"]["complete_room_valid"])
        self.assertEqual(len(result["surfaces"]["floor"]), 0)
        self.assertGreater(len(result["surfaces"]["unclassified"]), 0)
        schema = json.loads((Path(__file__).resolve().parents[1] / "packages/contracts/room.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(result)
        result["estimation"]["complete_room_valid"] = True
        with self.assertRaises(ValidationError):
            Draft202012Validator(schema).validate(result)

    def test_explicit_upright_assumption_can_classify_floor_candidate(self):
        result = estimate_room(self.points(), up=[0, -1, 0], up_source="test_assumption")
        self.assertEqual(len(result["surfaces"]["floor"]), 1)
        self.assertFalse(result["surfaces"]["floor"][0]["semantic_label_verified"])
        self.assertTrue(result["surfaces"]["floor"][0]["envelope_is_inferred"])

    def test_ransac_reproducibility_and_plane_fit(self):
        first, second = fit_planes(self.points(), seed=42), fit_planes(self.points(), seed=42)
        np.testing.assert_array_equal(first[0]["normal"], second[0]["normal"])
        np.testing.assert_allclose(first[0]["normal"], [0, 1, 0], atol=1e-8)
        self.assertAlmostEqual(first[0]["offset"], -1.)

    def test_measured_reference_and_camera_height_scale_diagnostics(self):
        self.assertEqual(reference_scale([0, 0, 1], [2, 0, 1], 4), 2.)
        self.assertEqual(camera_height_scale([0, 1, 0, -1], 1.6), 1.6)
        with self.assertRaises(ValueError):
            reference_scale([0, 0, 1], [0, 0, 1], 4)
        with self.assertRaises(ValueError):
            camera_height_scale([0, 0, 0, 0], 1.6)


if __name__ == "__main__":
    unittest.main()
