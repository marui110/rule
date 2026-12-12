#!/usr/bin/env python3
"""按角色精选子集，把 skill 仓链到 ~/.agents/skills，并桥接到 Grok Build / Claude Desktop。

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
import re
import shutil
from pathlib import Path

HOME = Path.home()
SKILL_ROOT = Path(os.environ.get("SKILL_ROOT", "/Users/rui/Documents/我的代码/skill"))
RULE_ROOT = Path(os.environ.get("RULE_ROOT", "/Users/rui/Documents/我的代码/rule"))
MANIFEST = SKILL_ROOT / "roles" / "ROLE_SKILL_SETS.json"
CANONICAL = HOME / ".agents" / "skills"
GROK_BUILD_SKILLS = HOME / ".cursor" / "skills"
CLAUDE_SKILLS = HOME / ".claude" / "skills"
CLAUDE_MD = HOME / ".claude" / "CLAUDE.md"
GROK_BUILD_AGENTS = HOME / ".cursor" / "agents"
RULE_AGENTS = RULE_ROOT / "agents"

CLAUDE_RULES_START = "# >>> claude-desktop agent rules >>>"
CLAUDE_RULES_END = "# <<< claude-desktop agent rules <<<"

ROLE_AGENT_FILES = (
    "product.md",
    "design.md",
    "dev.md",
    "test.md",
    "ops.md",
    "presales.md",
)

# 按端排除表（主人裁定 item30：architecture 按端拆分）。缺失/空 → 行为不变。
END_SKILL_OVERRIDES = SKILL_ROOT / "roles" / "END_SKILL_OVERRIDES.json"
END_LABEL = {str(GROK_BUILD_SKILLS): "grok-build", str(CLAUDE_SKILLS): "claude"}
EXCL_LOG: list[str] = []


def load_end_excludes() -> dict[str, set[str]]:
    if not END_SKILL_OVERRIDES.is_file():
        return {}
    try:
        data = json.loads(END_SKILL_OVERRIDES.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return {k: set(v or []) for k, v in (data.get("exclude") or {}).items()}


END_EXCLUDES: dict[str, set[str]] = {}
ISOLATED: set[str] = set()


def load_isolated() -> set[str]:
    if not END_SKILL_OVERRIDES.is_file():
        return set()
    try:
        data = json.loads(END_SKILL_OVERRIDES.read_text(encoding="utf-8"))
    except Exception:
        return set()
    return set(data.get("isolated") or [])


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
    try:
        is_link = link.is_symlink()
        link_exists = link.exists()
    except OSError:
        is_link = False
        link_exists = False
    if is_link:
        if str(link.readlink()) == want:
            return "ok"
        action = "relink"
    elif link_exists:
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


def deploy_claude_rules(apply: bool) -> str:
    """把全局规则入口写入 ~/.claude/CLAUDE.md 的受管区块。"""
    block = "\n".join(
        [
            CLAUDE_RULES_START,
            "# 本机运行时：Claude Desktop（本区块由 rule/scripts/sync-role-skills.py 维护）",
            f"- 规范 skill：{CLAUDE_SKILLS / 'global-agent-standards' / 'SKILL.md'}",
            f"- 规则入口：{RULE_ROOT / 'agents' / 'agent-standards-skill.md'}",
            f"- 全局规则镜像：{RULE_ROOT / 'global' / 'grok-build'}（global-*.mdc）",
            f"- 场景路由：{SKILL_ROOT / 'SKILL_ROUTER.md'}",
            "- 修改代码 / UI、提交、新建项目前，先读 global-agent-standards 与对应 skill。",
            "- 实质问题先查 agent_KB 并标 [KB 检索]；每次回答后立即按五问沉淀 inbox 或 --dismiss，不等会话结束。",
            CLAUDE_RULES_END,
        ]
    )
    existing = ""
    try:
        if CLAUDE_MD.exists():
            existing = CLAUDE_MD.read_text(encoding="utf-8")
    except OSError as exc:
        return f"skip ({exc.strerror or exc})"

    if CLAUDE_RULES_START in existing:
        pattern = re.compile(
            re.escape(CLAUDE_RULES_START) + r".*?" + re.escape(CLAUDE_RULES_END),
            re.S,
        )
        updated = pattern.sub(block, existing)
    elif existing.strip():
        updated = f"{existing.rstrip()}\n\n{block}\n"
    else:
        updated = f"{block}\n"

    if updated == existing:
        return "ok"
    if apply:
        CLAUDE_MD.parent.mkdir(parents=True, exist_ok=True)
        CLAUDE_MD.write_text(updated, encoding="utf-8")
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
        GROK_BUILD_AGENTS.mkdir(parents=True, exist_ok=True)
    for name in ROLE_AGENT_FILES:
        src = RULE_AGENTS / name
        dst = GROK_BUILD_AGENTS / name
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
    for bridge_root in (GROK_BUILD_SKILLS, CLAUDE_SKILLS):
        label = END_LABEL.get(str(bridge_root), "")
        if name in END_EXCLUDES.get(label, set()):
            # 该端被主人裁定排除此 skill：不桥接；--apply 时清掉已存在的软链
            link = bridge_root / name
            if apply and link.is_symlink():
                link.unlink()
                EXCL_LOG.append(f"excl-unlink {label}/{name}")
            else:
                EXCL_LOG.append(f"excl-skip {label}/{name}")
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

    global END_EXCLUDES, ISOLATED
    END_EXCLUDES = load_end_excludes()
    ISOLATED = load_isolated()

    print(f"manifest: {MANIFEST}")
    print(f"roles: {', '.join(roles)}")
    print(f"unique skills: {len(names)}")
    print(f"mode: {'APPLY' if args.apply else 'DRY-RUN'}")
    print()

    print(f"claude rules: {deploy_claude_rules(args.apply)}")
    print()

    missing: list[str] = []
    actions = {"link": 0, "relink": 0, "ok": 0, "keep-existing": 0, "bridge": 0}

    if "global-agent-standards" in names:
        st = install_global_agent_standards(args.apply)
        print(f"global-agent-standards: {st}")
        bridge_skill(CANONICAL / "global-agent-standards", "global-agent-standards", args.apply)
        names = [n for n in names if n != "global-agent-standards"]

    for name in names:
        if name in ISOLATED:
            # 主人已裁定隔离：不重建规范链接、不桥接任何端（防 --apply 复活）
            EXCL_LOG.append(f"isolated-skip {name}")
            continue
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
    if EXCL_LOG:
        print("end-exclusions applied:", ", ".join(EXCL_LOG))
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
