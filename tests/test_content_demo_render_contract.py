import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content-system"
SCENARIOS = CONTENT / "test-scenarios" / "demo-e2e-scenarios.json"
SATISFACTION = CONTENT / "test-scenarios" / "current-satisfaction.json"
TOOLCHAIN_STATUS = CONTENT / "test-scenarios" / "toolchain-status.json"
INPUT_VIDEO_ANALYSIS = CONTENT / "test-scenarios" / "input-video-analysis.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class ContentDemoRenderContractTests(unittest.TestCase):
    def test_scenarios_cover_demo_e2e_workflow(self):
        manifest = load_json(SCENARIOS)
        self.assertEqual(manifest["schema_version"], "content-sys.demo_e2e_scenarios.v1")
        self.assertEqual(manifest["source"]["render_e2e_backlog_id"], "CS-CONTENT-DEMO-RENDER-E2E-20260531")

        scenario_ids = [item["id"] for item in manifest["scenarios"]]
        self.assertEqual(len(scenario_ids), len(set(scenario_ids)))
        self.assertEqual(
            set(scenario_ids),
            {
                "S1-contract-to-storyboard",
                "S2-video-ingest-readiness",
                "S3-demo-capture-plan",
                "S4-narration-caption-voice",
                "S5-rendered-video-assembly",
                "S6-governed-close-evidence",
            },
        )

    def test_required_source_artifacts_exist(self):
        manifest = load_json(SCENARIOS)
        required_now = {
            artifact
            for scenario in manifest["scenarios"]
            for artifact in scenario.get("required_now", [])
        }
        for artifact in sorted(required_now):
            with self.subTest(artifact=artifact):
                self.assertTrue((ROOT / artifact).exists(), artifact)

    def test_capture_plan_maps_every_storyboard_scene(self):
        manifest = load_json(SCENARIOS)
        capture_plan = (CONTENT / "capture-plan.md").read_text(encoding="utf-8")
        storyboard = (CONTENT / "storyboard.md").read_text(encoding="utf-8")
        for scene in manifest["storyboard_scenes"]:
            with self.subTest(scene=scene):
                self.assertIn(scene, storyboard)
                self.assertIn(scene, capture_plan)

    def test_cli_first_toolchain_is_declared(self):
        manifest = load_json(SCENARIOS)
        tools = manifest["toolchain_candidates"]
        self.assertEqual(tools["video_probe"], ["ffprobe"])
        self.assertIn("ffmpeg", tools["audio_extract"])
        self.assertIn("ffmpeg", tools["frame_extract"])
        self.assertIn("scenedetect", tools["scene_detect"])
        self.assertIn("whisperx", tools["speech_to_text"])
        self.assertIn("piper", tools["text_to_speech"])
        self.assertIn("ffmpeg", tools["assembly"])

    def test_current_satisfaction_report_matches_scenarios_and_does_not_overclaim(self):
        manifest = load_json(SCENARIOS)
        report = load_json(SATISFACTION)
        self.assertEqual(report["schema_version"], "content-sys.demo_e2e_satisfaction.v1")

        scenario_ids = {item["id"] for item in manifest["scenarios"]}
        result_ids = {item["scenario_id"] for item in report["scenario_results"]}
        self.assertEqual(scenario_ids, result_ids)

        final_outputs = [
            CONTENT / "generated-output" / "render" / "demo-public.mp4",
            CONTENT / "generated-output" / "render" / "demo-proof.mp4",
            CONTENT / "generated-output" / "render" / "render-manifest.json",
        ]
        if not all(path.exists() for path in final_outputs):
            self.assertNotEqual(report["overall_status"], "satisfied")

        rendered = next(
            item for item in report["scenario_results"]
            if item["scenario_id"] == "S5-rendered-video-assembly"
        )
        if not all(path.exists() for path in final_outputs):
            self.assertIn(rendered["status"], {"blocked", "scenario_ready"})

    def test_voice_caption_contract_keeps_public_safe_boundary(self):
        checked = [
            CONTENT / "narration-script.md",
            CONTENT / "captions" / "README.md",
            SCENARIOS,
            SATISFACTION,
            TOOLCHAIN_STATUS,
            INPUT_VIDEO_ANALYSIS,
        ]
        forbidden = [
            "PRIVATE" + "_",
            "raw" + "_events",
            "hidden model context" + " dump",
            "Judgment" + " Brain",
            "judgment" + "-brain",
            "JB-" + "CONTENT",
            "/Users" + "/" + "yingzhang",
            "github" + "_pat",
            "gho" + "_",
            "sk" + "-",
        ]
        for path in checked:
            text = path.read_text(encoding="utf-8")
            for marker in forbidden:
                with self.subTest(path=path.name, marker=marker):
                    self.assertNotIn(marker, text)

    def test_toolchain_status_records_installed_cli_and_smoke_test(self):
        status = load_json(TOOLCHAIN_STATUS)
        self.assertEqual(status["schema_version"], "content-sys.demo_toolchain_status.v1")
        self.assertEqual(status["backlog_id"], "CS-CONTENT-DEMO-RENDER-E2E-20260531")

        required_tools = {
            "ffmpeg",
            "ffprobe",
            "yt-dlp",
            "scenedetect",
            "whisper-cli",
            "piper",
        }
        self.assertEqual(required_tools, set(status["cli_tools"]))
        for tool in sorted(required_tools):
            with self.subTest(tool=tool):
                record = status["cli_tools"][tool]
                self.assertEqual(record["status"], "installed")
                self.assertTrue(record["path"])
                self.assertNotIn("/Users" + "/", record["path"])
                self.assertTrue(record["version"])

        self.assertEqual(status["models"]["whisper"]["status"], "downloaded")
        self.assertEqual(status["models"]["piper_voice"]["status"], "downloaded")
        self.assertEqual(status["smoke_test"]["status"], "passed")
        self.assertIn("demo.mp4", status["smoke_test"]["artifacts"])
        self.assertIn("transcript.txt", status["smoke_test"]["artifacts"])

    def test_real_input_video_analysis_records_ingest_evidence_without_tracking_media(self):
        analysis = load_json(INPUT_VIDEO_ANALYSIS)
        self.assertEqual(analysis["schema_version"], "content-sys.input_video_analysis.v1")
        self.assertEqual(analysis["backlog_id"], "CS-CONTENT-DEMO-RENDER-E2E-20260531")
        self.assertEqual(analysis["source"]["video_id"], "sample-demo-video")
        self.assertEqual(analysis["generated_artifacts_policy"]["git_policy"], "ignored")

        self.assertGreater(analysis["probe"]["duration_seconds"], 300)
        self.assertEqual(analysis["probe"]["video"]["codec"], "h264")
        self.assertEqual(analysis["derived_artifacts"]["sampled_frames"]["count"], 10)
        self.assertEqual(analysis["derived_artifacts"]["scene_detection"]["scene_count"], 21)
        self.assertGreaterEqual(analysis["derived_artifacts"]["whisper_transcript"]["word_count"], 700)

        hashes = [
            analysis["download"]["sha256"],
            analysis["derived_artifacts"]["audio_wav"]["sha256"],
            analysis["derived_artifacts"]["scene_detection"]["sha256"],
            analysis["derived_artifacts"]["whisper_transcript"]["sha256"],
        ]
        for digest in hashes:
            with self.subTest(digest=digest):
                self.assertEqual(len(digest), 64)

        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("content-system/generated-output/**", gitignore)
        self.assertIn("!content-system/generated-output/README.md", gitignore)


if __name__ == "__main__":
    unittest.main()
