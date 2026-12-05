import unittest

from creator_studio.learning import run_performance_learning, validate_learning_input


class LearningTests(unittest.TestCase):
    def metrics(self):
        return {"observed_at": "2026-12-01", "source_ref": "platform://analytics/1",
                "views": 10000, "impressions": 20000, "click_through_rate": 0.05,
                "average_view_duration_seconds": 18.2}

    def agent(self, agent, prompt, payload):
        return {"experiments": [{"experiment_id": "e1", "hypothesis": "stronger opening may improve retention",
                "single_change": "test alternate opening", "primary_metric": "first_3s_retention",
                "success_criterion": "increase by 5% relative", "sample_window": "3 comparable uploads",
                "causal_claim": False}], "evidence_refs": ["platform://analytics/1"]}

    def test_fresh_metrics_produce_reviewable_experiment(self):
        result = run_performance_learning(self.metrics(), "2026-12-05", self.agent)
        self.assertEqual(result.status, "ready_for_human_review")

    def test_missing_source_or_stale_metrics_block(self):
        metrics = self.metrics()
        metrics["source_ref"] = None
        self.assertTrue(validate_learning_input(metrics, "2026-12-05"))
        metrics = self.metrics()
        metrics["observed_at"] = "2026-09-01"
        self.assertTrue(validate_learning_input(metrics, "2026-12-05"))

    def test_causal_claim_is_rejected(self):
        def bad(agent, prompt, payload):
            output = dict(self.agent(agent, prompt, payload))
            output["experiments"] = [dict(output["experiments"][0], causal_claim=True)]
            return output
        result = run_performance_learning(self.metrics(), "2026-12-05", bad)
        self.assertEqual(result.status, "needs_revision")


if __name__ == "__main__":
    unittest.main()
