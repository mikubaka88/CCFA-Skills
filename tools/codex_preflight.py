"""Local, read-only MCP entry point for Codex. No prompt or path arguments."""

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
PREFLIGHT = ("ccf-humanization", "ccf-common")
# Codex can omit skill descriptions and truncate deferred tool summaries.
INSTRUCTIONS = (
    "Use CCFA for CS research (选题、文献、实验、算力排程、科研协作、换模型接续研究、autoresearch、图表、海报、demo 视频、审稿、投稿、rebuttal). "
    "论文写作、摘要起草、润色压缩即使只改一句也用 ccf-paper-writer。"
    "First read ccf-humanization/SKILL.md → ccf-common/SKILL.md → "
    "ccf-common/references/routing.md → matching specialist SKILL.md. Respect opt-outs."
)
TOOL = {
    "name": "read_preflight",
    "description": (
        "Read the two CCFA preflight skills in order. Then read "
        "ccf-common/references/routing.md and the selected specialist SKILL.md."
    ),
    "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    "annotations": {"readOnlyHint": True, "openWorldHint": False},
}


def error(code, message):
    return {"error": {"code": code, "message": message}}


def dispatch(method, params):
    if not isinstance(params, dict):
        return error(-32602, "Expected an object")
    if method == "initialize":
        version = params.get("protocolVersion")
        if version not in ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"):
            version = "2025-11-25"
        return {"result": {
            "protocolVersion": version,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "ccfa-research", "version": "1.0.0"},
            "instructions": INSTRUCTIONS,
        }}
    if method == "ping":
        return {"result": {}}
    if method == "tools/list":
        return {"result": {"tools": [TOOL]}}
    if method != "tools/call":
        return error(-32601, "Method not found")
    if params.get("name") != TOOL["name"] or params.get("arguments", {}) != {}:
        return error(-32602, "Expected read_preflight with no arguments")
    try:
        content = [{"type": "text", "text": (ROOT / name / "SKILL.md").read_text(encoding="utf-8")}
                   for name in PREFLIGHT]
    except (OSError, UnicodeError):
        return {"result": {"isError": True, "content": [
            {"type": "text", "text": "CCFA preflight files are unreadable. Check the plugin installation."}
        ]}}
    return {"result": {"content": content}}


def main():
    for line in sys.stdin.buffer:
        try:
            request = json.loads(line)
        except (ValueError, RecursionError):
            response = error(-32700, "Parse error")
            request = {}
        else:
            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
                response = error(-32600, "Invalid request")
                request = {}
            elif "id" not in request:
                continue  # Notifications do not receive responses.
            else:
                response = dispatch(request.get("method"), request.get("params", {}))
        print(json.dumps({"jsonrpc": "2.0", "id": request.get("id"), **response}), flush=True)


if __name__ == "__main__":
    main()
