import json
import os
import tempfile
import unittest

from creator_studio.agents import AgentOutputError, run_topic_script_department, persist_department_run
from creator_studio.topic_script import TopicScriptStore


def outputs(research_status="ready"):
    return {
        "topic_discovery": {
            "agent":"topic_discovery","topics":[{"topic_id":"T1","title":"A scale mystery","premise":"A verified comparison","central_question":"How large is it?","category":"science","format":"factual","research_questions":["verify scale"],"target_duration_seconds":30}],
            "recommended_topic_id":"T1","rejection_notes":[]
        },
        "hook_analysis": {
            "agent":"hook_analysis","hook_options":[{"hook_id":"H1","text":"A surprising scale comparison opens the story.","pattern":"scale surprise","curiosity_gap":"How large?","promise_to_viewer":"Explain the scale","evidence_required":["verified measurement"],"risk":"low"}],
            "recommended_hook_id":"H1","reason":"Clear and supportable","must_pay_off":["actual scale"]
        },
        "story_structure": {
            "agent":"story_structure","structure_type":"science_explainer","central_question":"How large?","beats":[
                {"beat_id":"B1","name":"Hook","purpose":"Open","seconds":5,"new_information":"Comparison","visual_direction":"Simple scale graphic","source_claim_ids":[]},
                {"beat_id":"B2","name":"Explain","purpose":"Clarify","seconds":15,"new_information":"Verified scale","visual_direction":"Scale animation","source_claim_ids":["C1"]},
                {"beat_id":"B3","name":"Payoff","purpose":"Resolve","seconds":10,"new_information":"Answer","visual_direction":"Final comparison","source_claim_ids":["C1"]}
            ],"total_seconds":30,"open_questions":[],"weak_links":[]
        },
        "script_research": {
            "agent":"script_research","research_status":research_status,"claims":[
                {"claim_id":"C1","claim":"A factual scale claim","status":"verified","confidence":0.95,"sources":[{"title":"Official data","publisher":"Example Institute","url":"https://example.org/data","source_type":"primary","accessed_at":"2026-12-04","supporting_detail":"Source supports claim"}],"safe_wording":"Carefully stated fact","caveat":""}
            ],"counter_evidence":[],"omit_claim_ids":[],"research_gaps":[],"writer_instructions":[]
        },
        "original_script_writer": {
            "agent":"original_script_writer","title":"A scale mystery","language":"en","target_duration_seconds":30,
            "estimated_duration_seconds":30,"duration_assumption":"Measured at 150 wpm","narration":"Here is a concise original explanation with a clear payoff.",
            "word_count":10,"beat_map":[{"beat_id":"B1","start_seconds":0,"end_seconds":5,"purpose":"Hook"}],
            "source_claim_ids_used":["C1"],"claims_omitted":[],"originality_notes":"Fresh structure and wording.",
            "quality_check":{"hook_payoff":True,"facts_traceable":True,"plain_language":True,"visualizable":True,"no_reference_copying":True,"duration_in_range":True},
            "human_review_required":True
        }
    }


class FakeModel:
    def __init__(self, payloads):
        self.responses = payloads
        self.calls = []
        self.instructions = []
        self.payloads = []

    def __call__(self, name, instructions, payload):
        self.calls.append(name)
        self.instructions.append(instructions)
        self.payloads.append(payload)
        return json.dumps(self.responses[name])


class AgentPipelineTests(unittest.TestCase):
    def test_all_five_agents_run_in_order(self):
        model = FakeModel(outputs())
        result = run_topic_script_department({"seed":"scale","target_duration_seconds":30}, model)
        self.assertEqual(model.calls, ["topic_discovery","hook_analysis","story_structure","script_research","original_script_writer"])
        self.assertEqual(result.status, "ready_for_human_review")
        self.assertIsNotNone(result.script)

    def test_multi_video_knowledge_is_injected(self):
        model = FakeModel(outputs())
        run_topic_script_department({"seed":"scale","target_duration_seconds":30}, model)
        self.assertIn("Shared production grammar", model.payloads[0]["reference_knowledge"])
        self.assertIn("Multi-video reference intelligence", model.instructions[-1])

    def test_blocked_research_prevents_writer(self):
        model = FakeModel(outputs("blocked"))
        result = run_topic_script_department({"seed":"unsupported","target_duration_seconds":30}, model)
        self.assertEqual(result.status, "blocked")
        self.assertIsNone(result.script)
        self.assertNotIn("original_script_writer", model.calls)

    def test_wrong_beat_duration_fails(self):
        payloads = outputs()
        payloads["story_structure"]["beats"][0]["seconds"] = 4
        model = FakeModel(payloads)
        with self.assertRaises(AgentOutputError):
            run_topic_script_department({"seed":"scale","target_duration_seconds":30}, model)

    def test_bad_json_fails_closed(self):
        def bad_model(name, instructions, payload):
            return "not json"
        with self.assertRaises(AgentOutputError):
            run_topic_script_department({"seed":"scale","target_duration_seconds":30}, bad_model)

    def test_quality_failure_requires_revision(self):
        payloads = outputs()
        payloads["original_script_writer"]["quality_check"]["facts_traceable"] = False
        model = FakeModel(payloads)
        result = run_topic_script_department({"seed":"scale","target_duration_seconds":30}, model)
        self.assertEqual(result.status, "needs_revision")

    def test_persists_idea_and_script(self):
        model = FakeModel(outputs())
        result = run_topic_script_department({"seed":"scale","target_duration_seconds":30}, model)
        with tempfile.TemporaryDirectory() as tmp:
            store = TopicScriptStore(os.path.join(tmp,"test.db"))
            idea_id, script_id = persist_department_run(store, result)
            self.assertGreater(idea_id, 0)
            self.assertGreater(script_id, 0)
            self.assertEqual(store.db.execute("SELECT COUNT(*) FROM scripts").fetchone()[0], 1)
            store.close()


if __name__ == "__main__":
    unittest.main()
