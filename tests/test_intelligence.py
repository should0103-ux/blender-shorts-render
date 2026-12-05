import unittest

from creator_studio.intelligence import run_intelligence_department


class IntelligenceTests(unittest.TestCase):
    def evidence(self):
        return {
            "channel_observations": [{"channel_id": "c1", "source_ref": "https://example.org/channel"}],
            "reference_observations": [{"video_id": "v1", "source_ref": "https://example.org/video"}],
            "trend_observations": [{"topic": "science", "source_ref": "https://example.org/trend", "observed_at": "2026-12-01"}],
        }

    def fake(self, agent, prompt, payload):
        return {
            "ZF-01": {"channels": [{"channel_id": "c1", "source_ref": "https://example.org/channel"}],
                      "recommended_channel_ids": ["c1"]},
            "ZF-03": {"patterns": [{"pattern_id": "p1", "description": "curiosity gap", "evidence_refs": ["https://example.org/video"]}]},
            "ZF-04": {"opportunities": [{"opportunity_id": "o1", "originality_angle": "new explanatory angle"}],
                      "recommended_opportunity_id": "o1"},
            "ZF-05": {"trend_assessment": "rising", "source_refs": ["https://example.org/trend"],
                      "freshness_status": "fresh"},
        }[agent["id"]]

    def test_four_research_roles_run_with_fresh_evidence(self):
        result = run_intelligence_department({"as_of_date": "2026-12-05"}, self.evidence(), self.fake)
        self.assertEqual(result.status, "ready_for_human_review")
        self.assertEqual(set(result.outputs), {"ZF-01", "ZF-03", "ZF-04", "ZF-05"})

    def test_missing_source_evidence_blocks(self):
        evidence = self.evidence()
        evidence["trend_observations"] = []
        result = run_intelligence_department({"as_of_date": "2026-12-05"}, evidence, self.fake)
        self.assertEqual(result.status, "blocked")

    def test_stale_trend_evidence_blocks(self):
        evidence = self.evidence()
        evidence["trend_observations"][0]["observed_at"] = "2026-10-01"
        result = run_intelligence_department({"as_of_date": "2026-12-05"}, evidence, self.fake)
        self.assertEqual(result.status, "blocked")

    def test_bad_recommendation_requires_revision(self):
        def bad(agent, prompt, payload):
            result = dict(self.fake(agent, prompt, payload))
            if agent["id"] == "ZF-04":
                result["recommended_opportunity_id"] = "missing"
            return result
        result = run_intelligence_department({"as_of_date": "2026-12-05"}, self.evidence(), bad)
        self.assertEqual(result.status, "needs_revision")


if __name__ == "__main__":
    unittest.main()
