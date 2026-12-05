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
    def test_skill_pack_is_present(self):
        for name in ("blender-director","realistic-style","character-artist","sculpting","retopology","rigging","animation","hair-groom","cloth-sim","uv-workflow","materials","texture-workflow","lighting","camera-cinematography","rendering","qa-review"):
            self.assertTrue((ROOT/".claude/skills"/name/"SKILL.md").is_file(),name)
if __name__=="__main__": unittest.main()
