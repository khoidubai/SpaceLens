"""Boundary/protocol tests use explicit fixtures; model E2E uses real checkpoints."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from xml.etree import ElementTree

from services.api.lab.common import allowed_path, read, write
from services.api.lab.reports import aggregate, excel
from services.api.lab.registry import validate_config

HAS_GEOMETRY = all(importlib.util.find_spec(key) for key in ['numpy', 'scipy', 'PIL', 'trimesh'])


class LaboratoryBoundaryTests(unittest.TestCase):
    def test_output_traversal_and_absolute_escape_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(ValueError): allowed_path(root, 'artifacts/benchmarks/../../credentials', ['artifacts/benchmarks'])
            with self.assertRaises(ValueError): allowed_path(root, root.parent / 'other', ['artifacts/benchmarks'])
            self.assertEqual(allowed_path(root, 'artifacts/benchmarks/study', ['artifacts/benchmarks']), root / 'artifacts/benchmarks/study')

    def test_statistics_exclude_warmups_failures_and_separate_cold(self):
        fixture = [{'model_id': 'fixture', 'configuration_id': 'same', 'scene_id': 'room', 'views': 2, 'start_type': 'warm', 'status': 'completed', 'inference_seconds': value} for value in [2., 4.]]
        fixture += [{**fixture[0], 'status': 'failed', 'inference_seconds': 999}, {**fixture[0], 'warmup': True, 'inference_seconds': 1000}, {**fixture[0], 'start_type': 'cold', 'inference_seconds': 10}]
        rows = aggregate(fixture); warm = next(row for row in rows if row['start_type'] == 'warm')
        self.assertEqual(warm['metrics']['inference_seconds']['mean'], 3)
        self.assertEqual(warm['completed'], 2); self.assertEqual(warm['failed'], 1)
        self.assertEqual(len(rows), 2)

    def test_excel_is_real_ooxml_and_text_is_not_a_formula(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'actual.xlsx'
            excel(path, [{'id': '=HYPERLINK("bad")', 'model_id': 'fixture', 'inference_seconds': 1.25}])
            with zipfile.ZipFile(path) as archive:
                self.assertIsNone(archive.testzip())
                root = ElementTree.fromstring(archive.read('xl/worksheets/sheet1.xml'))
                self.assertFalse(root.findall('.//{*}f'))
                self.assertIn('1.25', archive.read('xl/worksheets/sheet1.xml').decode())

    def test_statistics_never_pool_different_input_identities(self):
        fixture = {'model_id': 'fixture', 'configuration_id': 'same', 'scene_id': 'room', 'views': 1, 'start_type': 'warm', 'status': 'completed'}
        groups = aggregate([{**fixture, 'comparison_group': 'photo-a', 'inference_seconds': 2.},
                            {**fixture, 'comparison_group': 'photo-b', 'inference_seconds': 10.}])
        self.assertEqual(len(groups), 2)
        self.assertEqual(sorted(g['metrics']['inference_seconds']['mean'] for g in groups), [2., 10.])

    def test_unsupported_settings_do_not_silently_fallback(self):
        model = {'adapter': 'implemented', 'min_views': 1, 'max_views': 2, 'resolutions': [280], 'precisions': ['fp16'], 'outputs': ['depth'], 'id': 'fixture'}
        with self.assertRaises(ValueError): validate_config(model, {'resolution': 518, 'precision': 'fp16'}, 1)
        with self.assertRaises(ValueError): validate_config(model, {'resolution': 280, 'precision': 'fp16', 'confidence': .5}, 1)
        with self.assertRaises(ValueError): validate_config(model, {'resolution': 280, 'precision': 'fp16'}, 4)

    @unittest.skipUnless(HAS_GEOMETRY, 'Geometry environment required')
    def test_dataset_order_hashes_and_revisions_are_preserved(self):
        from PIL import Image
        from services.api.lab.datasets import Datasets
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); (root / 'data').mkdir()
            Image.new('RGB', (40, 32), 'red').save(root / 'data/a.png')
            Image.new('RGB', (40, 32), 'blue').save(root / 'data/b.png')
            ds = Datasets(root)
            a = ds.save({'name': 'Fixture', 'scenes': [{'images': [{'path': 'data/a.png'}, {'path': 'data/b.png'}]}]})
            before = [i['sha256'] for i in a['scenes'][0]['images']]
            a['scenes'][0]['images'].reverse(); b = ds.save(a, a['id'])
            self.assertEqual([i['sha256'] for i in b['scenes'][0]['images']], before[::-1])
            self.assertEqual(len(list((ds.directory / a['id']).glob('revision-*.json'))), 1)
            with self.assertRaises(ValueError): ds.import_folder('Bad', root.parent)
            with self.assertRaises(ValueError): ds.save({'name': 'Duplicate', 'scenes': [{'images': [{'path': 'data/a.png'}, {'path': 'data/a.png'}]}]})

    @unittest.skipUnless(HAS_GEOMETRY, 'Geometry environment required')
    def test_unknown_accuracy_stays_unavailable(self):
        import numpy as np
        from ml.reconstruction.lab_accuracy import evaluate
        result = evaluate(np.ones((3, 3)), [], {}, Path('.'))
        self.assertFalse(result['evaluated']); self.assertIsNone(result['depth_rmse_m']); self.assertIsNone(result['f_score'])

    @unittest.skipUnless(HAS_GEOMETRY, 'Geometry environment required')
    def test_verified_matched_pixel_depth_protocol(self):
        import numpy as np
        from ml.reconstruction.lab_accuracy import evaluate
        with tempfile.TemporaryDirectory() as directory:
            np.save(Path(directory) / 'depth.npy', np.ones((3, 4)))
            result = evaluate(np.ones((3, 3)), [{'depth': np.ones((3, 4)) * 2}], {'depth_path': 'depth.npy', 'depth_alignment_verified': True, 'depth_scale_to_m': .5}, directory)
            self.assertTrue(result['evaluated']); self.assertEqual(result['depth_rmse_m'], 0)
            with self.assertRaises(ValueError): evaluate(np.ones((3, 3)), [{'depth': np.ones((3, 4))}], {'depth_path': 'depth.npy', 'depth_alignment_verified': True, 'depth_scale_to_m': -1}, directory)
            with self.assertRaises(ValueError): evaluate(np.ones((3, 3)), [{'depth': np.ones((2, 4))}], {'depth_path': 'depth.npy', 'depth_alignment_verified': True}, directory)


if __name__ == '__main__': unittest.main()
