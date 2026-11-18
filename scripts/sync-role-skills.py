#!/usr/bin/env python3
"""按角色精选子集，把 skill 仓链到 ~/.agents/skills，并桥接到 Cursor / WorkBuddy。

默认 dry-run。不会把 skill/global 全量装进运行时。

用法：
  python3 sync-role-skills.py
  python3 sync-role-skills.py --roles shared,dev,test
  python3 sync-role-skills.py --apply
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path

HOME = Path.home()
SKILL_ROOT = Path(os.environ.get("SKILL_ROOT", "/Users/rui/Documents/我的代码/skill"))
RULE_ROOT = Path(os.environ.get("RULE_ROOT", "/Users/rui/Documents/我的代码/rule"))
MANIFEST = SKILL_ROOT / "roles" / "ROLE_SKILL_SETS.json"
CANONICAL = HOME / ".agents" / "skills"
CURSOR_SKILLS = HOME / ".cursor" / "skills"
WORKBUDDY_SKILLS = HOME / ".workbuddy" / "skills"
CURSOR_AGENTS = HOME / ".cursor" / "agents"
RULE_AGENTS = RULE_ROOT / "agents"

ROLE_AGENT_FILES = (
    "product.md",
    "design.md",
    "dev.md",
    "test.md",
    "ops.md",
    "presales.md",
)


def load_manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def resolve_skill(name: str) -> Path | None:
    if name == "global-agent-standards":
        src_md = RULE_ROOT / "agents" / "agent-standards-skill.md"
        return src_md if src_md.is_file() else None
    for base in (
        SKILL_ROOT / "codeskill" / name,
        SKILL_ROOT / "ui-skills" / "skills" / name,
        SKILL_ROOT / "global" / name,
    ):
        if (base / "SKILL.md").is_file():
            return base
    existing = CANONICAL / name
    if (existing / "SKILL.md").is_file():
        return existing
    return None


def ensure_link(target: Path, link: Path, apply: bool) -> str:
    want = str(target)
    if link.is_symlink():
        if str(link.readlink()) == want:
            return "ok"
        action = "relink"
    elif link.exists():
        return "keep-existing"
    else:
        action = "link"
    if apply:
        link.parent.mkdir(parents=True, exist_ok=True)
        if link.is_symlink():
            link.unlink()
        elif link.exists():
            return "keep-existing"
        link.symlink_to(target)
    return action


def install_global_agent_standards(apply: bool) -> str:
    src = RULE_ROOT / "agents" / "agent-standards-skill.md"
    dest_dir = CANONICAL / "global-agent-standards"
    dest = dest_dir / "SKILL.md"
    if not src.is_file():
        return "missing-src"
    if dest.is_file() and dest.read_bytes() == src.read_bytes():
        return "ok"
    if apply:
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        return "wrote"
    return "would-write"


def collect_names(manifest: dict, roles: list[str]) -> list[str]:
    names: list[str] = []
    if "shared" in roles:
        names.extend(manifest.get("shared") or [])
    if "collab" in roles:
        names.extend(manifest.get("collab") or [])
    role_map = manifest.get("roles") or {}
    for r in roles:
        if r in ("shared", "collab"):
            continue
        entry = role_map.get(r) or {}
        names.extend(entry.get("skills") or [])
    seen: set[str] = set()
    out: list[str] = []
    for n in names:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def sync_agents(apply: bool) -> list[str]:
    logs: list[str] = []
    if apply:
        CURSOR_AGENTS.mkdir(parents=True, exist_ok=True)
    for name in ROLE_AGENT_FILES:
        src = RULE_AGENTS / name
        dst = CURSOR_AGENTS / name
        if not src.is_file():
            logs.append(f"agent missing: {src}")
            continue
        if apply:
            shutil.copy2(src, dst)
            logs.append(f"agent wrote: {dst}")
        else:
            logs.append(f"agent would-write: {dst}")
    return logs


def bridge_skill(canon: Path, name: str, apply: bool) -> int:
    bridged = 0
    for bridge_root in (CURSOR_SKILLS, WORKBUDDY_SKILLS):
        if bridge_root == WORKBUDDY_SKILLS and not bridge_root.parent.exists():
            continue
        b = ensure_link(canon, bridge_root / name, apply)
        if b in ("link", "relink"):
            bridged += 1
    return bridged


def main() -> int:
    parser = argparse.ArgumentParser(description="按角色同步 skill 子集到运行时")
    parser.add_argument(
        "--roles",
        default="shared,product,design,dev,test,ops,presales,collab",
        help="逗号分隔包名",
    )
    parser.add_argument("--apply", action="store_true", help="真正写 symlink / 复制 agent")
    parser.add_argument("--skip-agents", action="store_true", help="不部署 ~/.cursor/agents")
    args = parser.parse_args()

    if not MANIFEST.is_file():
        print(f"ERROR: manifest not found: {MANIFEST}")
        return 1

    manifest = load_manifest()
    roles = [r.strip() for r in args.roles.split(",") if r.strip()]
    names = collect_names(manifest, roles)

    print(f"manifest: {MANIFEST}")
    print(f"roles: {', '.join(roles)}")
    print(f"unique skills: {len(names)}")
    print(f"mode: {'APPLY' if args.apply else 'DRY-RUN'}")
    print()

    missing: list[str] = []
    actions = {"link": 0, "relink": 0, "ok": 0, "keep-existing": 0, "bridge": 0}

    if "global-agent-standards" in names:
        st = install_global_agent_standards(args.apply)
        print(f"global-agent-standards: {st}")
        bridge_skill(CANONICAL / "global-agent-standards", "global-agent-standards", args.apply)
        names = [n for n in names if n != "global-agent-standards"]

    for name in names:
        src = resolve_skill(name)
        if src is None:
            missing.append(name)
            print(f"MISS  {name}")
            continue
        canon = CANONICAL / name
        if src.resolve() == canon.resolve() if src.exists() and canon.exists() else src == canon:
            act = "keep-existing"
        elif src == canon:
            act = "keep-existing"
        else:
            act = ensure_link(src, canon, args.apply)
        actions[act] = actions.get(act, 0) + 1
        actions["bridge"] += bridge_skill(canon, name, args.apply)
        print(f"{act:14} {name} <- {src}")

    print()
    print("summary:", actions)
    if missing:
        print("MISSING:", ", ".join(missing))
        return 2

    if not args.skip_agents:
        print()
        for line in sync_agents(args.apply):
            print(line)

    if not args.apply:
        print("\n(dry-run only; re-run with --apply to write)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
