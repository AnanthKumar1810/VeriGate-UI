import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

import judge_console


class JudgeConsoleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), judge_console.make_handler(Path(__file__).resolve().parents[1]))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def get(self, route):
        with urlopen(self.base + route, timeout=5) as response:
            return response.status, response.headers.get_content_type(), response.read()

    def test_overview_and_groups_are_loaded(self):
        _, _, body = self.get("/api/summary")
        summary = json.loads(body)
        self.assertEqual(summary["groups"], 54)
        self.assertEqual(summary["core_groups"], 48)
        self.assertEqual(summary["gui_groups"], 6)
        self.assertEqual(summary["core_responses"] + summary["gui_responses"], 486)
        core, gui = judge_console.load_groups(track="core"), judge_console.load_groups(track="gui")
        self.assertEqual(core[0]["family"], "Completed")
        self.assertEqual(gui[0]["family"], "Dense")
        self.assertEqual([case["variant"] for case in gui[0]["cases"]], ["Base", "Semantic", "Nuisance"])

    def test_case_browser_does_not_leak_reference_truth(self):
        _, _, body = self.get("/api/groups?track=all")
        payload = json.loads(body)
        encoded = body.decode("utf-8")
        self.assertEqual(len(payload["groups"]), 54)
        self.assertNotIn('"answer"', encoded)
        self.assertNotIn('"truth"', encoded)
        self.assertNotIn('"visible_facts"', encoded)
        first = payload["groups"][0]["cases"][0]
        self.assertEqual(set(first["controls"]), {"image", "question_only", "dom_text"})
        self.assertIn("image_url", first)

    def test_reference_is_revealed_only_by_reference_route(self):
        _, _, body = self.get("/api/reference?id=cloud-eligible-000-base")
        ref = json.loads(body)
        self.assertIs(ref["answer"], False)
        self.assertEqual(ref["visible_facts"]["Approval"], "Pending")

    def test_domain_filter_and_interactive_case(self):
        _, _, body = self.get("/api/groups?track=gui")
        groups = json.loads(body)["groups"]
        self.assertEqual(len(groups), 6)
        self.assertTrue(all(group["domain"].startswith("GUI ") for group in groups))
        selection = next(g for g in groups if g["id"] == "gui-cloud-selection")
        _, mime, body = self.get(selection["cases"][0]["interactive_url"])
        self.assertEqual(mime, "text/html")
        self.assertIn(b"radio", body.lower())

    def test_unlisted_artifacts_and_paths_are_denied(self):
        for route in ("/artifact/env", "/image/../../README.md", "/interactive/gui-dataset/%2e%2e/README.md"):
            with self.assertRaises(HTTPError) as ctx:
                urlopen(self.base + route, timeout=5)
            self.assertIn(ctx.exception.code, (400, 404))

    def test_cross_origin_check_trigger_is_rejected(self):
        from urllib.request import Request
        request = Request(self.base + "/api/run-checks", data=b"", method="POST", headers={"Origin": "https://example.invalid"})
        with self.assertRaises(HTTPError) as ctx:
            urlopen(request, timeout=5)
        self.assertEqual(ctx.exception.code, 403)

    def test_home_loads_interface_without_remote_font_dependency(self):
        _, mime, body = self.get("/")
        self.assertEqual(mime, "text/html")
        self.assertIn(b"Explore the cases", body)
        _, css_mime, css = self.get("/judge_console.css")
        self.assertEqual(css_mime, "text/css")
        self.assertNotIn(b"fonts.googleapis.com", css)


if __name__ == "__main__":
    unittest.main()
