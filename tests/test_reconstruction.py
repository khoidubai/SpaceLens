"""CPU tests use synthetic geometry; a GPU run is recorded separately."""
import json
import importlib.util
from pathlib import Path
import tempfile
import unittest

HAS_RUNTIME = all(importlib.util.find_spec(name) is not None
                  for name in ("numpy", "PIL", "scipy", "trimesh", "fast_simplification"))
if HAS_RUNTIME:
    import numpy as np
    from PIL import Image
    import scipy
    import trimesh
    from ml.reconstruction.contracts import Prediction
    from ml.reconstruction.geometry import CV_TO_GLTF, GeometryConfig, clean_mask, export_geometry, mesh_from_grid
    from ml.reconstruction.moge2 import MoGe2Adapter, ReconstructionOOM, retry_on_oom
    from ml.reconstruction.pipeline import camera_record, load_rgb


@unittest.skipUnless(HAS_RUNTIME, "Run with .venv-moge2 (geometry dependencies required)")
class ReconstructionTests(unittest.TestCase):
    def prediction(self, height=12, width=18):
        yy, xx = np.mgrid[:height, :width]
        depth = np.ones((height, width), dtype=np.float32) * 2.0
        points = np.stack([(xx + .5) / width - .5,
                           (yy + .5) / height - .5, np.ones_like(xx)], -1) * depth[..., None]
        return Prediction(points.astype(np.float32), depth, np.ones_like(depth, dtype=bool),
                          np.array([[1., 0., .5], [0., 1., .5], [0., 0., 1.]]))

    def test_missing_corrupt_and_unsupported_input(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(FileNotFoundError):
                load_rgb(root / "missing.jpg")
            path = root / "broken.jpg"
            path.write_bytes(b"not an image")
            with self.assertRaises(ValueError):
                load_rgb(path)
            path = root / "not-supported.gif"
            Image.new("RGB", (32, 32)).save(path)
            with self.assertRaises(ValueError):
                load_rgb(path)
            path = root / "misleading.png"
            Image.new("RGB", (32, 32)).save(path, format="BMP")
            with self.assertRaises(ValueError):
                load_rgb(path)

    def test_resize_keeps_aspect_and_canonical_rgb(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.png"
            Image.new("RGB", (120, 80), (10, 20, 30)).save(path)
            rgb, size = load_rgb(path, 60)
            self.assertEqual(rgb.shape, (40, 60, 3))
            self.assertEqual(size["original_width"], 120)
            self.assertEqual(rgb[0, 0].tolist(), [10, 20, 30])

    def test_missing_weights_fails_before_framework_or_download(self):
        with self.assertRaises(FileNotFoundError):
            MoGe2Adapter("missing-checkpoint.pt", "missing-source")

    def test_invalid_depth_removed_and_empty_prediction_rejected(self):
        prediction = self.prediction()
        for index, value in enumerate([float("nan"), float("inf"), -1., 0.]):
            prediction.depth[0, index] = value
        valid = clean_mask(prediction, multiplier=0)
        self.assertFalse(valid[0, :4].any())
        prediction.mask[:] = False
        with self.assertRaises(ValueError):
            clean_mask(prediction)

    def test_coordinate_units_and_pixel_center_intrinsics(self):
        prediction = self.prediction()
        camera = camera_record(prediction, {"width": 18, "height": 12})
        matrix = np.array(camera["intrinsics_pixels"])
        np.testing.assert_allclose(matrix, [[18, 0, 8.5], [0, 12, 5.5], [0, 0, 1]])
        point = prediction.points[2, 3]
        projected = matrix @ point
        np.testing.assert_allclose(projected[:2] / projected[2], [3, 2], atol=1e-6)
        np.testing.assert_allclose((CV_TO_GLTF @ [1, 2, 3, 1])[:3], [1, -2, -3])
        self.assertEqual(np.linalg.det(CV_TO_GLTF), 1.)
        self.assertEqual(camera["units"], "meter")
        prediction.units = "unknown"
        with self.assertRaises(ValueError):
            prediction.validate()

    def test_isolated_spatial_outlier_removed(self):
        prediction = self.prediction()
        prediction.points[4, 4, 0] = 1000
        valid = clean_mask(prediction, multiplier=6)
        self.assertFalse(valid[4, 4])

    def test_inconsistent_z_depth_rejected(self):
        prediction = self.prediction()
        prediction.points[0, 0, 2] += 1
        with self.assertRaises(ValueError):
            prediction.validate()

    def test_depth_edge_is_not_bridged(self):
        prediction = self.prediction()
        prediction.depth[:, 9:] *= 5
        prediction.points[:, 9:] *= 5
        valid = prediction.validate()
        mesh = mesh_from_grid(prediction.points, prediction.depth, valid,
                              np.zeros((*valid.shape, 3), dtype=np.uint8), GeometryConfig(stride=1))
        triangle_z = mesh.vertices[mesh.faces, 2]
        self.assertTrue(np.all(np.ptp(triangle_z, axis=1) < 0.1))

    def test_stride_does_not_bridge_hidden_invalid_pixel(self):
        prediction = self.prediction(4, 4)
        valid = prediction.mask.copy()
        valid[1, 1] = False
        with self.assertRaisesRegex(ValueError, "No continuous"):
            mesh_from_grid(prediction.points, prediction.depth, valid,
                           np.zeros((4, 4, 3), dtype=np.uint8), GeometryConfig(stride=3))

    def test_export_roundtrip_preserves_scale_color_and_handedness(self):
        prediction = self.prediction()
        rgb = np.full((*prediction.mask.shape, 3), [20, 90, 170], dtype=np.uint8)
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp)
            metrics, valid = export_geometry(prediction, rgb, output, GeometryConfig(stride=1, outlier_mad_multiplier=0))
            cloud = trimesh.load(output / "pointcloud.ply")
            mesh = trimesh.load(output / "scene.glb", force="mesh")
            self.assertEqual(metrics["valid_points"], valid.size)
            np.testing.assert_allclose(cloud.bounds[:, 2], [2, 2])
            np.testing.assert_allclose(mesh.bounds[:, 2], [-2, -2])
            self.assertTrue(np.all(cloud.colors[:, :3] == [20, 90, 170]))
            self.assertGreater(metrics["glb_bytes"], 100)

    def test_quadric_simplification_and_reproducible_geometry(self):
        prediction = self.prediction(30, 40)
        rgb = np.full((30, 40, 3), 100, dtype=np.uint8)
        config = GeometryConfig(stride=1, target_faces=120)
        first = mesh_from_grid(prediction.points, prediction.depth, prediction.mask, rgb, config)
        second = mesh_from_grid(prediction.points, prediction.depth, prediction.mask, rgb, config)
        self.assertLessEqual(len(first.faces), 120)
        np.testing.assert_array_equal(first.faces, second.faces)
        np.testing.assert_allclose(first.vertices, second.vertices)

    def test_oom_retry_reduces_budget_and_never_catches_other_errors(self):
        class SimulatedOOM(RuntimeError):
            pass

        levels, cleaned = [], []

        def operation(level):
            levels.append(level)
            if level:
                raise SimulatedOOM()
            return "prediction"

        result, attempts = retry_on_oom(operation, [2, 0], SimulatedOOM, lambda: cleaned.append(True))
        self.assertEqual(result, "prediction")
        self.assertEqual(levels, [2, 0])
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(attempts[0]["status"], "out_of_memory")
        with self.assertRaises(ValueError):
            retry_on_oom(lambda _: (_ for _ in ()).throw(ValueError("not OOM")),
                         [2, 0], SimulatedOOM, lambda: None)
        with self.assertRaises(ReconstructionOOM):
            retry_on_oom(lambda _: (_ for _ in ()).throw(SimulatedOOM()),
                         [2, 0], SimulatedOOM, lambda: None)


if __name__ == "__main__":
    unittest.main()
