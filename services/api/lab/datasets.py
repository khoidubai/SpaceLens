"""Versioned local scene manifests: ordered immutable image identities, no image copies."""
from pathlib import Path
import uuid
from .common import ID, allowed_path, digest, now, read, write
from ..visual_demo.storage import Store


class Datasets:
    def __init__(self, root):
        self.root = Path(root)
        self.directory = self.root / 'data/lab/datasets'
        self.directory.mkdir(parents=True, exist_ok=True)
        self.store = Store(root)

    def image(self, path, name=None, input_id=None):
        from PIL import Image, ImageOps
        path = allowed_path(self.root, path, ['data', '.cache/vendor/MoGe/example_images'], True)
        if path.suffix.lower() not in {'.jpg', '.jpeg', '.png'}:
            raise ValueError('Dataset images must be JPEG/PNG')
        with Image.open(path) as image:
            if image.width * image.height > 50_000_000:
                raise ValueError('Image exceeds 50 MP')
            image = ImageOps.exif_transpose(image)
            width, height = image.size
        return {'id': input_id or uuid.uuid4().hex, 'name': name or path.name,
                'path': path.relative_to(self.root.resolve()).as_posix(), 'sha256': digest(path),
                'width': width, 'height': height, 'exif_orientation_applied_for_dimensions': True}

    def save(self, body, dataset_id=None):
        name = str(body.get('name', '')).strip()
        if not name or len(name) > 120:
            raise ValueError('Dataset name required, at most 120 characters')
        scenes = []
        for index, scene in enumerate(body.get('scenes', [])):
            images = []
            for item in scene.get('images', []):
                if isinstance(item, str):
                    source = self.store.input(item)
                    images.append(self.image(source['path'], source['name'], item))
                else:
                    # Recompute hashes/dimensions; client metadata is never trusted.
                    images.append(self.image(item['path'], item.get('name'), item.get('id')))
            if not 1 <= len(images) <= 256 or len({i['sha256'] for i in images}) != len(images):
                raise ValueError('Each scene needs 1–256 distinct image contents')
            references = scene.get('references', {})
            for key in ['geometry_path', 'depth_path']:
                if references.get(key):
                    references[key] = allowed_path(self.root, references[key], ['data'], True).relative_to(self.root.resolve()).as_posix()
            scenes.append({'id': scene.get('id') or 'scene-' + str(index + 1), 'name': scene.get('name', 'Scene ' + str(index + 1)),
                           'images': images, 'references': references, 'camera_information': scene.get('camera_information', {}),
                           'measurements': scene.get('measurements', []), 'same_scene_assertion': scene.get('same_scene_assertion', False)})
        if not scenes or len({s['id'] for s in scenes}) != len(scenes) or any(not ID.fullmatch(s['id']) for s in scenes):
            raise ValueError('Dataset requires unique valid scene IDs')
        key = dataset_id or uuid.uuid4().hex
        if not ID.fullmatch(key):
            raise ValueError('Invalid dataset ID')
        record = {'id': key, 'name': name, 'description': body.get('description', ''), 'updated_utc': now(), 'scenes': scenes}
        # Preserve revisions so an existing experiment snapshot never changes.
        path = self.directory / key / 'dataset.json'
        if path.exists():
            write(path.parent / ('revision-' + uuid.uuid4().hex + '.json'), read(path))
        write(path, record)
        return record

    def get(self, key):
        if not ID.fullmatch(key):
            raise ValueError('Invalid dataset ID')
        return read(self.directory / key / 'dataset.json')

    def list(self):
        return [read(path) for path in sorted(self.directory.glob('*/dataset.json'))]

    def bootstrap(self):
        if (self.directory / 'official-indoor/dataset.json').exists():
            return
        scenes = [{'id': case['id'], 'name': case['name'], 'images': case['input_ids'], 'same_scene_assertion': bool(case.get('same_scene'))}
                  for case in self.store.cases() if case['id'].startswith('official-')]
        if scenes:
            self.save({'name': 'Official indoor pilot', 'scenes': scenes}, 'official-indoor')

    def import_folder(self, name, path):
        directory = allowed_path(self.root, path, ['data'], True)
        paths = sorted(p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in {'.jpg', '.jpeg', '.png'})
        return self.save({'name': name, 'scenes': [{'name': directory.name, 'images': [{'path': p.as_posix()} for p in paths]}]})
