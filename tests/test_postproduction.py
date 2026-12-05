import json
import unittest
from creator_studio.postproduction import PostproductionOutputError, run_non_blender_departments

def payloads(qa_status="pass"):
    return {
        "audio_sound_design": {"cue_sheet": [], "mix_plan": {}, "unknowns": [], "rights_blockers": [], "human_review_required": True},
        "editorial_assembly": {"timeline": [], "total_duration_seconds": 30, "caption_plan": [], "human_review_required": True},
        "postproduction_qa": {"status": qa_status, "checks": [], "blockers": [], "human_review_required": True},
        "publishing_distribution": {"package_status": "ready_for_human_review", "platform_variants": [], "publish_authorized": False, "human_approval_required": True},
        "performance_analytics": {"status": "analyzed", "metrics_summary": {}, "retention_diagnosis": [], "hypotheses": [], "next_tests": [], "human_review_required": True},
    }

class FakeAgent:
    def __init__(self, responses):
        self.responses, self.calls, self.instructions = responses, [], {}
    def __call__(self, name, instructions, payload):
        self.calls.append(name)
        self.instructions[name] = instructions
        return json.dumps({"agent": name, **self.responses[name]})

class PostproductionTests(unittest.TestCase):
    def setUp(self):
        self.brief = {"approval_status": "approved", "rendered_master": None}
    def test_training_is_injected(self):
        model = FakeAgent(payloads())
        result = run_non_blender_departments(self.brief, model)
        self.assertIn("Department 8", model.instructions["audio_sound_design"])
        self.assertIn("Department 10", model.instructions["editorial_assembly"])
        self.assertEqual(result.status, "ready_for_human_review")
        self.assertNotIn("performance_analytics", model.calls)
    def test_qa_failure_blocks_publishing(self):
        model = FakeAgent(payloads("needs_revision"))
        result = run_non_blender_departments(self.brief, model)
        self.assertIsNone(result.publishing)
        self.assertEqual(result.status, "needs_revision")
        self.assertNotIn("publishing_distribution", model.calls)
    def test_publish_flag_cannot_be_enabled(self):
        responses = payloads()
        responses["publishing_distribution"]["publish_authorized"] = True
        with self.assertRaises(PostproductionOutputError):
            run_non_blender_departments(self.brief, FakeAgent(responses))
    def test_analytics_only_runs_with_supplied_data(self):
        model = FakeAgent(payloads())
        result = run_non_blender_departments(self.brief, model, performance_data={"views": 100})
        self.assertIsNotNone(result.analytics)
        self.assertIn("Department 13", model.instructions["performance_analytics"])
    def test_unapproved_package_is_rejected(self):
        with self.assertRaises(ValueError):
            run_non_blender_departments({"approval_status": "draft"}, FakeAgent(payloads()))

if __name__ == "__main__":
    unittest.main()
