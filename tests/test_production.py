import json
import unittest

from creator_studio.production import _load_instruction, run_production_department, validate_production_outputs


class ProductionDepartmentTests(unittest.TestCase):
    def setUp(self):
        self.blueprint = {
            "approval_status": "approved",
            "asset_inventory": [{"asset_id": "char_01"}, {"asset_id": "set_01"}],
            "shot_list": [{"shot_id": "shot_01"}],
        }

    def outputs(self):
        return {
            "asset_specification": {"assets": [
                {"asset_id": "char_01", "asset_type": "character", "name": "Hero", "dimensions_m": [1, 2, 1], "dependencies": [], "acceptance_checks": ["silhouette"]},
                {"asset_id": "set_01", "asset_type": "environment", "name": "Store", "dependencies": ["char_01"], "acceptance_checks": ["scale"]},
            ]},
            "character_build_planner": {"character_builds": [{"asset_id": "char_01"}]},
            "environment_prop_build_planner": {"environment_builds": [{"asset_id": "set_01"}], "prop_builds": []},
            "materials_lookdev_planner": {"lookdev": {"material_specs": [{"asset_id": "char_01"}]}},
            "scene_assembly_validator": {"scene_assemblies": [
                {"scene_id": "scene_01", "shot_ids": ["shot_01"], "asset_ids": ["char_01", "set_01"], "frame_range": [1, 90], "fps": 30, "resolution": [1080, 1920]}
            ]},
        }

    def test_blender_training_is_injected_into_department_three_prompts(self):
        prompt = _load_instruction("character_build_planner")
        self.assertIn("Verified reusable baseline", prompt)
        self.assertIn("Department 4 — Blender Execution & Automation", prompt)

    def test_valid_outputs(self):
        self.assertEqual(validate_production_outputs(self.outputs(), self.blueprint), [])

    def test_duplicate_asset_ids(self):
        data = self.outputs()
        data["asset_specification"]["assets"].append(dict(data["asset_specification"]["assets"][0]))
        self.assertTrue(any("duplicate ID" in e for e in validate_production_outputs(data, self.blueprint)))

    def test_unknown_dependency(self):
        data = self.outputs()
        data["asset_specification"]["assets"][0]["dependencies"] = ["missing"]
        self.assertTrue(any("unknown dependency" in e for e in validate_production_outputs(data, self.blueprint)))

    def test_unapproved_blueprint_blocks(self):
        blueprint = dict(self.blueprint, approval_status="pending")
        result = run_production_department(blueprint, lambda *args: "{}")
        self.assertEqual(result.status, "blocked")

    def test_plan_only_handoff(self):
        data = self.outputs()
        names = ["asset_specification", "character_build_planner", "environment_prop_build_planner", "materials_lookdev_planner", "scene_assembly_validator"]
        def fake_call(name, instructions, payload):
            return json.dumps(data[name])
        result = run_production_department(self.blueprint, fake_call)
        self.assertEqual(result.status, "ready_for_human_approval")
        self.assertEqual(result.handoff["execution_mode"], "plan_only")
        self.assertTrue(result.handoff["approval_required_before_blender_execution"])
        self.assertFalse(result.handoff["existing_blend_files_mutated"])


if __name__ == "__main__":
    unittest.main()
