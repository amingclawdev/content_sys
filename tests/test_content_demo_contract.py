import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content-system"
FIXTURE = ROOT / "system-fixture"


class ContentDemoContractTests(unittest.TestCase):
    def test_demo_artifacts_exist_and_reference_route_evidence(self):
        required = [
            "demo-brief.md",
            "storyboard.md",
            "shot-list.md",
            "render-pipeline.md",
        ]
        for name in required:
            with self.subTest(name=name):
                self.assertTrue((CONTENT / name).exists())

        brief = (CONTENT / "demo-brief.md").read_text(encoding="utf-8")
        self.assertIn("route-20260531-9714f68dd7", brief)
        self.assertIn("CS-CONTENT-PRODUCTION-VIDEO-DEMO-20260531", brief)
        self.assertIn("CONTENT-DECISION-ROUTE-20260531", brief)
        self.assertIn("Technical demo video producer", brief)

    def test_storyboard_maps_scenes_to_evidence_checkpoints(self):
        storyboard = (CONTENT / "storyboard.md").read_text(encoding="utf-8")
        self.assertIn("Evidence Checkpoint", storyboard)
        for scene in [
            "Fuzzy Request",
            "Expert Route",
            "Backlog Contract",
            "Production Plan",
            "Evidence Gate",
            "Repeatable Output",
        ]:
            with self.subTest(scene=scene):
                self.assertIn(scene, storyboard)

    def test_video_expert_contract_is_machine_checkable(self):
        expert_routing = json.loads(
            (FIXTURE / "experts" / "expert-routing.json").read_text(encoding="utf-8")
        )
        lanes = {item["id"]: item for item in expert_routing["default_expert_lanes"]}
        video = lanes["video_workflow"]
        self.assertEqual(video["output_contract"], "video_demo_production_plan.v1")
        self.assertIn("demo_goal", video["required_inputs"])
        self.assertIn("render_pipeline", video["evidence_expectations"])

        contract = expert_routing["specialized_output_contracts"]["video_demo_production_plan.v1"]
        self.assertTrue(contract["must_reference_backlog_contract"])
        self.assertTrue(contract["must_reference_route_context_hash"])
        self.assertFalse(contract["private_raw_memory_allowed"])

    def test_protocols_and_evidence_gates_include_content_demo(self):
        protocols = json.loads(
            (FIXTURE / "protocols" / "protocol-registry.json").read_text(encoding="utf-8")
        )
        names = {item["name"] for item in protocols["protocols"]}
        self.assertIn("content_sys.content.demo.plan.v1", names)
        self.assertIn("content_sys.content.render.pipeline.v1", names)
        self.assertIn("content_sys.demo.repro.evaluate.v1", names)

        evidence = json.loads(
            (FIXTURE / "evidence" / "evidence-policy.json").read_text(encoding="utf-8")
        )
        levels = {item["id"]: item for item in evidence["evidence_levels"]}
        self.assertIn("content_demo_production", levels)
        self.assertIn("demo_reproducibility_evaluation", levels)
        self.assertIn("privacy_review", levels["content_demo_production"]["artifacts"])

        gates = {item["id"]: item for item in evidence["gates"]}
        self.assertIn("video_demo_gate", gates)
        self.assertIn("main_demo_candidate_gate", gates)
        self.assertIn("render_pipeline", gates["video_demo_gate"]["requires"])


if __name__ == "__main__":
    unittest.main()
