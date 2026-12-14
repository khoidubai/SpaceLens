"""Geometry/provenance and local API boundaries; never substitutes for GPU tests."""
import importlib.util
import unittest

HAS_GEOMETRY = all(importlib.util.find_spec(key) for key in ('numpy', 'cv2', 'trimesh'))
if HAS_GEOMETRY:
    import numpy as np
    from ml.defurnishing.geometry import complete_view, project, reconcile_masks, share_texture


@unittest.skipUnless(HAS_GEOMETRY, 'Geometry dependencies required')
class DefurnishingGeometryTests(unittest.TestCase):
    def view(self):
        h = w = 7
        yy, xx = np.mgrid[:h, :w]
        depth = np.ones((h, w), np.float32)
        points = np.stack([(xx - 3) / 10, (yy - 3) / 10, np.ones_like(xx)], axis=-1).astype(float)
        return {'points': points, 'depth': depth, 'pose': np.eye(4),
            'intrinsics': np.array([[10., 0, 3], [0, 10, 3], [0, 0, 1]]),
            'valid': np.ones((h, w), bool), 'mask': np.zeros((h, w), bool),
            'protected': np.zeros((h, w), bool)}

    def plane(self, z):
        return {'id': 1, 'center': [0, 0, z], 'normal': [0, 0, 1],
                'basis': [[1, 0, 0], [0, 1, 0]], 'bounds': [[-1, -1], [1, 1]]}

    def test_completion_is_behind_foreground_and_does_not_mutate_source(self):
        view = self.view()
        view['mask'][3, 3] = True
        original = view['points'].copy()
        support = complete_view(view, [self.plane(2)])
        self.assertEqual(support['inferred_pixels'], 1)
        self.assertEqual(view['clean_depth'][3, 3], 2)
        self.assertTrue(view['inferred'][3, 3])
        np.testing.assert_array_equal(view['points'], original)
        self.assertEqual(view['clean_depth'][0, 0], 1)

    def test_unsupported_or_front_planes_leave_holes_not_invented_geometry(self):
        for planes in [[], [self.plane(.5)]]:
            with self.subTest(planes=planes):
                view = self.view()
                view['mask'][3, 3] = True
                support = complete_view(view, planes)
                self.assertEqual(support['unresolved_removed_pixels'], 1)
                self.assertFalse(view['clean_valid'][3, 3])

    def test_cross_view_masks_require_depth_visibility_and_preserve_protection(self):
        first, other = self.view(), self.view()
        first['mask'][3, 3] = True
        other['depth'][:] = 4
        other['points'] *= 4
        reconcile_masks([first, other])
        self.assertFalse(other['mask'].any())
        other['depth'][:] = 1
        other['points'] /= 4
        other['protected'][3, 3] = True
        reconcile_masks([first, other])
        self.assertFalse(other['mask'].any())
        other['protected'][:] = False
        reconcile_masks([first, other])
        self.assertTrue(other['mask'][3, 3])

    def test_texture_reprojection_does_not_overwrite_observed_pixels(self):
        first, second = self.view(), self.view()
        for view in [first, second]:
            view['clean_points'] = view['points'].copy()
            view['clean_depth'] = view['depth'].copy()
            view['clean_valid'] = view['valid'].copy()
            view['inferred'] = view['mask'].copy()
        first['clean_rgb'] = np.zeros((7, 7, 3), np.uint8)
        second['clean_rgb'] = np.full((7, 7, 3), 255, np.uint8)
        second['inferred'][3, 3] = True
        share_texture([first, second])
        self.assertEqual(second['reprojected_texture_pixels'], 1)
        self.assertEqual(second['clean_rgb'][3, 3].sum(), 0)
        self.assertEqual(second['clean_rgb'][0, 0].sum(), 765)

    def test_camera_projection_respects_pose(self):
        view = self.view()
        view['pose'][0, 3] = 1
        x, y, depth, valid = project(np.array([[1., 0., 2.]]), view)
        self.assertEqual((x[0], y[0], depth[0], valid[0]), (3, 3, 2, True))
