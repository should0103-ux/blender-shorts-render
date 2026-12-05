import unittest
from creator_studio.catalog_adapters import (
    search_polyhaven_models, search_github_model_repositories,
    search_sketchfab_models, search_gobkit_models, normalize_meshy_tasks, normalize_meshy_community_results
)

class CatalogAdapterTests(unittest.TestCase):
    def test_polyhaven_filters_models_and_keeps_download_manual(self):
        def fake(url, headers):
            self.assertIn("type=models", url)
            return {
                "chair_01":{"name":"Wooden Chair","description":"Low-poly chair","tags":["furniture"],"authors":{"A":"All"},"polycount":1200},
                "tree_01":{"name":"Oak Tree","description":"Tree model","tags":["nature"]}
            }
        rows=search_polyhaven_models("chair",fake)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["license_id"],"CC0-1.0")
        self.assertIsNone(rows[0]["download_url"])
        self.assertEqual(rows[0]["rights_decision"],"needs_human_review")

    def test_github_repo_is_never_auto_approved(self):
        def fake(url, headers):
            return {"items":[{"full_name":"artist/models","html_url":"https://github.com/artist/models","license":{"spdx_id":"MIT"},"owner":{"login":"artist"}}]}
        row=search_github_model_repositories("blender props",fake)[0]
        self.assertFalse(row["license_verified"])
        self.assertIsNone(row["download_url"])
        self.assertEqual(row["rights_decision"],"needs_human_review")

    def test_sketchfab_requires_auth_for_download(self):
        def fake(url, headers):
            return {"results":[{"uid":"abc","viewerUrl":"https://sketchfab.com/3d-models/abc","license":{"label":"CC BY","url":"https://creativecommons.org/licenses/by/4.0/"},"isDownloadable":True,"user":{"displayName":"Artist"}}]}
        row=search_sketchfab_models("chair",fake)[0]
        self.assertIsNone(row["download_url"])
        self.assertFalse(row["license_verified"])

    def test_meshy_existing_tasks_are_candidates_not_approved(self):
        rows=normalize_meshy_tasks([
            {"status":"SUCCEEDED","task_type":"model","task_id":"task-1","prompt":"Oak tree","formats":["glb"],"textured":True},
            {"status":"IN_PROGRESS","task_type":"model","task_id":"task-2"}
        ])
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["source_type"],"Meshy")
        self.assertIsNone(rows[0]["download_url"])
        self.assertFalse(rows[0]["license_verified"])
        self.assertEqual(rows[0]["rights_decision"],"needs_human_review")

    def test_meshy_community_library_results_are_candidates_not_downloads(self):
        rows=normalize_meshy_community_results([
            {"title":"Oak Tree","id":"oak-1","url":"https://www.meshy.ai/3d-models/oak-1","author":"creator","format":"glb"},
            {"title":"Bad host","id":"bad","url":"https://example.com/3d-models/bad"}
        ])
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["source_type"],"Meshy Community Library")
        self.assertEqual(rows[0]["license_id"],"CC0")
        self.assertFalse(rows[0]["license_verified"])
        self.assertIsNone(rows[0]["download_url"])
        self.assertEqual(rows[0]["rights_decision"],"needs_human_review")

    def test_gobkit_public_manifest_returns_only_cc0_glb_candidates(self):
        def fake(url, headers):
            self.assertEqual(url, "https://gobkit.com/api/free")
            return {"packs":[
                {"id":"nature","name":"Nature Kit","kind":"environment","license":"CC0 1.0","models":[
                    {"id":"tree","name":"Oak Tree","format":"glb","url":"https://gobkit.com/freebies/environment/OakTree.glb","license":"CC0 1.0","rigged":False}
                ]},
                {"id":"unknown","name":"Unknown","kind":"other","license":"CC0 1.0","models":[
                    {"id":"x","name":"Unknown Prop","format":"glb","url":"https://gobkit.com/freebies/x.glb"}
                ]}
            ]}
        rows=search_gobkit_models("tree",fake)
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["source_type"],"Gobkit CC0 Library")
        self.assertEqual(rows[0]["license_id"],"CC0-1.0")
        self.assertTrue(rows[0]["license_verified"])
        self.assertEqual(rows[0]["format"],"glb")
        self.assertEqual(rows[0]["rights_decision"],"needs_human_review")

    def test_gobkit_rejects_non_gobkit_urls(self):
        def fake(url, headers):
            return {"packs":[{"id":"nature","kind":"environment","license":"CC0","models":[
                {"id":"bad","name":"Tree","format":"glb","url":"https://example.com/tree.glb","license":"CC0"}
            ]}]}
        self.assertEqual(search_gobkit_models("tree",fake), [])

    def test_empty_queries_rejected(self):
        with self.assertRaises(ValueError): search_github_model_repositories("",lambda *_:{})
        with self.assertRaises(ValueError): search_sketchfab_models(" ",lambda *_:{})

if __name__=="__main__":
    unittest.main()
