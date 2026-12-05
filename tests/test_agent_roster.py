"""Regression tests for the canonical 50-agent production roster."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class AgentRosterTests(unittest.TestCase):
    def test_roster_has_exactly_fifty_unique_agents(self):
        data = json.loads((ROOT / "agents/AGENT_ROSTER_50.json").read_text(encoding="utf-8"))
        self.assertEqual(data["count"], 50)
        self.assertEqual(len(data["agents"]), 50)
        self.assertEqual(len({a["id"] for a in data["agents"]}), 50)
        self.assertEqual(len({a["name"] for a in data["agents"]}), 50)
        self.assertEqual([a["id"] for a in data["agents"]], [f"ZF-{i:02d}" for i in range(1, 51)])

    def test_every_agent_has_department_and_readiness_state(self):
        data = json.loads((ROOT / "agents/AGENT_ROSTER_50.json").read_text(encoding="utf-8"))
        for agent in data["agents"]:
            with self.subTest(agent=agent["id"]):
                self.assertTrue(agent["department"].strip())
                self.assertTrue(agent["status"].strip())
                self.assertTrue(agent["name"].strip())
                self.assertTrue(agent["responsibility"].strip())
                self.assertIn(agent["name"], agent["system_prompt"])
                self.assertIn("BLOCKED", agent["system_prompt"])
                self.assertIn("Current implementation status: " + agent["status"] + ".", agent["system_prompt"])

if __name__ == "__main__":
    unittest.main()
