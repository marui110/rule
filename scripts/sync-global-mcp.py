#!/usr/bin/env python3
"""Sync MCP servers from canonical config to Grok Build and Claude Desktop.

本机 agent：Grok Build / Claude Desktop。
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

HOME = Path(os.environ.get("HOME", str(Path.home())))
RULE_REPO = Path(__file__).resolve().parent.parent
CANONICAL_PATH = RULE_REPO / "mcp" / "canonical.json"
SECRETS_PATH = RULE_REPO / "mcp" / "secrets.local.json"

APP_SUPPORT = HOME / "Library" / "Application Support"
GROK_BUILD_MCP = HOME / ".cursor" / "mcp.json"
CLAUDE_CONFIGS = (
    APP_SUPPORT / "Claude" / "claude_desktop_config.json",
    APP_SUPPORT / "Claude-3p" / "claude_desktop_config.json",
)

IMPORT_SOURCES = {
    "grok-build": GROK_BUILD_MCP,
}


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
    except PermissionError:
        owner = path.owner() if path.exists() else "?"
        raise SystemExit(
            f"error: 无权写入 {path}（owner={owner}）。\n"
            f"  修复：sudo chown \"$(whoami)\" \"{path}\""
        )


def claude_config_targets() -> list[Path]:
    """返回已存在的 Claude Desktop 配置；都不存在时创建标准路径。"""
    existing = [path for path in CLAUDE_CONFIGS if path.parent.is_dir()]
    if existing:
        return existing
    standard = CLAUDE_CONFIGS[0]
    standard.parent.mkdir(parents=True, exist_ok=True)
    return [standard]


def normalize_server(name: str, server: dict[str, Any]) -> dict[str, Any]:
    if server.get("url") and not server.get("command"):
        normalized: dict[str, Any] = {
            "transport": "http",
            "url": server["url"],
        }
        if server.get("headers"):
            normalized["headers"] = server["headers"]
        if server.get("env"):
            normalized["env"] = server["env"]
        if "disabled" in server:
            normalized["disabled"] = server["disabled"]
        if "timeout" in server:
            normalized["timeout"] = server["timeout"]
        return normalized

    command = server.get("command")
    args = server.get("args") or []
    if command == "npx" and len(args) >= 2 and args[0] == "mcp-remote":
        normalized = {
            "transport": "http",
            "url": args[1],
        }
        if server.get("env"):
            normalized["env"] = server["env"]
        return normalized

    if command:
        normalized = {
            "transport": "stdio",
            "command": command,
            "args": args,
        }
        if server.get("env"):
            normalized["env"] = server["env"]
        if "disabled" in server:
            normalized["disabled"] = server["disabled"]
        if "timeout" in server:
            normalized["timeout"] = server["timeout"]
        return normalized

    raise ValueError(f"Unsupported MCP server shape for '{name}': {server}")


def normalize_document(data: dict[str, Any]) -> dict[str, Any]:
    servers = data.get("mcpServers") or {}
    normalized_servers = {
        name: normalize_server(name, server)
        for name, server in servers.items()
    }
    return {
        "version": data.get("version", 1),
        "options": data.get("options", {}),
        "mcpServers": normalized_servers,
    }


def import_sources() -> dict[str, Any]:
    canonical = load_json(CANONICAL_PATH)
    if not canonical:
        canonical = {"version": 1, "options": {}, "mcpServers": {}}

    existing = dict(canonical.get("mcpServers", {}))
    imported = 0
    for label, path in IMPORT_SOURCES.items():
        if not path.exists():
            print(f"import: skip {label} (missing {path})")
            continue
        payload = load_json(path)
        servers = payload.get("mcpServers") or {}
        if not servers:
            print(f"import: skip {label} (empty mcpServers)")
            continue
        normalized = normalize_document({"mcpServers": servers})["mcpServers"]
        new = {name: server for name, server in normalized.items() if name not in existing}
        if new:
            existing.update(new)
            imported += len(new)
            print(f"import: added {len(new)} server(s) from {label}: {', '.join(new)}")
        else:
            print(f"import: no new servers from {label}")

    canonical["mcpServers"] = existing
    if imported == 0:
        print("import: no new servers found (canonical already authoritative)")
    save_json(CANONICAL_PATH, canonical)
    return canonical


def to_grok_build(server: dict[str, Any]) -> dict[str, Any]:
    if server["transport"] == "http":
        payload: dict[str, Any] = {"url": server["url"]}
    else:
        payload = {
            "command": server["command"],
            "args": server.get("args", []),
        }
    if server.get("env"):
        payload["env"] = server["env"]
    if "disabled" in server:
        payload["disabled"] = server["disabled"]
    if "timeout" in server:
        payload["timeout"] = server["timeout"]
    return payload


def to_claude_desktop(server: dict[str, Any]) -> dict[str, Any]:
    """Claude Desktop：stdio 用 command/args，HTTP 用 url/headers。"""
    if server["transport"] == "http":
        payload: dict[str, Any] = {"url": server["url"]}
        if server.get("headers"):
            payload["headers"] = server["headers"]
    else:
        payload = {
            "command": server["command"],
            "args": server.get("args", []),
        }
    if server.get("env"):
        payload["env"] = server["env"]
    if "disabled" in server:
        payload["disabled"] = server["disabled"]
    if "timeout" in server:
        payload["timeout"] = server["timeout"]
    return payload


def deploy_grok_build(servers: dict[str, Any], options: dict[str, Any], version: int) -> None:
    payload = {
        "version": version,
        "options": options,
        "mcpServers": {
            name: to_grok_build(server)
            for name, server in servers.items()
        }
    }
    save_json(GROK_BUILD_MCP, payload)
    print(f"deploy: grok-build -> {GROK_BUILD_MCP} ({len(payload['mcpServers'])} server(s))")


def deploy_claude_desktop(servers: dict[str, Any]) -> None:
    """合并写入 Claude Desktop 配置，保留用户已有项与顶层其它键。"""
    for config_path in claude_config_targets():
        existing = load_json(config_path) if config_path.exists() else {}
        current = dict(existing.get("mcpServers") or {})

        for name, server in servers.items():
            current[name] = to_claude_desktop(server)

        payload = {k: v for k, v in existing.items() if k != "mcpServers"}
        payload["mcpServers"] = current
        save_json(config_path, payload)
        print(
            f"deploy: claude-desktop -> {config_path} "
            f"({len(servers)} managed; {len(current)} total)"
        )


def apply_secrets(servers: dict[str, Any]) -> dict[str, Any]:
    secrets = load_json(SECRETS_PATH)
    if not secrets:
        return servers
    merged = {}
    for name, server in servers.items():
        extra = secrets.get(name) if isinstance(secrets, dict) else None
        if extra and isinstance(extra, dict):
            server = dict(server)
            env = dict(server.get("env", {}))
            env.update(extra)
            server["env"] = env
        merged[name] = server
    return merged


def deploy_all(canonical: dict[str, Any]) -> None:
    servers = canonical.get("mcpServers") or {}
    options = canonical.get("options") or {}
    version = canonical.get("version", 1)
    if not servers:
        print("deploy: no servers in canonical config")
        return

    servers = apply_secrets(servers)
    failures = 0
    for label, deploy in (
        ("grok-build", lambda: deploy_grok_build(servers, options, version)),
        ("claude-desktop", lambda: deploy_claude_desktop(servers)),
    ):
        try:
            deploy()
        except SystemExit as exc:            # 单个目标失败不阻断其他目标
            failures += 1
            print(str(exc) or f"error: deploy {label} failed", file=sys.stderr)
    print("note: 各 Agent 的 OAuth 类 MCP（如 Vercel）需在 app 内单独登录一次")
    if failures:
        print(f"warning: {failures} target(s) skipped", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--import",
        dest="do_import",
        action="store_true",
        help="Merge MCP servers from Grok Build into mcp/canonical.json before deploy",
    )
    args = parser.parse_args()

    if args.do_import:
        canonical = import_sources()
    else:
        canonical = load_json(CANONICAL_PATH)
        if not canonical.get("mcpServers"):
            print(f"warning: {CANONICAL_PATH} is empty; run with --import first", file=sys.stderr)

    deploy_all(canonical)
    print(f"Done. Canonical MCP config: {CANONICAL_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
