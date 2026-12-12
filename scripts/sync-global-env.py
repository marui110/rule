#!/usr/bin/env python3
"""Sync Python/Node toolchain env to the agents installed on this machine.

落地位置：
  - Grok Build          ~/Library/Application Support/Cursor/User/settings.json（终端 PATH + python/node）
  - 登录 shell      ~/.zprofile（终端会话的 PATH）
  - Claude Desktop  ~/Library/Application Support/Claude/claude_desktop_config.json（MCP server 的 env.PATH）
  - Claude Code     ~/.claude/settings.json（env.PATH）

Claude Desktop 是 GUI 应用，不读取 ~/.zprofile；
因此本脚本把 PATH 直接写入 Claude 配置与 ~/.claude/settings.json。
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

HOME = Path.home()
RULE_REPO = Path(__file__).resolve().parent.parent
CANONICAL_PATH = RULE_REPO / "env" / "canonical.json"

GROK_BUILD_SETTINGS = HOME / "Library/Application Support/Cursor/User/settings.json"
ZPROFILE = HOME / ".zprofile"
APP_SUPPORT = HOME / "Library" / "Application Support"
CLAUDE_CONFIGS = (
    APP_SUPPORT / "Claude" / "claude_desktop_config.json",
    APP_SUPPORT / "Claude-3p" / "claude_desktop_config.json",
)
CLAUDE_CODE_SETTINGS = HOME / ".claude" / "settings.json"


def strip_jsonc(text: str) -> str:
    without_block = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    lines: list[str] = []
    for line in without_block.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("//"):
            continue
        if "//" in line:
            in_string = False
            escaped = False
            cut = len(line)
            for index, char in enumerate(line):
                if escaped:
                    escaped = False
                    continue
                if char == "\\":
                    escaped = True
                    continue
                if char == '"':
                    in_string = not in_string
                    continue
                if not in_string and char == "/" and index + 1 < len(line) and line[index + 1] == "/":
                    cut = index
                    break
            line = line[:cut].rstrip()
        lines.append(line)
    cleaned = "\n".join(lines)
    cleaned = re.sub(r",(\s*[}\]])", r"\1", cleaned)
    return cleaned


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return json.loads(strip_jsonc(text))


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def deploy_grok_build_settings(canonical: dict[str, Any]) -> None:
    settings = load_json(GROK_BUILD_SETTINGS)
    settings["terminal.integrated.env.osx"] = dict(canonical["terminalEnvOsx"])
    settings.update(canonical["grokBuildKeys"])
    save_json(GROK_BUILD_SETTINGS, settings)
    print(f"deploy: grok-build -> {GROK_BUILD_SETTINGS} (terminal PATH + toolchain keys)")


def deploy_zprofile(canonical: dict[str, Any]) -> None:
    marker_start = "# >>> agent-standards PATH >>>"
    marker_end = "# <<< agent-standards PATH <<<"
    block = (
        f"{marker_start}\n"
        f'export PATH="{canonical["path"]}"\n'
        f"{marker_end}"
    )
    text = ZPROFILE.read_text(encoding="utf-8") if ZPROFILE.exists() else ""

    # Drop the previous managed block (marker-wrapped or legacy comment+export).
    if marker_start in text:
        pattern = re.compile(
            re.escape(marker_start) + r".*?" + re.escape(marker_end), re.S
        )
        text = pattern.sub("", text)
    else:
        legacy = re.compile(
            r"^# Unified agent toolchain PATH.*$\n^export PATH=.*$\n?", re.M
        )
        text = legacy.sub("", text)

    text = text.rstrip()
    text = f"{text}\n\n{block}\n" if text else f"{block}\n"
    ZPROFILE.write_text(text, encoding="utf-8")
    print(f"deploy: login shell -> {ZPROFILE} (终端会话的 PATH)")


def deploy_claude_env(canonical: dict[str, Any]) -> None:
    """把 PATH 写进 Claude Desktop 的 MCP server env 与 Claude Code 设置。"""
    path = canonical["path"]
    targets = [p for p in CLAUDE_CONFIGS if p.parent.is_dir()]
    if not targets:
        standard = CLAUDE_CONFIGS[0]
        standard.parent.mkdir(parents=True, exist_ok=True)
        targets = [standard]

    for config_path in targets:
        data = load_json(config_path)
        servers = data.get("mcpServers") or {}
        for server in servers.values():
            if isinstance(server, dict) and server.get("command"):
                env = dict(server.get("env") or {})
                env["PATH"] = path
                server["env"] = env
        save_json(config_path, data)
        print(f"deploy: claude-desktop env -> {config_path} ({len(servers)} server(s))")

    settings = load_json(CLAUDE_CODE_SETTINGS)
    env = dict(settings.get("env") or {})
    env["PATH"] = path
    settings["env"] = env
    save_json(CLAUDE_CODE_SETTINGS, settings)
    print(f"deploy: claude-code env -> {CLAUDE_CODE_SETTINGS}")


def verify(canonical: dict[str, Any]) -> None:
    py = Path(canonical["python"]["interpreter"])
    node = Path(canonical["node"]["binary"])
    uv = Path((canonical.get("uv") or {}).get("binary", "/opt/homebrew/bin/uv"))
    missing = [str(p) for p in (py, node) if not p.exists()]
    if missing:
        raise SystemExit(f"error: missing toolchain binaries: {', '.join(missing)}")
    if not uv.exists():
        print(f"warning: Homebrew uv not found at {uv}", file=sys.stderr)


def main() -> int:
    canonical = load_json(CANONICAL_PATH)
    if not canonical.get("path"):
        print(f"error: invalid canonical env config: {CANONICAL_PATH}", file=sys.stderr)
        return 1

    verify(canonical)

    deploy_grok_build_settings(canonical)
    deploy_zprofile(canonical)
    deploy_claude_env(canonical)

    print("Done.")
    print(f"  python : {canonical['python']['interpreter']}")
    print(f"  node   : {canonical['node']['binary']}")
    print(f"  canonical: {CANONICAL_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
