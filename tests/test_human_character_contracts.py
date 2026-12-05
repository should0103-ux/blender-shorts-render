"""Static tests for the human-character adapter and manifest."""
import ast, json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class HumanCharacterContracts(unittest.TestCase):
    def test_validator_parses(self):
        ast.parse((ROOT/"blender/zackdfilms/human_character.py").read_text(encoding="utf-8"))
    def test_manifest_is_explicitly_pending_and_unapproved(self):
        data=json.loads((ROOT/"production/human_character_manifest.example.json").read_text(encoding="utf-8"))
        self.assertFalse(data["approval"]["approved"])
        self.assertEqual(data["provenance"]["sha256"],"pending")
        self.assertEqual(data["generation_route"]["pose_mode"],"t-pose")
        self.assertEqual(data["validation"]["visual_qa"],"pending")
    def test_motion_qa_script_parses_without_importing_blender(self):
        source=(ROOT/"blender/zackdfilms_motion_qa.py").read_text(encoding="utf-8")
        ast.parse(source)
        self.assertIn("angular_velocity_discontinuities",source)
        self.assertIn("not pops and not speed and not angular_speed",source)
        self.assertIn("Path(a.report).write_text",source)
    def test_human_builder_uses_staged_cycles_qa_samples(self):
        source=(ROOT/"blender/photoreal_human_production.py").read_text(encoding="utf-8")
        self.assertIn("full_body_samples=48; face_samples=32; foot_samples=24",source)
        self.assertIn('"render_samples":{"full_body":full_body_samples,"face":face_samples,"feet":foot_samples}',source)
    def test_human_builder_exposes_shoes_with_trouser_hem_adjustment(self):
        source=(ROOT/"blender/photoreal_human_production.py").read_text(encoding="utf-8")
        workflow=(ROOT/".github/workflows/photoreal-human-production.yml").read_text(encoding="utf-8")
        self.assertIn("def raise_trouser_hems",source)
        self.assertIn('bpy.data.objects.get("ZF_Clothes_male_casualsuit01")',source)
        self.assertIn('p["trouser_hem_adjustment"]["moved_vertices"]>=10',workflow)
    def test_human_builder_has_visible_footwear_gate_and_closeup(self):
        source=(ROOT/"blender/photoreal_human_production.py").read_text(encoding="utf-8")
        workflow=(ROOT/".github/workflows/photoreal-human-production.yml").read_text(encoding="utf-8")
        self.assertIn('not o.name.startswith("WGT-")',source)
        self.assertIn("scene.ray_cast(depsgraph,cam.location,direction)",source)
        self.assertIn('"shoe_visibility":shoe_visibility',source)
        self.assertIn('"first_hit_objects":hit_names',source)
        self.assertIn("threshold=zmin+height*.06",source)
        self.assertIn("--foot-render output/photoreal-human/zackdfilms-human-feet-closeup.png",workflow)
        self.assertIn('all(v["visible"] for v in full["shoe_visibility"].values())',workflow)
    def test_human_builder_creates_paired_visible_shoes(self):
        source=(ROOT/"blender/photoreal_human_production.py").read_text(encoding="utf-8")
        workflow=(ROOT/".github/workflows/photoreal-human-production.yml").read_text(encoding="utf-8")
        ast.parse(source)
        self.assertIn("def add_custom_sneakers",source)
        self.assertIn('"Left"',source)
        self.assertIn('"Right"',source)
        self.assertIn('"custom_shoe_objects":custom_shoes["objects"]',source)
        self.assertIn("follow.inverse_matrix=bone_world.inverted() @ obj.matrix_world",source)
        self.assertIn("bone_mid=Vector(((head.x+tail.x)*.5",source)
        self.assertIn("foot_axis.z=0.0",source)
        self.assertIn('"custom_shoe_fit_diagnostics":custom_shoes["foot_fit_diagnostics"]',source)
        self.assertIn('x["horizontal_error_m"]<0.05',workflow)
        self.assertIn('"custom_shoe_follow_bones":custom_shoes["foot_parent_bones"]',source)
    def test_production_workflow_uses_machine_readable_motion_report(self):
        workflow=(ROOT/".github/workflows/photoreal-human-production.yml").read_text(encoding="utf-8")
        self.assertIn("--report output/photoreal-human/rig-motion-qa.json",workflow)
        self.assertNotIn("> output/photoreal-human/rig-motion-qa.json",workflow)
    def test_skill_pack_is_present(self):
        for name in ("blender-director","realistic-style","character-artist","sculpting","retopology","rigging","animation","hair-groom","cloth-sim","uv-workflow","materials","texture-workflow","lighting","camera-cinematography","rendering","qa-review"):
            self.assertTrue((ROOT/".claude/skills"/name/"SKILL.md").is_file(),name)
if __name__=="__main__": unittest.main()
