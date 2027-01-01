#!/usr/bin/env python3
"""Test Codex CLI marketplace discovery, routing hints and skill injection without a model.

Run with Python 3.10+, codex and the skills CLI on PATH. The local HTTP
fixture checks actual prompt assembly, without evaluating model outputs.
"""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import unittest
from unittest.mock import patch
import zipfile

from build_release import build
from codex_preflight import INSTRUCTIONS
from export_codex_marketplace import export
from install_release import install


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = "ccfa-skills@ccfa"
PREFIX = "ccfa-skills:"


class Responses(BaseHTTPRequestHandler):
    """Collect one local Responses request per invocation and end the turn."""

    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path != "/responses":
            self.send_error(404)
            return
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(request)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        self.wfile.write(b'data: {"type":"response.completed","response":{"id":"resp_test",'
                         b'"status":"completed","output":[]}}\n\n')


def list_skills(options):
    with subprocess.Popen(["codex", "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          **options) as server:
        timer = threading.Timer(30, server.kill)
        timer.start()
        try:
            def rpc(number, method, params):
                message = {"id": number, "method": method, "params": params}
                print(json.dumps(message), file=server.stdin, flush=True)
                for line in server.stdout:
                    reply = json.loads(line)
                    if reply.get("id") == number:
                        if "error" in reply:
                            raise RuntimeError(reply["error"])
                        return reply["result"]
                raise RuntimeError(f"Codex app-server stopped during {method}")

            rpc(1, "initialize", {"clientInfo": {"name": "ccfa-test", "version": "1"}})
            params = {"cwds": [str(options["cwd"])], "forceReload": True}
            return rpc(2, "skills/list", params)["data"][0]
        finally:
            timer.cancel()
            server.kill()


class NativeCodexTests(unittest.TestCase):
    def codex(self, *args):
        result = subprocess.run(["codex", *args], capture_output=True, timeout=45, **self.options)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def injected(self, prompt):
        self.server.requests.clear()
        self.codex("exec", "--ephemeral", "--skip-git-repo-check", "-s", "read-only",
                   "-c", 'model_provider="fixture"', "-m", "gpt-5.4", prompt)
        self.assertEqual(len(self.server.requests), 1)
        texts = [part["text"] for item in self.server.requests[0]["input"] if item.get("role") == "user"
                 for part in item["content"] if part.get("type") == "input_text"]
        matched = [name for name, body in self.bodies.items()
                   for text in texts if body in text.replace("\r\n", "\n")]
        self.assertEqual(len(matched), len(set(matched)), "duplicate skill injection")
        return set(matched)

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="ccfa-native-")
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        home, source = base / "home", base / "marketplace"
        home.mkdir()
        self.home, self.source = home, source
        env = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT", "PATHEXT") if key in os.environ}
        # No inherited keys, account, config or user skills. Only loopback bypasses the dead proxy.
        env.update(HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(home / ".codex"),
                   HTTP_PROXY="http://127.0.0.1:1", HTTPS_PROXY="http://127.0.0.1:1",
                   NO_PROXY="127.0.0.1", DISABLE_TELEMETRY="1", CI="true")
        self.options = dict(env=env, cwd=base, text=True, encoding="utf-8")
        self.server = HTTPServer(("127.0.0.1", 0), Responses)
        self.server.requests = []
        self.addCleanup(self.server.server_close)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.shutdown)
        config = home / ".codex/config.toml"
        config.parent.mkdir()
        config.write_text('[model_providers.fixture]\nname="fixture"\nwire_api="responses"\n'
                          f'base_url="http://127.0.0.1:{self.server.server_port}"\n', encoding="utf-8")

        # Stage the real manifests and skill entries without copying .git or large paper assets.
        files = [ROOT / ".agents/plugins/marketplace.json", ROOT / ".codex-plugin/plugin.json",
                 ROOT / "tools/codex_preflight.py", ROOT / "ccf-common/references/routing.md",
                 *ROOT.glob("ccf-*/SKILL.md"), *ROOT.glob("ccf-*/agents/openai.yaml")]
        for path in files:
            target = source / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
        self.bodies = {path.parent.name: path.read_text(encoding="utf-8").strip()
                       for path in source.glob("ccf-*/SKILL.md")}
        self.assertEqual(len(self.bodies), 18)

    def check_prompts(self, prefix, root=None):
        listing = list_skills(self.options)
        self.assertFalse(listing["errors"])
        skills = [s for s in listing["skills"] if s["name"].startswith(("ccf-", PREFIX))]
        self.assertCountEqual([s["name"] for s in skills], [prefix + n for n in self.bodies])
        for skill in skills:
            name = skill["name"].removeprefix(prefix)
            self.assertTrue(skill["enabled"], name)
            path = Path(skill["path"]).resolve()
            self.assertTrue(path.is_relative_to(self.home), path)
            if root:
                self.assertEqual(path, root / name / "SKILL.md")
            with self.subTest(explicit=name):
                self.assertEqual(self.injected("$" + skill["name"]), {name})
            with self.subTest(default_prompt=name):
                prompt = skill["interface"]["defaultPrompt"]
                self.assertTrue(prompt)
                self.assertEqual(self.injected(prompt), {name, "ccf-common", "ccf-humanization"})

    def check_routing(self, cache):
        # A plain prompt must see the guide even when descriptions are omitted.
        # The fixture cannot select a skill. Model behavior is tested separately.
        self.assertEqual(self.injected("帮我把论文摘要压缩成一句英文。"), set())
        request = self.server.requests[0]
        # Direct tool namespaces and deferred tool summaries live in different fields.
        visible = json.dumps([request["input"], request.get("tools")], ensure_ascii=False)
        self.assertIn(INSTRUCTIONS, visible)
        self.assertIn("ccf-paper-writer", INSTRUCTIONS)
        self.assertIn("换模型接续研究", INSTRUCTIONS)
        self.assertIn("autoresearch", INSTRUCTIONS)
        self.assertIn("ccf-humanization/SKILL.md → ccf-common/SKILL.md → "
                      "ccf-common/references/routing.md → matching specialist SKILL.md", INSTRUCTIONS)
        self.assertTrue((cache / "ccf-common/references/routing.md").is_file())

        # Exercise the installed command, including its working directory.
        manifest = json.loads((cache / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        server = manifest["mcpServers"]["ccfa-research"]
        self.assertEqual(server["cwd"], ".")
        call = {"name": "read_preflight", "arguments": {}}
        messages = [
            {"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"method": "notifications/initialized"},
            {"id": 2, "method": "tools/list"},
            {"id": 3, "method": "tools/call", "params": call},
            {"id": 4, "method": "tools/call", "params": {**call, "arguments": {"path": "other"}}},
            {"id": 5, "method": "tools/call", "params": {"name": "unknown"}},
            {"id": 6, "method": "ping"},
        ]
        data = "".join(json.dumps({"jsonrpc": "2.0", **m}) + "\n" for m in messages)
        result = subprocess.run([server["command"], *server["args"]], input=data, cwd=cache,
                                env=self.options["env"], capture_output=True, text=True,
                                encoding="utf-8", check=True, timeout=10)
        replies = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertEqual([r["id"] for r in replies], [1, 2, 3, 4, 5, 6])
        self.assertEqual(replies[0]["result"]["instructions"], INSTRUCTIONS)
        (tool,) = replies[1]["result"]["tools"]
        self.assertEqual(tool["name"], call["name"])
        self.assertTrue(tool["annotations"]["readOnlyHint"])
        self.assertEqual([part["text"].strip() for part in replies[2]["result"]["content"]],
                         [self.bodies["ccf-humanization"], self.bodies["ccf-common"]])
        self.assertEqual([r["error"]["code"] for r in replies[3:5]], [-32602, -32602])
        self.assertEqual(replies[5]["result"], {})

    def test_native_plugin(self):
        # Export must see the same temporary Git repository as the fixture
        # commands, even when the caller is building from an alternate index.
        fixture_env = patch.dict(os.environ, self.options["env"], clear=True)
        fixture_env.start()
        self.addCleanup(fixture_env.stop)

        def git(*args):
            subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "user.name=Fixture", "-c", "user.email=test@example.org",
                            *args], cwd=self.source, env=self.options["env"], check=True,
                           capture_output=True, timeout=30)

        for path in ("LICENSE", "ccf-latex-templates/test.tex", "assets/visual-showcase/test.svg",
                     "ccf-paper-writer/references/exemplars/papers/test.pdf"):
            target = self.source / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("fixture", encoding="utf-8")
        git("init")
        git("add", ".")
        git("commit", "-m", "Initial skills")
        (self.source / "ccf-common/.env").write_text("private", encoding="utf-8")
        market = export(self.source)
        self.codex("plugin", "marketplace", "add", str(market))
        installed = json.loads(self.codex("plugin", "add", PLUGIN, "--json"))
        cache = Path(installed["installedPath"]).resolve()
        self.check_routing(cache)
        self.check_prompts(PREFIX, cache)
        self.assertTrue((cache / "ccf-latex-templates/test.tex").is_file())
        self.assertTrue((cache / "assets/visual-showcase/test.svg").is_file())
        for path in (".git", "ccf-common/.env", "ccf-paper-writer/references/exemplars/papers/test.pdf"):
            self.assertFalse((cache / path).exists(), path)
        # A new commit can keep the plugin version. Reinstall must refresh the cache.
        marker = Path("ccf-common/SKILL.md")
        with (self.source / marker).open("a", encoding="utf-8", newline="\n") as stream:
            stream.write("\nLocal update marker\n")
        git("commit", "-am", "Refresh skills")
        self.assertEqual(export(self.source), market)
        self.codex("plugin", "add", PLUGIN)
        self.assertEqual((cache / marker).read_bytes(), (self.source / marker).read_bytes())
        extra = market / "notes.txt"
        extra.write_text("private", encoding="utf-8")
        with self.assertRaises(ValueError):
            export(self.source)
        self.assertEqual(extra.read_text(encoding="utf-8"), "private")

    def test_manual_install(self):
        target = self.home / ".codex/skills"
        for name in self.bodies:
            shutil.copytree(self.source / name, target / name)
        self.check_prompts("", target)

    def test_lean_release(self):
        # Exercise the actual tracked release inventory, including agents/openai.yaml.
        out = self.home / "packages"
        report = next(r for r in build(ROOT, out) if r["profile"] == "lean")
        package = out / report["file"]
        with zipfile.ZipFile(package) as archive:
            archive.extractall(out)
        target = self.home / ".codex/skills"
        install(out / package.stem, target)
        self.check_prompts("", target)

    def test_skills_cli(self):
        # Use the preinstalled npm binary with a local source, no registry or Git checkout.
        # Windows npm creates skills.cmd. CreateProcess does not expand PATHEXT for bare names.
        cli = shutil.which("skills", path=self.options["env"]["PATH"])
        self.assertIsNotNone(cli, "install the skills CLI in the test environment")
        result = subprocess.run([cli, "add", str(self.source), "--global", "--agent", "codex",
                                 "--skill", "*", "--yes", "--copy"],
                                capture_output=True, timeout=60, **self.options)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        if os.name == "nt":
            # A simulated USERPROFILE does not change the Win32 account profile.
            # Exercise discovery from the isolated installation's own workspace,
            # and verify the exact path to rule out a personal installation.
            self.options["cwd"] = self.home
            self.check_prompts("", self.home / ".agents/skills")
        else:
            self.check_prompts("")


if __name__ == "__main__":
    unittest.main(verbosity=2)
