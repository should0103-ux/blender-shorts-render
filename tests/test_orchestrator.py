import unittest

from creator_studio.orchestrator import execute_agent, readiness_snapshot, validate_handoff


def good(agent_id):
    return {"agent_id": agent_id, "status": "complete", "summary": "validated output",
            "inputs_used": ["brief"], "outputs": [{"ref": "artifact://result"}],
            "evidence": [{"type": "test", "ref": "ci://run"}], "blockers": [],
            "next_agent": None, "schema_version": "1.0"}


class OrchestratorTests(unittest.TestCase):
    def test_handoff_contract_accepts_evidence_backed_completion(self):
        self.assertEqual(validate_handoff("ZF-06", good("ZF-06")), [])

    def test_complete_without_evidence_is_rejected(self):
        value = good("ZF-06")
        value["evidence"] = []
        self.assertTrue(any("evidence" in e for e in validate_handoff("ZF-06", value)))

    def test_unknown_or_plan_only_role_fails_closed(self):
        result = execute_agent("ZF-33", {"brief": "x"}, lambda *args: good("ZF-33"))
        self.assertEqual(result.status, "blocked")
        self.assertTrue(result.errors)

    def test_executor_output_is_validated_and_cached(self):
        calls = []
        def executor(agent, prompt, payload):
            calls.append(agent["id"])
            return good(agent["id"])
        cache = {}
        first = execute_agent("ZF-06", {"topic": "x"}, executor, idempotency_cache=cache)
        second = execute_agent("ZF-06", {"topic": "x"}, executor, idempotency_cache=cache)
        self.assertEqual(first.status, "complete")
        self.assertEqual(second.status, "complete")
        self.assertEqual(calls, ["ZF-06"])

    def test_dependency_gate_blocks_without_verified_predecessor(self):
        result = execute_agent("ZF-07", {}, lambda *args: good("ZF-07"))
        self.assertEqual(result.status, "blocked")

    def test_readiness_does_not_claim_live_agents(self):
        snapshot = readiness_snapshot()
        self.assertEqual(snapshot["registered"], 50)
        self.assertEqual(snapshot["implemented_contracts"], 25)
        self.assertEqual(snapshot["partial_execution"], 7)
        self.assertEqual(snapshot["not_ready_or_restricted"], 18)
        self.assertFalse(snapshot["all_agents_live"])
        self.assertTrue(snapshot["provider_execution_required"])


if __name__ == "__main__":
    unittest.main()
