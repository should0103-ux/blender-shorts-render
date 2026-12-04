import json
import unittest
from creator_studio.preproduction import PreproductionOutputError, preproduction_output, run_preproduction_department

def outputs():
    return {
      "script_breakdown":{"agent":"script_breakdown","scenes":[{"scene_id":"SC01","beat_id":"B01","duration_seconds":10},{"scene_id":"SC02","beat_id":"B02","duration_seconds":20}],"total_seconds":30,"unresolved_questions":[]},
      "visual_direction":{"agent":"visual_direction","style_summary":"Documentary realism","palette":[{"hex":"#101820"}],"continuity_invariants":["same telescope"],"avoid":[]},
      "asset_breakdown":{"agent":"asset_breakdown","assets":[{"asset_id":"A001","name":"Telescope","category":"prop","scene_ids":["SC01","SC02"]}],"missing_requirements":[],"reuse_plan":[]},
      "shot_planning":{"agent":"shot_planning","shots":[{"shot_id":"SH01","scene_id":"SC01","duration_seconds":10,"asset_ids":["A001"]},{"shot_id":"SH02","scene_id":"SC02","duration_seconds":20,"asset_ids":["A001"]}],"total_seconds":30,"coverage_notes":[]},
      "continuity_review":{"agent":"continuity_review","readiness":"ready_for_human_approval","continuity_issues":[],"coverage":{"all_beats_covered":True,"all_scenes_shot":True,"all_assets_resolved":True,"timing_exact":True},"production_order":[{"step":1,"task":"Build telescope"}],"human_approval_required":True}
    }

class FakeModel:
    def __init__(self, values): self.values, self.calls, self.payloads = values, [], []
    def __call__(self, name, instructions, payload):
        self.calls.append(name)
        self.payloads.append(payload)
        return json.dumps(self.values[name])

class Tests(unittest.TestCase):
    def setUp(self):
        self.brief={"approval_status":"approved","target_duration_seconds":30,"narration":"Approved narration.","beat_map":[{"beat_id":"B01"},{"beat_id":"B02"}]}
    def test_order_and_ready_handoff(self):
        model=FakeModel(outputs()); result=run_preproduction_department(self.brief,model)
        self.assertEqual(model.calls,["script_breakdown","visual_direction","asset_breakdown","shot_planning","continuity_review"])
        self.assertEqual(result.status,"ready_for_human_approval")
        self.assertTrue(preproduction_output(result)["human_approval_required"])
    def test_unapproved_script_rejected_before_calls(self):
        model=FakeModel(outputs()); brief=dict(self.brief,approval_status="draft")
        with self.assertRaises(ValueError): run_preproduction_department(brief,model)
        self.assertEqual(model.calls,[])
    def test_selected_reference_audit_is_injected(self):
        model=FakeModel(outputs())
        run_preproduction_department(self.brief,model,reference_video_ids=["supermarket_reference_01"])
        self.assertIn("reference_video_knowledge", model.payloads[0])
        self.assertIn("supermarket_reference_01", model.payloads[0]["reference_video_knowledge"]["selected_audits"])
        selected=model.payloads[0]["reference_video_knowledge"]["selected_audits"]["supermarket_reference_01"]
        self.assertIn("frame_audit", selected)
        self.assertIn("motion_measurements", selected)
        self.assertEqual(selected["motion_measurements"]["source"]["frame_count"], 968)

    def test_multi_video_reference_evidence_is_injected(self):
        model=FakeModel(outputs())
        run_preproduction_department(self.brief,model,reference_video_ids=["ref_dog_upright","ref_morgue_light"])
        knowledge=model.payloads[0]["reference_video_knowledge"]
        self.assertIn("multi_video_production_guide",knowledge)
        self.assertIn("Department 2",knowledge["multi_video_production_guide"])
        selected=knowledge["selected_audits"]
        self.assertEqual(selected["ref_dog_upright"]["video_analysis"]["duration_s"],32.098733)
        self.assertEqual(selected["ref_morgue_light"]["video_analysis"]["audio"]["sample_rate_hz"],44100)
        self.assertEqual(selected["ref_dog_upright"]["analysis_method"]["motion_sampling_hz"],10)

    def test_unknown_multi_video_reference_is_reported(self):
        model=FakeModel(outputs())
        run_preproduction_department(self.brief,model,reference_video_ids=["ref_not_present"])
        knowledge=model.payloads[0]["reference_video_knowledge"]
        self.assertIn("ref_not_present",knowledge["unavailable_reference_video_ids"])

    def test_per_frame_pose_analysis_is_injected(self):
        model=FakeModel(outputs())
        pose={"source":{"frame_count":968},"frames":[{"frame":0,"people":[{"track_id":1,"joints":[{"name":"left_wrist","x_px":100,"y_px":120,"visibility":0.95}]}]}]}
        run_preproduction_department(self.brief,model,reference_video_ids=["supermarket_reference_01"],reference_pose_analyses={"supermarket_reference_01":pose})
        selected=model.payloads[0]["reference_video_knowledge"]["selected_audits"]["supermarket_reference_01"]
        self.assertEqual(selected["per_frame_pose_analysis"]["source"]["frame_count"],968)
        self.assertEqual(selected["per_frame_pose_analysis"]["frames"][0]["people"][0]["track_id"],1)

    def test_scene_timing_mismatch(self):
        data=outputs(); data["script_breakdown"]["scenes"][0]["duration_seconds"]=9
        with self.assertRaises(PreproductionOutputError): run_preproduction_department(self.brief,FakeModel(data))
    def test_missing_beat(self):
        data=outputs(); data["script_breakdown"]["scenes"][1]["beat_id"]="B99"
        with self.assertRaises(PreproductionOutputError): run_preproduction_department(self.brief,FakeModel(data))
    def test_unknown_asset_reference(self):
        data=outputs(); data["shot_planning"]["shots"][0]["asset_ids"]=["A999"]
        with self.assertRaises(PreproductionOutputError): run_preproduction_department(self.brief,FakeModel(data))
    def test_shot_timing_mismatch(self):
        data=outputs(); data["shot_planning"]["shots"][1]["duration_seconds"]=19
        with self.assertRaises(PreproductionOutputError): run_preproduction_department(self.brief,FakeModel(data))
    def test_blocker_blocks(self):
        data=outputs(); data["continuity_review"]["continuity_issues"]=[{"severity":"blocker","issue":"Missing set"}]
        self.assertEqual(run_preproduction_department(self.brief,FakeModel(data)).status,"blocked")
    def test_failed_coverage_needs_revision(self):
        data=outputs(); data["continuity_review"]["coverage"]["timing_exact"]=False
        self.assertEqual(run_preproduction_department(self.brief,FakeModel(data)).status,"needs_revision")

if __name__ == "__main__": unittest.main()
