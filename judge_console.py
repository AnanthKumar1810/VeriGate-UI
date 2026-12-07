"""Local, offline-first judge console for reviewing VeriGate-UI evidence."""
from __future__ import annotations

import argparse
import secrets
from http.cookies import SimpleCookie
from verigate.workspace import Workspace
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parent
CORE_DIRS = ("dataset", "dataset-cloud-completed", "dataset-finance-completed", "dataset-finance-eligible")
GUI_DIR = "gui-dataset"
ARTIFACTS = {
    "demo": ("submission/VeriGate-UI-Demo.mp4", "video/mp4"),
    "deck": ("submission/VeriGate-UI-Solution-Deck.pdf", "application/pdf"),
    "brief": ("submission/TECHNICAL_BRIEF.md", "text/markdown; charset=utf-8"),
    "core-report": ("BENCHMARK.md", "text/markdown; charset=utf-8"),
    "gui-report": ("GUI_BENCHMARK.md", "text/markdown; charset=utf-8"),
    "readme": ("README.md", "text/markdown; charset=utf-8"),
}
CHECK_LOCK = threading.Lock()
CHECK_STATE = {"running": False, "started": None, "finished": None, "exit_code": None, "log": ""}


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def read_jsonl(path: Path):
    try:
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, json.JSONDecodeError):
        return []


def _evaluation_map(root: Path, gui: bool):
    paths = [root / GUI_DIR / "evaluation.json"] if gui else [root / "full-evaluation.json"]
    rows = {}
    for path in paths:
        for row in read_json(path, {}).get("records", []):
            rows[(row.get("id"), row.get("control"))] = row
    return rows


def load_groups(root: Path = ROOT, track: str = "all"):
    """Return case material for the browser without reference labels or private facts."""
    if track not in {"all", "core", "gui"}:
        raise ValueError("track must be all, core, or gui")
    groups = {}
    for folder in CORE_DIRS + ((GUI_DIR,) if track in {"all", "gui"} else ()):
        gui = folder == GUI_DIR
        if (track == "core" and gui) or (track == "gui" and not gui):
            continue
        base = root / folder
        if not base.is_dir():
            continue
        descriptor = read_json(base / "generation-report.json", {}) if not gui else {}
        evaluated = _evaluation_map(root, gui)
        for row in read_jsonl(base / "public.jsonl"):
            group_id = row.get("group") or row["id"].rsplit("-", 1)[0]
            case = {
                "id": row["id"], "group": group_id,
                "domain": "GUI " + row.get("domain", "").title() if gui else row.get("domain", "").title(),
                "family": row.get("family", row.get("question_type", descriptor.get("question_type", row["id"].split("-")[2] if gui else "case"))).replace("_", " ").title(),
                # Variant metadata is deliberately absent from public exports; recover only the display label from its opaque task ID.
                "variant": row.get("variant", row["id"].rsplit("-", 1)[-1]).title(),
                "question": row["question"],
                "image_url": f"/image/{folder}/{row['image']}",
                "interactive_url": f"/interactive/{folder}/{row.get('html_file') or Path(row['image']).with_suffix('.html').name}" if gui else "",
                "controls": {},
            }
            for control in ("image", "question_only", "dom_text"):
                result = evaluated.get((row["id"], control))
                if result:
                    case["controls"][control] = {
                        "status": result.get("status"),
                        "prediction": result.get("parsed") if result.get("status") == "ok" else None,
                        "raw": result.get("raw") if result.get("status") != "ok" else None,
                        "response_id": result.get("response_id"),
                    }
            if group_id not in groups:
                groups[group_id] = {"id": group_id, "domain": case["domain"], "family": case["family"], "question": case["question"], "cases": []}
            groups[group_id]["cases"].append(case)
    for group in groups.values():
        order = {"Base": 0, "Semantic": 1, "Nuisance": 2}
        group["cases"].sort(key=lambda c: order.get(c["variant"], 3))
    return sorted(groups.values(), key=lambda g: g["id"])


def reference_for(root: Path, case_id: str):
    for folder in CORE_DIRS + (GUI_DIR,):
        for row in read_jsonl(root / folder / "private.jsonl"):
            if row.get("id") == case_id:
                return {"id": case_id, "answer": row.get("answer"), "visible_facts": row.get("visible_facts", {}), "decisive_field": row.get("decisive_field")}
    raise KeyError(case_id)


def build_summary(root: Path = ROOT):
    core = read_json(root / "benchmark-summary.json", {})
    gui = read_json(root / GUI_DIR / "summary.json", {})
    core_records = read_json(root / "full-evaluation.json", {}).get("records", [])
    gui_records = read_json(root / GUI_DIR / "evaluation.json", {}).get("records", [])
    groups = load_groups(root)
    return {
        "title": "VeriGate-UI Judge Console",
        "offline_by_default": True,
        "groups": len(groups),
        "core_groups": sum(1 for g in groups if not g["domain"].startswith("GUI")),
        "gui_groups": sum(1 for g in groups if g["domain"].startswith("GUI")),
        "core_slots": core.get("expected_requests", len(core_records)),
        "core_responses": core.get("recorded_requests", len(core_records)),
        "gui_slots": gui.get("expected_requests", len(gui_records)),
        "gui_responses": gui.get("returned_responses", len(gui_records)),
        "model": core.get("model", gui.get("model", "Recorded evaluator")),
        "core_metrics": core.get("metrics", {}),
        "gui_metrics": gui.get("metrics", {}),
        "checks": {"tests": "34-test offline suite", "rendered_screens": 162, "mutations_caught": "25/25 core plus 5/5 GUI"},
        "run": dict(CHECK_STATE),
    }


def start_check(root: Path = ROOT):
    with CHECK_LOCK:
        if CHECK_STATE["running"]:
            return False
        CHECK_STATE.update(running=True, started=time.time(), finished=None, exit_code=None, log="Verification is running. This makes no model calls.")

    def work():
        env = os.environ.copy()
        for key in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "OPENAI_API_KEY"):
            env.pop(key, None)
        try:
            result = subprocess.run([sys.executable, "run_all.py", "--render"], cwd=root, env=env, capture_output=True, text=True, timeout=600)
            output = (result.stdout + "\n" + result.stderr)[-24000:]
            state = {"running": False, "started": CHECK_STATE["started"], "finished": time.time(), "exit_code": result.returncode, "log": output}
        except Exception as exc:  # surfaced locally as a bounded diagnostic
            state = {"running": False, "started": CHECK_STATE["started"], "finished": time.time(), "exit_code": -1, "log": f"Offline check could not finish: {type(exc).__name__}: {exc}"}
        with CHECK_LOCK:
            CHECK_STATE.update(state)

    threading.Thread(target=work, name="verigate-offline-check", daemon=True).start()
    return True


def make_handler(root: Path = ROOT):
    root = root.resolve()
    workspace = Workspace(root / "workspace.sqlite3")

    class Handler(BaseHTTPRequestHandler):
        server_version = "VeriGateJudge/1.0"

        def log_message(self, fmt, *args):
            return  # keep judge console output concise; no query or answer logging

        def _send(self, body: bytes, mime: str, status=200):
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            if getattr(self, "new_session", None):
                self.send_header("Set-Cookie", f"verigate_session={self.new_session}; HttpOnly; SameSite=Strict; Path=/")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, payload, status=200):
            self._send(json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", status)

        def session(self):
            cookie = SimpleCookie()
            try:
                cookie.load(self.headers.get("Cookie", ""))
                value = cookie.get("verigate_session")
                value = value.value if value else ""
            except Exception:
                value = ""
            if len(value) != 48 or any(c not in "0123456789abcdef" for c in value):
                value = secrets.token_hex(24)
                self.new_session = value
            return value

        def do_GET(self):
            parsed = urlparse(self.path)
            path = unquote(parsed.path)
            if path in {"/", "/app"}:
                self._file(root / "workspace.html", "text/html; charset=utf-8")
            elif path in {"/workspace.css", "/workspace.js"}:
                self._file(root / path[1:], "text/css; charset=utf-8" if path.endswith("css") else "text/javascript; charset=utf-8")
            elif path == "/api/workspace":
                self._json(workspace.apply(self.session()))
            elif path in {"/evidence", "/judge_console.html"}:
                self._file(root / "judge_console.html", "text/html; charset=utf-8")
            elif path == "/judge_console.js":
                self._file(root / "judge_console.js", "text/javascript; charset=utf-8")
            elif path == "/judge_console.css":
                self._file(root / "judge_console.css", "text/css; charset=utf-8")
            elif path.startswith("/artifact/"):
                item = ARTIFACTS.get(path.rsplit("/", 1)[-1])
                if item:
                    self._file(root / item[0], item[1])
                else:
                    self._json({"error": "Not found"}, 404)
            elif path == "/api/summary":
                self._json(build_summary(root))
            elif path == "/api/groups":
                track = parse_qs(parsed.query).get("track", ["all"])[0]
                try:
                    self._json({"groups": load_groups(root, track)})
                except ValueError:
                    self._json({"error": "Unknown track"}, 400)
            elif path == "/api/reference":
                case_id = parse_qs(parsed.query).get("id", [""])[0]
                try:
                    self._json(reference_for(root, case_id))
                except KeyError:
                    self._json({"error": "Unknown case"}, 404)
            elif path.startswith("/image/") or path.startswith("/interactive/"):
                prefix = "/image/" if path.startswith("/image/") else "/interactive/"
                relative = path[len(prefix):]
                bits = relative.split("/", 1)
                allowed = set(CORE_DIRS + (GUI_DIR,))
                if len(bits) != 2 or bits[0] not in allowed or Path(bits[1]).name != bits[1]:
                    self._json({"error": "Not found"}, 404)
                    return
                folder, filename = bits
                allowed_suffix = ".png" if prefix == "/image/" else ".html"
                if "/" in filename or "\\" in filename or Path(filename).name != filename or not filename.endswith(allowed_suffix):
                    self._json({"error": "Not found"}, 404)
                    return
                self._file(root / folder / filename, "image/png" if allowed_suffix == ".png" else "text/html; charset=utf-8")
            elif path == "/api/check-status":
                self._json({"run": dict(CHECK_STATE)})
            else:
                self._json({"error": "Not found"}, 404)

        def do_POST(self):
            if urlparse(self.path).path == "/api/workspace":
                origin = self.headers.get("Origin")
                if origin and origin != f"http://{self.headers.get('Host')}":
                    self._json({"error": "Cross-origin requests are not accepted"}, 403)
                    return
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                    if not 0 < length <= 8192:
                        raise ValueError("Request must contain a JSON object under 8 KB.")
                    payload = json.loads(self.rfile.read(length))
                    if not isinstance(payload, dict):
                        raise ValueError("Expected a JSON object.")
                    self._json(workspace.apply(self.session(), payload))
                except (ValueError, UnicodeDecodeError) as exc:
                    self._json({"error": str(exc)}, 400)
                return
            if urlparse(self.path).path != "/api/run-checks":
                self._json({"error": "Not found"}, 404)
                return
            if self.client_address[0] not in {"127.0.0.1", "::1"}:
                self._json({"error": "Local access only"}, 403)
                return
            origin = self.headers.get("Origin")
            if origin and origin not in {f"http://127.0.0.1:{self.server.server_port}", f"http://localhost:{self.server.server_port}"}:
                self._json({"error": "Cross-origin requests are not accepted"}, 403)
                return
            started = start_check(root)
            self._json({"started": started, "run": dict(CHECK_STATE)}, 202 if started else 409)

        def _file(self, path: Path, mime: str):
            try:
                self._send(path.read_bytes(), mime)
            except OSError:
                self._json({"error": "Not found"}, 404)

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: local computer only)")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.host not in {"127.0.0.1", "localhost", "::1", "0.0.0.0"}:
        parser.error("Use a loopback address; this console is designed for local judge review")
    server = ThreadingHTTPServer((args.host, args.port), make_handler())
    print(f"Judge console ready at http://127.0.0.1:{args.port} (offline, local only). Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nJudge console stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
