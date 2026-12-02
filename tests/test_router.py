import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('room_router', ROOT / 'skills/room-3d-router/scripts/room_router.py')
router = importlib.util.module_from_spec(spec)
spec.loader.exec_module(router)


class RouterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.photo = cls.root / 'room.jpg'
        Image.new('RGB', (120, 80), '#aa6633').save(cls.photo)
        cls.other = cls.root / 'side.jpg'
        Image.new('RGB', (120, 80), '#996633').save(cls.other)
        cls.video = cls.root / 'room.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=blue:s=160x120:r=10:d=2',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-threads', '1', str(cls.video)], check=True)
        cls.caps = {'photo_ready': True, 'light_ready': True, 'aha_ready': True}

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def route(self, paths, caps=None):
        return router.choose([router.classify(p) for p in paths], caps or self.caps)

    def test_01_single_jpg_photo(self):
        self.assertEqual(self.route([self.photo])['workflow'], 'img2-interior')

    def test_02_multiple_photos_preserved(self):
        data = router.prepare([str(self.photo), str(self.other)], self.root / 'projects', self.root / 'cache', self.caps)
        self.assertEqual(data['route']['workflow'], 'img2-interior')
        self.assertEqual(len(data['inputs']), 2)
        self.assertTrue(all(Path(i['project_input']).read_bytes() == Path(i['path']).read_bytes() for i in data['inputs']))

    def test_03_video_with_simulated_ready_dependencies(self):
        self.assertEqual(self.route([self.video])['workflow'], 'aha-3d-static')

    def test_04_mixed_with_simulated_ready_dependencies(self):
        self.assertEqual(self.route([self.photo, self.video])['workflow'], 'aha-3d-static')

    def test_05_video_hardware_fallback(self):
        route = self.route([self.video], {**self.caps, 'aha_ready': False})
        self.assertEqual(route['workflow'], 'video-light')
        self.assertIn('Approximation', route['limitation'])

    def test_06_unsupported_and_forged_extension(self):
        invalid = self.root / 'fake.jpg'
        invalid.write_text('not an image')
        self.assertEqual(self.route([invalid])['status'], 'blocked')
        self.assertIn('Convert', router.classify(invalid)['suggestion'])

    def test_07_missing_dependencies_no_false_success(self):
        caps = {'photo_ready': False, 'light_ready': False, 'aha_ready': False}
        self.assertEqual(self.route([self.photo], caps)['status'], 'blocked-dependencies')
        self.assertEqual(self.route([self.video], caps)['status'], 'blocked-dependencies')

    def test_content_wins_over_extension(self):
        disguised = self.root / 'photo.dat'
        shutil.copyfile(self.photo, disguised)
        self.assertEqual(router.classify(disguised)['kind'], 'image')
        misleading = self.root / 'photo.mp4'
        shutil.copyfile(self.photo, misleading)
        self.assertEqual(router.classify(misleading)['kind'], 'image')

    def test_supported_image_formats(self):
        for ext, fmt in [('png', 'PNG'), ('webp', 'WEBP'), ('tiff', 'TIFF'), ('jpeg', 'JPEG')]:
            with self.subTest(fmt=fmt):
                p = self.root / f'format.{ext}'
                Image.new('RGB', (32, 32), 'red').save(p, format=fmt)
                self.assertEqual(router.classify(p)['kind'], 'image')

    def test_frames_bounded_deduplicated_cached_and_corruption_detected(self):
        item = router.classify(self.video)
        cache = self.root / 'video-cache'
        src = router.cache_source(item, cache)
        first = router.extract(item, src, cache)
        self.assertEqual(len(first['frames']), 2)  # stable frame + preserved endpoint
        self.assertGreater(len(first['discarded']), 0)
        before = [Path(f['path']).stat().st_mtime_ns for f in first['frames']]
        second = router.extract(item, src, cache)
        self.assertTrue(second['cache_hit'])
        self.assertEqual(before, [Path(f['path']).stat().st_mtime_ns for f in second['frames']])
        Path(second['frames'][0]['path']).write_bytes(b'corrupted')
        with self.assertRaisesRegex(RuntimeError, 'cache damaged'):
            router.extract(item, src, cache)

    def test_project_allocation_and_original_deduplication(self):
        base, cache = self.root / 'allocation', self.root / 'allocation-cache'
        a = router.prepare([str(self.photo)], base, cache, self.caps)
        b = router.prepare([str(self.photo)], base, cache, self.caps)
        self.assertNotEqual(a['project'], b['project'])
        self.assertEqual(Path(a['inputs'][0]['project_input']).resolve(), Path(b['inputs'][0]['project_input']).resolve())
        self.assertEqual(len(list((cache / 'sources').glob('*/original'))), 1)
        self.assertIn('intake-only', a['state'])

    def test_artifact_cache_invalidates_changed_dependencies(self):
        cache = self.root / 'artifacts'
        a = router.cache_artifacts([str(self.photo)], cache, 'assets', {'license': 'test', 'version': 1})
        b = router.cache_artifacts([str(self.photo)], cache, 'assets', {'license': 'test', 'version': 1})
        c = router.cache_artifacts([str(self.photo)], cache, 'assets', {'license': 'test', 'version': 2})
        self.assertEqual(a['cache_key'], b['cache_key'])
        self.assertNotEqual(a['cache_key'], c['cache_key'])
        self.assertEqual(a['files'][0]['stored'], c['files'][0]['stored'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
