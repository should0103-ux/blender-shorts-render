import tempfile, unittest
from pathlib import Path
from creator_studio.asset_sourcing import assess_candidate, build_asset_manifest, score_candidate, run_asset_sourcing_department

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
 def test_weighted_score(self): self.assertEqual(score_candidate(self.candidate()), .85)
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

 def test_department_merges_all_specialist_evidence(self):
  candidate=self.candidate()
  def agent_call(name, instruction, context):
   payload={
    "asset_scout":{"candidates":[]},
    "asset_license_reviewer":{"reviews":[{"candidate_id":"c1","rights_decision":"approved","license_verified":True,"rights_confidence":1.0}]},
    "model_technical_inspector":{"inspections":[{"candidate_id":"c1","technical_readiness":.9,"format":"glb"}]},
    "visual_asset_matcher":{"matches":[{"candidate_id":"c1","visual_match":.95,"shot_utility":.8}]},
    "asset_intake_curator":{"intake_plan":[{"candidate_id":"c1","intake_status":"candidate"}]}
   }
   return __import__("json").dumps(payload[name])
  result=run_asset_sourcing_department({"approval_status":"approved","asset_inventory":[{"name":"phone"}]},
      agent_call,candidate_provider=lambda _: [candidate])
  self.assertEqual(result.status,"ready_for_human_approval")
  self.assertEqual(result.selected[0]["technical_readiness"],.9)
  self.assertEqual(result.selected[0]["visual_match"],.95)
  self.assertEqual(result.selected[0]["intake_status"],"candidate")
  self.assertTrue(result.handoff["requires_human_selection_before_download"])

 def test_department_blocks_invalid_candidate_limit(self):
  def agent_call(name, instruction, context):
   payload={"asset_scout":{"candidates":[]},"asset_license_reviewer":{"reviews":[]},
    "model_technical_inspector":{"inspections":[]},"visual_asset_matcher":{"matches":[]},"asset_intake_curator":{"intake_plan":[]}}
   return __import__("json").dumps(payload[name])
  result=run_asset_sourcing_department({"approval_status":"approved","asset_inventory":["chair"],"asset_candidate_limit":0},
      agent_call,candidate_provider=lambda _: [])
  self.assertEqual(result.status,"blocked")


 def test_catalogue_provider_failure_returns_revision_state(self):
  def fail(_): raise RuntimeError("offline")
  def agent_call(*_): raise AssertionError("agents must not run when discovery fails")
  result=run_asset_sourcing_department({"approval_status":"approved","asset_inventory":["tree"]},
      agent_call,candidate_provider=fail)
  self.assertEqual(result.status,"needs_revision")
  self.assertIn("catalogue provider failed",result.errors[0])

 def test_no_derivatives_requires_human_review_for_adaptation(self):
  c=self.candidate(); c["license_id"]="CC-BY-ND-4.0"
  self.assertIn("NoDerivatives licence requires human review when model adaptation is planned", assess_candidate(c))

if __name__=="__main__": unittest.main()
