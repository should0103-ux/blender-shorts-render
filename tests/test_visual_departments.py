import unittest

from creator_studio.visual_departments import run_visual_department


class VisualDepartmentTests(unittest.TestCase):
    def blueprint(self):
        return {"approval_status": "approved", "shot_list": [{"shot_id": "s1"}]}

    def fake(self, agent, prompt, payload):
        return {
            "ZF-27": {"retopology_plan": {"topology_target": "deforming quad mesh", "edge_flow": ["loops"],
                       "deformation_zones": ["shoulder", "knee"], "poly_budget": 12000, "acceptance_checks": ["deform"]}},
            "ZF-30": {"grooming_cloth_plan": {"hair_system": "strand groom", "cloth_system": "cloth sim",
                       "simulation_constraints": ["low substeps preview"], "collision_objects": ["body"], "acceptance_checks": ["penetration"]}},
            "ZF-33": {"vfx_cues": [{"cue_id": "v1", "shot_id": "s1", "start_frame": 1, "end_frame": 30, "acceptance_checks": ["visibility"]}]},
            "ZF-34": {"graphics_cues": [{"cue_id": "g1", "shot_id": "s1", "start_frame": 1, "end_frame": 20,
                       "safe_area": "center-safe", "acceptance_checks": ["legible"]}]},
            "ZF-35": {"lookdev_package": {"color_management": "AgX", "palette": ["neutral"], "materials": ["skin"],
                       "lighting": ["key", "fill", "rim"]}},
            "ZF-37": {"compositing_plan": {"render_passes": ["beauty", "shadow"], "layers": ["character", "background"],
                       "node_graph": ["denoise", "grade", "composite"], "output_format": "OpenEXR", "acceptance_checks": ["alpha"]}},
        }[agent["id"]]

    def test_six_visual_roles_return_validated_plans(self):
        result = run_visual_department(self.blueprint(), self.fake)
        self.assertEqual(result.status, "ready_for_human_review")
        self.assertEqual(len(result.outputs), 6)

    def test_unapproved_blueprint_blocks(self):
        result = run_visual_department({"approval_status": "draft"}, self.fake)
        self.assertEqual(result.status, "blocked")

    def test_unknown_shot_reference_needs_revision(self):
        def bad(agent, prompt, payload):
            output = dict(self.fake(agent, prompt, payload))
            if agent["id"] == "ZF-33":
                output["vfx_cues"] = [{"cue_id": "v1", "shot_id": "missing", "start_frame": 1,
                                       "end_frame": 2, "acceptance_checks": ["visible"]}]
            return output
        result = run_visual_department(self.blueprint(), bad)
        self.assertEqual(result.status, "needs_revision")


if __name__ == "__main__":
    unittest.main()
