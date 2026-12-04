import tempfile, unittest
from pathlib import Path
from creator_studio.asset_sourcing import assess_candidate, build_asset_manifest, score_candidate

class AssetSourcingTests(unittest.TestCase):
 def candidate(self):
  return {"candidate_id":"c1","asset_id":"prop_phone","source_name":"Example","asset_page_url":"https://example.org/model",
   "download_url":"https://example.org/model.glb","license_id":"CC0","license_url":"https://creativecommons.org/publicdomain/zero/1.0/",
   "license_verified":True,"rights_decision":"approved","format":"glb","visual_match":.9,"shot_utility":.8,
   "technical_readiness":.7,"rights_confidence":1.0}
 def test_verified_cc0_passes(self): self.assertEqual(assess_candidate(self.candidate()), [])
 def test_github_code_license_not_enough(self):
  c=self.candidate(); c["license_verified"]=False
  self.assertIn("licence evidence is not verified", assess_candidate(c))
 def test_noncommercial_blocked(self):
  c=self.candidate(); c["license_id"]="CC-BY-NC-4.0"
  self.assertIn("licence is incompatible with monetized/commercial production", assess_candidate(c))
 def test_missing_download_blocked(self):
  c=self.candidate(); c["download_url"]=None
  self.assertIn("download URL is not verified", assess_candidate(c))
 def test_weighted_score(self): self.assertEqual(score_candidate(self.candidate()), .855)
 def test_manifest_hash_and_state(self):
  c=self.candidate()
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp)/"prop.glb"; p.write_bytes(b"test-model-bytes")
   m=build_asset_manifest(c,p,"2026-12-04")
   self.assertEqual(len(m["sha256"]),64)
   self.assertFalse(m["blender_import_tested"])
 def test_reject_unapproved_license(self):
  c=self.candidate(); c["rights_decision"]="needs_human_review"
  self.assertIn("rights decision is not approved", assess_candidate(c))
if __name__=="__main__": unittest.main()
