import json
from html.parser import HTMLParser
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content-system"
FIXTURE = ROOT / "system-fixture"
WORKFLOW = CONTENT / "video-request-workflow.json"
PAGE = CONTENT / "video-request-page.html"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class IdCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.file_inputs = 0
        self.buttons = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        if "id" in attr_map:
            self.ids.add(attr_map["id"])
        if tag == "input" and attr_map.get("type") == "file":
            self.file_inputs += 1
        if tag == "button":
            self.buttons.append(attr_map.get("id", ""))


class VideoRequestWorkflowTests(unittest.TestCase):
    def test_workflow_declares_page_and_folder_entrypoints(self):
        workflow = load_json(WORKFLOW)
        self.assertEqual(workflow["schema_version"], "content-sys.video_request_workflow.v1")

        entrypoints = {item["id"]: item for item in workflow["entrypoints"]}
        self.assertEqual(entrypoints["simple_page"]["path"], "content-system/video-request-page.html")
        self.assertEqual(entrypoints["folder_import"]["path_template"], "video-request/")

        folder = workflow["folder_import_contract"]
        self.assertEqual(folder["root"], "video-request/")
        self.assertIn("request.json", folder["required_files"])
        self.assertIn("brief.md", folder["required_files"])
        self.assertIn("video-request/assets/manifest.json", folder["expected_layout"])

    def test_video_request_state_machine_is_ordered_and_safe(self):
        workflow = load_json(WORKFLOW)
        machine = workflow["state_machine"]
        states = {item["id"]: item for item in machine["states"]}

        self.assertEqual(machine["initial"], "draft")
        self.assertEqual(machine["terminal"], ["published", "archived"])
        for required in [
            "draft",
            "assets_ready",
            "brief_ready",
            "plan_ready",
            "preview_ready",
            "revision_requested",
            "approved",
            "rendered",
            "published",
            "archived",
        ]:
            with self.subTest(state=required):
                self.assertIn(required, states)

        self.assertIn("revision_requested", states["preview_ready"]["allowed_next"])
        self.assertIn("rendered", states["approved"]["allowed_next"])
        self.assertEqual(states["archived"]["allowed_next"], [])

    def test_asset_inbox_and_revision_policy_are_machine_checkable(self):
        workflow = load_json(WORKFLOW)
        asset_types = {
            item["id"]: item for item in workflow["asset_inbox"]["supported_asset_types"]
        }
        self.assertTrue(
            {
                "screen_recording",
                "audio_recording",
                "image_reference",
                "text_reference",
            }.issubset(asset_types)
        )
        self.assertIn(".mp4", asset_types["screen_recording"]["extensions"])
        self.assertIn("sha256", asset_types["audio_recording"]["required_metadata"])

        revisions = workflow["brief_revision_policy"]
        self.assertTrue(revisions["source_request_is_immutable"])
        self.assertTrue(revisions["current_revision_pointer_required"])
        self.assertIn("affected_scenes", revisions["each_revision_records"])
        self.assertIn("selected_scenes", revisions["rerender_scopes"])

    def test_content_backlog_hides_internal_evidence_from_ordinary_users(self):
        workflow = load_json(WORKFLOW)
        backlog = workflow["content_backlog"]
        self.assertEqual(backlog["user_visible_name"], "Video Request Queue")
        self.assertIn("current_brief_revision", backlog["item_fields"])
        self.assertIn("render_manifest", backlog["internal_evidence_refs"])
        self.assertIn("route_context_hash", backlog["ordinary_user_hidden_fields"])
        self.assertIn("close_gate_evidence", backlog["ordinary_user_hidden_fields"])

        public_safety = workflow["public_safety"]
        self.assertEqual(public_safety["generated_media_default_git_policy"], "ignored")
        self.assertIn("local machine paths", public_safety["public_fixtures_must_not_include"])

    def test_static_page_exposes_user_facing_controls(self):
        parser = IdCollector()
        parser.feed(PAGE.read_text(encoding="utf-8"))

        for required_id in [
            "requestForm",
            "pageMode",
            "folderMode",
            "title",
            "requirement",
            "assets",
            "revision",
            "statusGrid",
            "queue",
            "manifestPreview",
            "exportButton",
        ]:
            with self.subTest(required_id=required_id):
                self.assertIn(required_id, parser.ids)

        self.assertEqual(parser.file_inputs, 1)
        self.assertIn("exportButton", parser.buttons)

    def test_fixture_layers_register_video_request_workflow(self):
        protocols = load_json(FIXTURE / "protocols" / "protocol-registry.json")
        protocol_names = {item["name"] for item in protocols["protocols"]}
        self.assertIn("content-sys.video.request.workflow.v1", protocol_names)
        self.assertIn("content-sys.video.folder.import.v1", protocol_names)

        evidence = load_json(FIXTURE / "evidence" / "evidence-policy.json")
        evidence_levels = {item["id"]: item for item in evidence["evidence_levels"]}
        self.assertIn("video_request_intake", evidence_levels)
        self.assertIn("brief_revision", evidence_levels["video_request_intake"]["artifacts"])

        gates = {item["id"]: item for item in evidence["gates"]}
        self.assertIn("video_request_gate", gates)
        self.assertIn("asset_manifest", gates["video_request_gate"]["requires"])

        experts = load_json(FIXTURE / "experts" / "expert-routing.json")
        lanes = {item["id"]: item for item in experts["default_expert_lanes"]}
        video = lanes["video_workflow"]
        self.assertIn("video request", video["trigger_terms"])
        self.assertIn("video_request_manifest", video["required_inputs"])


if __name__ == "__main__":
    unittest.main()
