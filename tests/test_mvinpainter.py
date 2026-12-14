"""Image/camera correspondence checks; not mock model inference."""
import importlib.util
import unittest

HAS_RUNTIME = all(importlib.util.find_spec(name) for name in ['numpy', 'PIL', 'torch'])
if HAS_RUNTIME:
    import numpy as np
    from PIL import Image
    from ml.defurnishing.mvinpainter import letterbox, restore


@unittest.skipUnless(HAS_RUNTIME, 'Torch/Pillow/NumPy needed')
class MultiViewCoordinateTests(unittest.TestCase):
    def test_full_frame_is_retained_with_aspect_preserving_padding(self):
        image = Image.new('RGB', (518, 392), 'white')
        padded, transform = letterbox(image, 256)
        self.assertEqual(transform['content_box'], [0, 31, 256, 225])
        array = np.array(padded)
        self.assertTrue((array[31:225] == 255).all())
        self.assertTrue((array[:31] == 127).all())
        self.assertEqual(restore(padded, transform).size, image.size)

    def test_mask_padding_never_creates_removal_regions(self):
        image = Image.new('L', (400, 200), 255)
        mask, transform = letterbox(image, 256, True)
        data = np.array(mask)
        self.assertEqual(int((data > 0).sum()), 256 * 128)
        self.assertFalse(data[:64].any())
        self.assertEqual(transform['content_box'], [0, 64, 256, 192])

    def test_portrait_content_is_not_cropped(self):
        image = Image.new('RGB', (100, 400), (2, 4, 8))
        padded, transform = letterbox(image, 256)
        self.assertEqual(transform['content_box'], [96, 0, 160, 256])
        result = np.array(restore(padded, transform))
        self.assertTrue((result == [2, 4, 8]).all())
