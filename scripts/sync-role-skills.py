#!/usr/bin/env python3
"""按角色精选子集，把 skill 仓链到 ~/.agents/skills，并桥接到 Cursor / WorkBuddy。

默认 dry-run。不会把 skill/global 全量 203 装进运行时。

用法：
  python3 sync-role-skills.py                         # 预览：shared + 全部角色 + collab
  python3 sync-role-skills.py --roles shared,dev,test # 预览指定包
  python3 sync-role-skills.py --apply                 # 真正写 symlink
  python3 sync-role-skills.py --apply --roles shared,product,design,dev,test,ops,presales,collab
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

HOME = Path.home()
SKILL_ROOT = Path(os.environ.get("SKILL_ROOT", "/Users/rui/Documents/我的代码/skill"))
RULE_ROOT = Path(os.environ.get("RULE_ROOT", "/Users/rui/Documents/我的代码/rule"))
MANIFEST = SKILL_ROOT / "roles" / "ROLE_SKILL_SETS.yaml"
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
    text = MANIFEST.read_text(encoding="utf-8")
    if yaml is not None:
        return yaml.safe_load(text)
    # 无 PyYAML 时的极简解析（仅本清单结构）
    return _parse_simple_yaml(text)


def _parse_simple_yaml(text: str) -> dict:
    """足够解析本仓库 ROLE_SKILL_SETS.yaml；复杂 YAML 请装 PyYAML。"""
    data: dict = {"shared": [], "collab": [], "roles": {}}
    section = None  # shared|collab|role:<name>
    current_role = None
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if line.startswith("shared:"):
            section = "shared"
            continue
        if line.startswith("collab:"):
            section = "collab"
            continue
        if line.startswith("roles:"):
            section = "roles"
            continue
        if section == "roles" and raw.startswith("  ") and not raw.startswith("    ") and line.strip().endswith(":"):
            current_role = line.strip().rstrip(":")
            data["roles"][current_role] = {"skills": [], "title": "", "description": ""}
            continue
        if current_role and "title:" in line:
            data["roles"][current_role]["title"] = line.split("title:", 1)[1].strip().strip('"')
            continue
        if current_role and "description:" in line:
            data["roles"][current_role]["description"] = line.split("description:", 1)[1].strip().strip('"')
            continue
        if line.strip().startswith("- "):
            name = line.strip()[2:].strip()
            if section == "shared":
                data["shared"].append(name)
            elif section == "collab":
                data["collab"].append(name)
            elif current_role and "skills" in (section or "skills"):
                # under roles.<name>.skills
                if raw.startswith("      - ") or (current_role and "skills:" in "".join([])):
                    data["roles"][current_role]["skills"].append(name)
            continue
        if current_role and line.strip() == "skills:":
            section = "skills"
            continue
    # second pass for skills under roles — fix simple parser
    data = {"shared": [], "collab": [], "roles": {}}
    mode = None
    role = None
    in_skills = False
    for raw in text.splitlines():
        if raw.strip().startswith("#") or not raw.strip():
            continue
        if raw.startswith("shared:"):
            mode, role, in_skills = "shared", None, True
            continue
        if raw.startswith("collab:"):
            mode, role, in_skills = "collab", None, True
            continue
        if raw.startswith("roles:"):
            mode, role, in_skills = "roles", None, False
            continue
        if mode == "roles" and raw.startswith("  ") and not raw.startswith("    ") and raw.rstrip().endswith(":"):
            role = raw.strip().rstrip(":")
            data["roles"][role] = {"skills": [], "title": "", "description": ""}
            in_skills = False
            continue
        if role and raw.strip().startswith("title:"):
            data["roles"][role]["title"] = raw.split(":", 1)[1].strip()
            continue
        if role and raw.strip().startswith("description:"):
            data["roles"][role]["description"] = raw.split(":", 1)[1].strip()
            continue
        if role and raw.strip() == "skills:":
            in_skills = True
            continue
        if raw.strip().startswith("- "):
            name = raw.strip()[2:].strip()
            if mode == "shared":
                data["shared"].append(name)
            elif mode == "collab":
                data["collab"].append(name)
            elif mode == "roles" and role and in_skills and raw.startswith("      "):
                data["roles"][role]["skills"].append(name)
    return data


def resolve_skill(name: str) -> Path | None:
    candidates = [
        SKILL_ROOT / "codeskill" / name,
        SKILL_ROOT / "ui-skills" / "skills" / name,
        SKILL_ROOT / "global" / name,
        RULE_ROOT / "agents" / "global-agent-standards-src",  # placeholder unused
    ]
    if name == "global-agent-standards":
        # 权威源是 rule/agents/agent-standards-skill.md → 运行时目录需含 SKILL.md
        src_md = RULE_ROOT / "agents" / "agent-standards-skill.md"
        if src_md.is_file():
            return src_md  # special: file not dir
    for c in candidates:
        if (c / "SKILL.md").is_file():
            return c
    # 已在 canonical 的实目录（如本机 dingtalk）也可接受
    existing = CANONICAL / name
    if (existing / "SKILL.md").is_file():
        return existing
    return None


def ensure_link(target: Path, link: Path, apply: bool) -> str:
    """创建 symlink link -> target。返回动作标签。"""
    if link.is_symlink():
        cur = link.resolve()
        want = target.resolve() if target.exists() else target
        if cur == want or str(link.readlink()) == str(target):
            return "ok"
        action = "relink"
    elif link.exists():
        return "keep-existing"
    else:
        action = "link"
    if apply:
        link.parent.mkdir(parents=True, exist_ok=True)
        if link.is_symlink() or link.exists():
            if link.is_symlink():
                link.unlink()
            else:
                return "keep-existing"
        link.symlink_to(target)
    return action


def install_global_agent_standards(apply: bool) -> str:
    src = RULE_ROOT / "agents" / "agent-standards-skill.md"
    dest_dir = CANONICAL / "global-agent-standards"
    dest = dest_dir / "SKILL.md"
    if not src.is_file():
        return "missing-src"
    if dest.is_file() and dest.read_text(encoding="utf-8") == src.read_text(encoding="utf-8"):
        return "ok"
    if apply:
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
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
    # 去重保序
    seen = set()
    out = []
    for n in names:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def sync_agents(apply: bool) -> list[str]:
    logs = []
    CURSOR_AGENTS.mkdir(parents=True, exist_ok=True)
    for name in ROLE_AGENT_FILES:
        src = RULE_AGENTS / name
        dst = CURSOR_AGENTS / name
        if not src.is_file():
            logs.append(f"agent missing: {src}")
            continue
        if apply:
            dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
            logs.append(f"agent wrote: {dst}")
        else:
            logs.append(f"agent would-write: {dst}")
    return logs


def main() -> int:
    parser = argparse.ArgumentParser(description="按角色同步 skill 子集到运行时")
    parser.add_argument(
        "--roles",
        default="shared,product,design,dev,test,ops,presales,collab",
        help="逗号分隔：shared,collab,product,design,dev,test,ops,presales",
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

    missing = []
    actions = {"link": 0, "relink": 0, "ok": 0, "keep-existing": 0, "bridge": 0}

    # special: global-agent-standards
    if "global-agent-standards" in names:
        st = install_global_agent_standards(args.apply)
        print(f"global-agent-standards: {st}")
        names = [n for n in names if n != "global-agent-standards"]

    for name in names:
        src = resolve_skill(name)
        if src is None:
            missing.append(name)
            print(f"MISS  {name}")
            continue
        # collab 已在 canonical 实目录 → 只桥接
        canon = CANONICAL / name
        if src == canon or src.resolve() == canon.resolve():
            act = "keep-existing"
        else:
            act = ensure_link(src, canon, args.apply)
        actions[act] = actions.get(act, 0) + 1

        for bridge in (CURSOR_SKILLS, WORKBUDDY_SKILLS):
            if not bridge.parent.exists() and bridge == WORKBUDDY_SKILLS:
                continue
            b = ensure_link(canon, bridge / name, args.apply)
            if b in ("link", "relink"):
                actions["bridge"] += 1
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
