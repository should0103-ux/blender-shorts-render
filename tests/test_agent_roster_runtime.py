import unittest

from creator_studio.agent_roster import (
    can_execute_contract,
    department_readiness,
    get_agent,
    list_agents,
    load_roster,
)


class AgentRosterRuntimeTests(unittest.TestCase):
    def test_runtime_loads_all_fifty_agents(self):
        self.assertEqual(len(load_roster()["agents"]), 50)
        self.assertEqual(len(list_agents()), 50)

    def test_agent_lookup_is_case_insensitive(self):
        self.assertEqual(get_agent("zf-06")["name"], "Topic Discovery")
        self.assertEqual(get_agent("topic discovery")["id"], "ZF-06")

    def test_unknown_agent_fails_closed(self):
        with self.assertRaises(KeyError):
            get_agent("Imaginary Agent")

    def test_department_filter_and_readiness_summary(self):
        self.assertEqual(len(list_agents("Topic & Script")), 5)
        self.assertEqual(sum(sum(v.values()) for v in department_readiness().values()), 50)

    def test_rights_gated_agents_are_not_executable(self):
        self.assertTrue(can_execute_contract("ZF-04"))
        self.assertFalse(can_execute_contract("ZF-02"))
        self.assertTrue(can_execute_contract("ZF-06"))


if __name__ == "__main__":
    unittest.main()
