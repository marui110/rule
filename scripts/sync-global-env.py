#!/usr/bin/env python3
"""Sync Python/Node toolchain env to the agents installed on this machine.

落地位置：
  - Cursor      ~/Library/Application Support/Cursor/User/settings.json（终端 PATH + python/node）
  - 登录 shell  ~/.zprofile（GUI 应用 Cursor / WorkBuddy / DeepSeek Harness 从登录 shell 继承 PATH）

WorkBuddy 与 DeepSeek Harness 没有可脚本化的 toolchain 配置文件，
统一依赖登录 shell 的 PATH（GUI 从 launchd 继承，重启应用后生效）。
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

CURSOR_SETTINGS = HOME / "Library/Application Support/Cursor/User/settings.json"
ZPROFILE = HOME / ".zprofile"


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


def deploy_cursor_settings(canonical: dict[str, Any]) -> None:
    settings = load_json(CURSOR_SETTINGS)
    settings["terminal.integrated.env.osx"] = dict(canonical["terminalEnvOsx"])
    settings.update(canonical["cursorKeys"])
    save_json(CURSOR_SETTINGS, settings)
    print(f"deploy: cursor -> {CURSOR_SETTINGS} (terminal PATH + toolchain keys)")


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
    print(f"deploy: login shell -> {ZPROFILE} (WorkBuddy / DeepSeek Harness 继承此 PATH)")


def verify(canonical: dict[str, Any]) -> None:
    py = Path(canonical["python"]["interpreter"])
    node = Path(canonical["node"]["binary"])
    missing = [str(p) for p in (py, node) if not p.exists()]
    if missing:
        raise SystemExit(f"error: missing toolchain binaries: {', '.join(missing)}")


def main() -> int:
    canonical = load_json(CANONICAL_PATH)
    if not canonical.get("path"):
        print(f"error: invalid canonical env config: {CANONICAL_PATH}", file=sys.stderr)
        return 1

    verify(canonical)

    deploy_cursor_settings(canonical)
    deploy_zprofile(canonical)

    print("Done.")
    print(f"  python : {canonical['python']['interpreter']}")
    print(f"  node   : {canonical['node']['binary']}")
    print(f"  canonical: {CANONICAL_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
