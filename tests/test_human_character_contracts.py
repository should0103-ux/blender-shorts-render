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
        self.assertIn('p["trouser_hem_adjustment"]["max_raise_m"]>=0.1',workflow)
    def test_human_builder_has_visible_footwear_gate_and_closeup(self):
        source=(ROOT/"blender/photoreal_human_production.py").read_text(encoding="utf-8")
        workflow=(ROOT/".github/workflows/photoreal-human-production.yml").read_text(encoding="utf-8")
        self.assertIn('not o.name.startswith("WGT-")',source)
        self.assertIn("scene.ray_cast(depsgraph,cam.location,direction)",source)
        self.assertIn('"shoe_visibility":shoe_visibility',source)
        self.assertIn('"first_hit_objects":[hit_obj.name if hit and hit_obj else None]',source)
        self.assertIn("threshold = garment_min + body_height * 0.06",source)
        self.assertIn("--foot-render output/photoreal-human/zackdfilms-human-feet-closeup.png",workflow)
        self.assertIn('all(v["visible"] for v in full["shoe_visibility"].values())',workflow)
    def test_human_builder_uses_original_mpfb_shoes(self):
        source=(ROOT/"blender/photoreal_human_production.py").read_text(encoding="utf-8")
        workflow=(ROOT/".github/workflows/photoreal-human-production.yml").read_text(encoding="utf-8")
        ast.parse(source)
        self.assertIn('bpy.data.objects.get("ZF_Clothes_shoes01")',source)
        self.assertIn("evaluated_shoes.to_mesh()",source)
        self.assertIn("def align_shoes_to_floor",source)
        self.assertIn("shoe_floor_alignment=align_shoes_to_floor(original_shoe_obj,floor_z)",source)
        self.assertIn('"shoe_floor_alignment":shoe_floor_alignment',source)
        self.assertIn('"original_shoe_asset":{"object":original_shoe_obj.name',source)
        self.assertNotIn("add_custom_sneakers",source)
        self.assertIn('p["original_shoe_asset"]["vertices"]>=1000',workflow)
        self.assertIn('all(v["visible"] for v in full["shoe_visibility"].values())',workflow)
    def test_production_workflow_uses_machine_readable_motion_report(self):
        workflow=(ROOT/".github/workflows/photoreal-human-production.yml").read_text(encoding="utf-8")
        self.assertIn("--report output/photoreal-human/rig-motion-qa.json",workflow)
        self.assertNotIn("> output/photoreal-human/rig-motion-qa.json",workflow)
    def test_skill_pack_is_present(self):
        for name in ("blender-director","realistic-style","character-artist","sculpting","retopology","rigging","animation","hair-groom","cloth-sim","uv-workflow","materials","texture-workflow","lighting","camera-cinematography","rendering","qa-review"):
            self.assertTrue((ROOT/".claude/skills"/name/"SKILL.md").is_file(),name)
if __name__=="__main__": unittest.main()
