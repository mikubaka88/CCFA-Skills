#!/usr/bin/env python3
"""Export a lean local marketplace from the committed Git tree (Python 3.10+)."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from release_support import is_paper_pdf, no_links, public_path, read_json


RECEIPT = ".ccfa-marketplace-files.json"


def local_manifest(data: bytes) -> bytes:
    """The Windows python3 app alias may not launch an installed interpreter."""
    if sys.platform != "win32":
        return data
    # Use the portable name only when it resolves to the interpreter that ran
    # this export. Never put an account path or a shell in the generated plugin.
    command = shutil.which("python.exe")
    if not command or Path(command).resolve() != Path(sys.executable).resolve():
        return data
    manifest = json.loads(data)
    server = manifest.get("mcpServers", {}).get("ccfa-research", {})
    if server.get("command") != "python3" or server.get("args") != ["-I", "-B", "-S", "tools/codex_preflight.py"]:
        return data
    server["command"] = "python"
    return (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def write_market(root: Path, stage: Path) -> None:
    # git archive can fetch excluded PDFs from partial clones. Filter the tree
    # first and read only selected blobs. Local edits and .git stay outside.
    tree = subprocess.check_output(["git", "ls-tree", "-rz", "HEAD"], cwd=root)
    hashes = {}
    with subprocess.Popen(["git", "cat-file", "--batch"], cwd=root, env=dict(os.environ, GIT_NO_LAZY_FETCH="1"),
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as git:
        for row in tree.rstrip(b"\0").split(b"\0"):
            info, raw = row.split(b"\t", 1)
            name = raw.decode("utf-8")
            if not public_path(name) or is_paper_pdf(name):
                continue
            mode, kind, oid = info.split()
            if kind != b"blob" or mode not in (b"100644", b"100755"):
                raise ValueError(f"Unexpected Git entry: {name}")
            git.stdin.write(oid + b"\n")
            git.stdin.flush()
            header = git.stdout.readline().split()
            if len(header) != 3 or header[:2] != [oid, b"blob"]:
                raise ValueError(f"Cannot read Git object for {name}")
            data = git.stdout.read(int(header[2]))
            if git.stdout.read(1) != b"\n":
                raise ValueError(f"Incomplete Git object for {name}")
            if name == ".codex-plugin/plugin.json":
                data = local_manifest(data)
            path = stage / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(data)
            if mode == b"100755":
                path.chmod(0o755)
            hashes[name] = hashlib.sha256(data).hexdigest()
    manifests = {".agents/plugins/marketplace.json", ".codex-plugin/plugin.json"}
    if git.returncode or not manifests.issubset(hashes):
        raise ValueError("Incomplete Codex marketplace")
    (stage / RECEIPT).write_text(json.dumps(hashes, sort_keys=True), encoding="utf-8")


def verify_export(target: Path) -> None:
    # Reject user edits or unrelated files before replacing a generated tree.
    receipt = no_links(target / RECEIPT)
    if not receipt.is_file():
        raise ValueError(f"Unmanaged marketplace directory: {target}")
    expected = read_json(receipt)
    for path in target.rglob("*"):
        no_links(path)
        if path.is_dir() or path == receipt:
            continue
        name = path.relative_to(target).as_posix()
        if not path.is_file() or expected.pop(name, None) != hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError(f"Unexpected or modified local marketplace file: {name}")
    if expected:
        raise ValueError(f"Missing generated marketplace file: {next(iter(expected))}")


def export(root: Path) -> Path:
    root = root.resolve()
    if not (root / ".git").exists():
        raise ValueError("Run from the CCFA Git checkout")
    work = no_links(root / "ccfa-workfiles")
    work.mkdir(exist_ok=True)
    target = no_links(work / "codex-marketplace")
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        stage = Path(tmp) / "market"
        write_market(root, stage)
        if target.exists():
            verify_export(target)
            old = Path(tmp) / "old"
            target.rename(old)
            try:
                stage.rename(target)
            except OSError:
                old.rename(target)
                raise
        else:
            stage.rename(target)
    return target


if __name__ == "__main__":
    print(export(Path(__file__).resolve().parents[1]))
