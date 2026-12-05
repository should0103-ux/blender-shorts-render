import tempfile
import unittest
from pathlib import Path

from creator_studio.production_manifest import (
    create_production_manifest, reusable_shot_ids, shots_requiring_render,
    write_manifest,
)


class ProductionManifestTests(unittest.TestCase):
    def test_unchanged_shots_are_reused_and_only_changed_shot_renders(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            asset = root / "hero.blend"
            asset.write_bytes(b"hero-v1")
            out_a, out_b = root / "shot-a.mp4", root / "shot-b.mp4"
            out_a.write_bytes(b"render-a")
            out_b.write_bytes(b"render-b")
            inputs = [asset]
            first = create_production_manifest("episode-001", {"fps": 30}, inputs, [
                {"shot_id": "A", "config": {"frames": [1, 24]}, "dependencies": [str(asset)], "output_path": str(out_a), "output_sha256": __import__("hashlib").sha256(b"render-a").hexdigest()},
                {"shot_id": "B", "config": {"frames": [25, 48]}, "dependencies": [str(asset)], "output_path": str(out_b), "output_sha256": __import__("hashlib").sha256(b"render-b").hexdigest()},
            ])
            self.assertEqual(set(reusable_shot_ids(first)), {"A", "B"})
            second = create_production_manifest("episode-001", {"fps": 30}, inputs, [
                {"shot_id": "A", "config": {"frames": [1, 24]}, "dependencies": [str(asset)]},
                {"shot_id": "B", "config": {"frames": [25, 48], "camera": "closeup"}, "dependencies": [str(asset)]},
            ])
            self.assertEqual(shots_requiring_render(first, second), ["B"])

    def test_corrupt_output_is_not_reused(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            asset, output = root / "asset.blend", root / "shot.mp4"
            asset.write_bytes(b"asset")
            output.write_bytes(b"corrupt")
            manifest = create_production_manifest("episode-002", {}, [asset], [
                {"shot_id": "A", "dependencies": [str(asset)], "output_path": str(output), "output_sha256": "wrong"}
            ])
            self.assertEqual(shots_requiring_render(manifest, manifest), ["A"])

    def test_duplicate_shot_ids_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            asset = Path(folder) / "asset.blend"
            asset.write_bytes(b"asset")
            with self.assertRaises(ValueError):
                create_production_manifest("episode-003", {}, [asset], [
                    {"shot_id": "A", "dependencies": []}, {"shot_id": "A", "dependencies": []}
                ])

    def test_manifest_is_persisted(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            asset = root / "asset.blend"
            asset.write_bytes(b"asset")
            manifest = create_production_manifest("episode-004", {}, [asset], [{"shot_id": "A"}])
            target = root / "state" / "production-manifest.json"
            write_manifest(manifest, target)
            self.assertTrue(target.is_file())
            self.assertIn("manifest_hash", target.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
