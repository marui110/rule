#!/usr/bin/env bash
# Sync canonical skills (~/.agents/skills) and rules (~/.cursor/rules) to the agents
# that are actually installed on this machine, then mirror everything into this repo.
#
# 本机 agent / IDE 清单（2026-11）：
#   - Cursor              (/Applications/Cursor.app,          ~/.cursor)
#   - WorkBuddy           (/Applications/WorkBuddy.app,        ~/.workbuddy)
#   - DeepSeek Harness    (/Applications/DeepSeek Harness.app, ~/.dsh)
#
# 已移除（本机未安装）：Claude Code / Codex / VS Code Copilot / CC Switch / Trae
#
# Skills path mapping:
#   ~/Documents/code/skill/codeskill/*        →  ~/.agents/skills/*      (rsync, canonical)
#   ~/Documents/code/skill/ui-skills/skills/* →  ~/.agents/skills/*      (rsync, canonical)
#   agents/agent-standards-skill.md           →  ~/.agents/skills/global-agent-standards/SKILL.md
#   ~/.agents/skills/*                        →  ~/.cursor/skills, ~/.workbuddy/skills (symlink)
#   ~/.agents/skills/*                        →  DeepSeek Harness 原生读取（rank 500，无需部署）
#   ~/.agents/skills/*                        →  ~/Documents/code/skill/global/*  (rsync mirror)
# Rules:
#   ~/.cursor/rules/global-*.mdc → 本仓库镜像 global/cursor/（Cursor 直接读 canonical）
#   agents/agent-standards-skill.md → ~/.dsh/AGENTS.md（DeepSeek Harness 全局指令，去 frontmatter）
# agent_KB tooling:
#   ~/Documents/code/agent_KB/scripts|templates → rule/agent_KB/ (mirror)
#   rule/agent_KB → restore missing runtime files; install Cursor hooks
set -euo pipefail

HOME="${HOME:-$HOME}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RULE_REPO="${SCRIPT_DIR}"
SYNC_SCRIPT="${RULE_REPO}/sync-global-agent-standards.sh"

# Canonical skill store. `npx skills add` writes here, and DeepSeek Harness reads it
# natively (`<agentsHome>/skills`, rank 500), so it is the single source of truth.
CANONICAL_SKILLS="${HOME}/.agents/skills"
# 已弃用的旧 store（Claude Code / CC Switch 时代）。里面的 symlink 现在都是悬空链接，
# 仅用于「只清理这些链接、不碰别的东西」。
LEGACY_SKILL_ROOTS=(
  "${HOME}/.claude/skills"
  "${HOME}/.cc-switch/skills"
)
CANONICAL_RULES="${HOME}/.cursor/rules"
SKILL_REPO="${HOME}/Documents/code/skill"
CODESKILL_DIR="${SKILL_REPO}/codeskill"
UISKILLS_DIR="${SKILL_REPO}/ui-skills/skills"
GLOBAL_MIRROR="${SKILL_REPO}/global"

# --- Skill 清单（keep / ignore）------------------------------------------------
# 目的：把「装了多少」和「用哪些」分开。上游可以继续更新，但只有清单内的 skill
# 会被链接到各 agent；清单外的从 canonical 移到 SKILLS_DISABLED（随时可恢复）。
#   keep.txt   存在时白名单模式：只有列出的才生效（推荐，边界最清楚）
#   ignore.txt 黑名单模式：列出的失效，其余全生效（keep.txt 不存在时才看它）
SKILL_KEEP_FILE="${SKILL_KEEP_FILE:-${RULE_REPO}/skills/keep.txt}"
SKILL_IGNORE_FILE="${SKILL_IGNORE_FILE:-${RULE_REPO}/skills/ignore.txt}"
SKILLS_DISABLED="${HOME}/.agents/skills.disabled"

WORKBUDDY_HOME="${WORKBUDDY_HOME:-${HOME}/.workbuddy}"
DSH_HOME="${DSH_HOME:-${HOME}/.dsh}"

SKILL_TARGETS=(
  "${HOME}/.cursor/skills"
  "${WORKBUDDY_HOME}/skills"
)

RULE_REPO_CURSOR="${RULE_REPO}/global/cursor"
AGENTS_REPO="${RULE_REPO}/agents"

# 全局规范：一份源文件两处落地
#   → ~/.agents/skills/global-agent-standards/SKILL.md（WorkBuddy / Cursor / dsh 用户级 skill）
#   → ~/.dsh/AGENTS.md（DeepSeek Harness 全局指令，去掉 frontmatter）
GLOBAL_STANDARDS_SRC="${AGENTS_REPO}/agent-standards-skill.md"
GLOBAL_STANDARDS_SKILL="${CANONICAL_SKILLS}/global-agent-standards"
DSH_AGENTS_MD="${DSH_HOME}/AGENTS.md"

AGENT_KB_DIR="${HOME}/Documents/code/agent_KB"

link_skill() {
  local name="$1"
  local src="${CANONICAL_SKILLS}/${name}"
  local target="$2"
  local dest="${target}/${name}"

  # 已经指向 canonical 就跳过：幂等，也避开 `ln -f` 的原子替换
  # （某些环境下 ln -f 的 rename 会被拦，报 "unlink ... Operation not permitted"）
  if [[ -L "$dest" && "$(readlink "$dest")" == "$src" ]]; then
    return 0
  fi

  if [[ -L "$dest" || -f "$dest" ]]; then
    rm -f "$dest"
  elif [[ -d "$dest" ]]; then
    rm -rf "$dest"
  fi

  if ! ln -s "$src" "$dest" 2>/dev/null; then
    echo "warning: failed to link ${dest} -> ${src}" >&2
    return 1
  fi
}

# Remove stale symlinks in a target dir whose canonical source no longer exists.
# Safety: only touches symlinks pointing into CANONICAL_SKILLS (or a legacy canonical
# root we used before the migration); real dirs and dotfiles are never touched.
prune_stale_links() {
  local target="$1"
  local pruned=0
  shopt -s nullglob
  local entry name real legacy_root owned
  for entry in "${target}"/*; do
    name="$(basename "$entry")"
    [[ "$name" == .* ]] && continue            # never touch dotfiles (tool-managed)
    [[ -L "$entry" ]] || continue              # never touch real dirs/files
    real="$(readlink "$entry")"
    owned=0
    case "$real" in
      "${CANONICAL_SKILLS}"/*) owned=1 ;;               # points into canonical — ours
    esac
    if [[ "$owned" == "0" ]]; then
      for legacy_root in "${LEGACY_SKILL_ROOTS[@]}"; do
        case "$real" in
          "${legacy_root}"/*) owned=1; break ;;         # 旧 canonical，迁移遗留
        esac
      done
    fi
    [[ "$owned" == "1" ]] || continue          # foreign symlink — leave it
    if [[ ! -e "${CANONICAL_SKILLS}/${name}/SKILL.md" ]]; then
      rm -f "$entry"
      echo "skills: pruned stale link ${target}/${name}" >&2
      pruned=$((pruned + 1))
    fi
  done
  shopt -u nullglob
  echo "$pruned"
}

sync_codeskills() {
  if [[ ! -d "$CODESKILL_DIR" ]]; then
    echo "warning: missing codeskill dir: $CODESKILL_DIR" >&2
    return 0
  fi

  mkdir -p "$CANONICAL_SKILLS"

  local synced=0
  for src in "${CODESKILL_DIR}"/*/; do
    [[ -d "$src" ]] || continue
    local name
    name="$(basename "$src")"
    if [[ ! -f "${src}/SKILL.md" ]]; then
      echo "warning: skip codeskill without SKILL.md: $src" >&2
      continue
    fi
    local dest="${CANONICAL_SKILLS}/${name}"
    # Replace symlink with real dir before rsync
    if [[ -L "$dest" ]]; then
      rm "$dest"
    fi
    mkdir -p "$dest"
    rsync -a --delete "${src}/" "${dest}/"
    synced=$((synced + 1))
  done

  echo "codeskills: synced ${synced} skill(s) from ${CODESKILL_DIR} -> ${CANONICAL_SKILLS}"
}

sync_uiskills() {
  if [[ ! -d "$UISKILLS_DIR" ]]; then
    echo "warning: missing ui-skills dir: $UISKILLS_DIR" >&2
    return 0
  fi

  mkdir -p "$CANONICAL_SKILLS"

  local synced=0
  for src in "${UISKILLS_DIR}"/*/; do
    [[ -d "$src" ]] || continue
    local name
    name="$(basename "$src")"
    if [[ ! -f "${src}/SKILL.md" ]]; then
      echo "warning: skip ui-skill without SKILL.md: $src" >&2
      continue
    fi
    local dest="${CANONICAL_SKILLS}/${name}"
    if [[ -L "$dest" ]]; then
      rm "$dest"
    fi
    # -L: materialize through symlinks so canonical holds real files (dsh/Cursor read them)
    mkdir -p "$dest"
    rsync -aL --delete "${src}/" "${dest}/"
    synced=$((synced + 1))
  done

  echo "uiskills: synced ${synced} skill(s) from ${UISKILLS_DIR} -> ${CANONICAL_SKILLS}"
}

# 全局规范：一份源文件 → WorkBuddy/Cursor/dsh 都能拿到的用户级 skill
# （WorkBuddy 无全局 AGENTS 机制，用户级 skill 是它读取全局规范的唯一稳定入口）
deploy_global_standards_skill() {
  if [[ ! -f "$GLOBAL_STANDARDS_SRC" ]]; then
    echo "warning: missing ${GLOBAL_STANDARDS_SRC}" >&2
    return 0
  fi

  mkdir -p "$GLOBAL_STANDARDS_SKILL"
  if [[ -L "${GLOBAL_STANDARDS_SKILL}" ]]; then
    rm "${GLOBAL_STANDARDS_SKILL}"
    mkdir -p "$GLOBAL_STANDARDS_SKILL"
  fi
  cp "$GLOBAL_STANDARDS_SRC" "${GLOBAL_STANDARDS_SKILL}/SKILL.md"
  echo "standards: skill -> ${GLOBAL_STANDARDS_SKILL}/SKILL.md"
}

# dsh 会在会话启动时读 $DSH_HOME/AGENTS.md；内容与上面的 skill 同源，
# 只去掉 YAML frontmatter（AGENTS.md 是纯 markdown 指令）。
deploy_dsh_agents_md() {
  if [[ ! -f "$GLOBAL_STANDARDS_SRC" ]]; then
    echo "warning: missing ${GLOBAL_STANDARDS_SRC}" >&2
    return 0
  fi

  mkdir -p "$DSH_HOME"
  awk '
    NR == 1 && $0 == "---" { fm = 1; next }
    fm == 1 && done == 0 { if ($0 == "---") done = 1; next }
    { print }
  ' "$GLOBAL_STANDARDS_SRC" > "${DSH_AGENTS_MD}.tmp"
  mv "${DSH_AGENTS_MD}.tmp" "$DSH_AGENTS_MD"
  echo "dsh: global instructions -> ${DSH_AGENTS_MD}"
}

sync_skills() {
  if [[ ! -d "$CANONICAL_SKILLS" ]]; then
    echo "error: missing canonical skills dir: $CANONICAL_SKILLS" >&2
    exit 1
  fi

  for target in "${SKILL_TARGETS[@]}"; do
    mkdir -p "$target"
  done

  local linked=0
  for src in "${CANONICAL_SKILLS}"/*/; do
    [[ -d "$src" || -L "${src%/}" ]] || continue
    local name
    name="$(basename "$src")"
    [[ "$name" == ".system" ]] && continue
    if ! skill_allowed "$name"; then continue; fi
    if [[ ! -f "${CANONICAL_SKILLS}/${name}/SKILL.md" ]]; then
      echo "warning: skip skill without SKILL.md: $name" >&2
      continue
    fi
    for target in "${SKILL_TARGETS[@]}"; do
      link_skill "$name" "$target" || true
    done
    linked=$((linked + 1))
  done

  local pruned_total=0
  local target
  for target in "${SKILL_TARGETS[@]}"; do
    pruned_total=$((pruned_total + $(prune_stale_links "$target")))
  done

  echo "skills: linked ${linked} skill(s) to ${#SKILL_TARGETS[@]} agent directories; pruned ${pruned_total} stale link(s)"
}

# canonical 自愈：~/.agents/skills 里凡是「悬空 symlink（指向已删除的旧 store）或缺失」的
# skill，用 Git 镜像 ~/Documents/code/skill/global/ 的真实副本补回来。
# 清单里的名字（跳过注释、空行、## 分组标题）
skill_list_names() {
  local file="$1"
  [[ -f "$file" ]] || return 0
  grep -vE '^[[:space:]]*(#|$)' "$file" 2>/dev/null | sed -e 's/[[:space:]]*$//' || true
}

# keep.txt 存在 → 白名单；否则看 ignore.txt（黑名单）；都没有 → 全部放行
skill_allowed() {
  local name="$1"
  if [[ -f "$SKILL_KEEP_FILE" ]]; then
    if skill_list_names "$SKILL_KEEP_FILE" | grep -qxF "$name"; then return 0; else return 1; fi
  fi
  if [[ -f "$SKILL_IGNORE_FILE" ]]; then
    if skill_list_names "$SKILL_IGNORE_FILE" | grep -qxF "$name"; then return 1; else return 0; fi
  fi
  return 0
}

# canonical ↔ skills.disabled 双向搬运：清单外的移出去，清单内又不在 canonical 的搬回来。
# 这一步必须在 sync_skills 之前跑，否则链接阶段还会把未列入清单的 skill 发出去。
apply_skill_ignore() {
  if [[ ! -f "$SKILL_KEEP_FILE" && ! -f "$SKILL_IGNORE_FILE" ]]; then
    return 0
  fi
  mkdir -p "$CANONICAL_SKILLS" "$SKILLS_DISABLED"

  local moved=0 name entry
  for entry in "${CANONICAL_SKILLS}"/*; do
    [[ -e "$entry" || -L "$entry" ]] || continue
    name="$(basename "$entry")"
    [[ "$name" == .* ]] && continue
    if skill_allowed "$name"; then continue; fi
    if [[ -e "${SKILLS_DISABLED}/${name}" || -L "${SKILLS_DISABLED}/${name}" ]]; then
      rm -rf "${SKILLS_DISABLED:?}/${name}"
    fi
    mv "$entry" "${SKILLS_DISABLED}/${name}"
    moved=$((moved + 1))
  done

  local restored=0
  for entry in "${SKILLS_DISABLED}"/*; do
    [[ -e "$entry" || -L "$entry" ]] || continue
    name="$(basename "$entry")"
    [[ "$name" == .* ]] && continue
    if ! skill_allowed "$name"; then continue; fi
    if [[ -e "${CANONICAL_SKILLS}/${name}" || -L "${CANONICAL_SKILLS}/${name}" ]]; then continue; fi
    mv "$entry" "${CANONICAL_SKILLS}/${name}"
    restored=$((restored + 1))
  done

  if (( moved > 0 )); then
    echo "skills: disabled ${moved} skill(s) -> ${SKILLS_DISABLED}"
  fi
  if (( restored > 0 )); then
    echo "skills: restored ${restored} skill(s) from ${SKILLS_DISABLED}"
  fi
}

seed_canonical_from_mirror() {
  if [[ ! -d "$GLOBAL_MIRROR" ]]; then
    echo "warning: missing skill mirror: $GLOBAL_MIRROR" >&2
    return 0
  fi

  mkdir -p "$CANONICAL_SKILLS"

  local seeded=0 name dest
  for src in "${GLOBAL_MIRROR}"/*/; do
    [[ -f "${src}SKILL.md" ]] || continue
    name="$(basename "$src")"
    [[ "$name" == .* ]] && continue
    if ! skill_allowed "$name"; then continue; fi
    dest="${CANONICAL_SKILLS}/${name}"
    if [[ -f "${dest}/SKILL.md" ]]; then
      continue
    fi
    if [[ -L "$dest" ]]; then
      rm -f "$dest"      # 悬空链接：删掉再用真实文件补
    elif [[ -e "$dest" ]]; then
      continue           # 已存在但不是 skill（保守：不动）
    fi
    mkdir -p "$dest"
    rsync -aL --delete "${src}" "${dest}/"
    seeded=$((seeded + 1))
  done

  if (( seeded > 0 )); then
    echo "seed: repaired ${seeded} skill(s) in ${CANONICAL_SKILLS} from ${GLOBAL_MIRROR}"
  else
    echo "seed: canonical already complete"
  fi
}

mirror_skills_to_repo() {
  mkdir -p "$GLOBAL_MIRROR"

  local mirrored=0
  local kept_files=0
  for src in "${CANONICAL_SKILLS}"/*/; do
    local name
    name="$(basename "$src")"
    [[ "$name" == ".system" ]] && continue
    if [[ ! -f "${CANONICAL_SKILLS}/${name}/SKILL.md" ]]; then
      continue
    fi
    local dest="${GLOBAL_MIRROR}/${name}"
    mkdir -p "$dest"
    # -L: copy through symlinks so global/ holds real files (ui-skills etc.)
    #
    # --delete 默认关闭：canonical 里少文件（上游改了 skill 布局、npx 换了版本）
    # 时，只补不删，避免把 Git 里已提交的真实副本删掉。要真正对齐用 --delete-mirror。
    if [[ "${MIRROR_DELETE:-0}" == "1" ]]; then
      rsync -aL --inplace --delete "${CANONICAL_SKILLS}/${name}/" "${dest}/"
    else
      local would_drop
      would_drop="$(rsync -aL --dry-run --delete --itemize-changes \
        "${CANONICAL_SKILLS}/${name}/" "${dest}/" 2>/dev/null \
        | grep -c '^\*deleting' || true)"
      kept_files=$((kept_files + ${would_drop:-0}))
      rsync -aL --inplace "${CANONICAL_SKILLS}/${name}/" "${dest}/"
    fi
    mirrored=$((mirrored + 1))
  done

  if (( kept_files > 0 )); then
    echo "warning: ${kept_files} mirrored file(s) kept although canonical no longer has them (rerun with --delete-mirror to align exactly)" >&2
  fi

  # 镜像里多出来的目录默认只告警、不删（只有 --prune-mirror 才真删）。
  # 目的：canonical 一旦因为迁移/悬空链接而「变瘦」，也不会连带把 Git 里的真实副本删掉。
  local stale=()
  for dest in "${GLOBAL_MIRROR}"/*/; do
    [[ -d "$dest" ]] || continue
    local name
    name="$(basename "$dest")"
    if [[ ! -e "${CANONICAL_SKILLS}/${name}/SKILL.md" ]]; then
      stale+=("$name")
    fi
  done

  if (( ${#stale[@]} > 0 )); then
    if [[ "${PRUNE_MIRROR:-0}" == "1" ]]; then
      local name
      for name in "${stale[@]}"; do
        rm -rf "${GLOBAL_MIRROR}/${name}"
        echo "global: removed stale mirror ${name}"
      done
    else
      echo "warning: ${#stale[@]} mirror dir(s) not in canonical (kept; rerun with --prune-mirror to drop): ${stale[*]:0:5}..." >&2
    fi
  fi

  if [[ ! -f "${GLOBAL_MIRROR}/README.md" ]]; then
    cat > "${GLOBAL_MIRROR}/README.md" <<'EOF'
# global — runtime skills mirror

Full copy of `~/.agents/skills` for Git backup.

- **Do not edit here** as the primary source.
- Edit `../codeskill/<name>/` for engineering skills, `../ui-skills/skills/<name>/` for UI Skills, or `~/.agents/skills/<name>/` for other globals.
- Then run `~/Documents/code/rule/sync-global-agent-standards.sh`.
EOF
  fi

  echo "global: mirrored ${mirrored} skill(s) -> ${GLOBAL_MIRROR}"
}

count_skills() {
  local dir="$1"
  local n=0
  if [[ ! -d "$dir" ]]; then
    echo 0
    return
  fi
  for p in "${dir}"/*/; do
    [[ -e "$p" || -L "${p%/}" ]] || continue
    local name
    name="$(basename "$p")"
    [[ "$name" == ".system" ]] && continue
    if [[ -f "${dir}/${name}/SKILL.md" ]]; then
      n=$((n + 1))
    fi
  done
  echo "$n"
}

verify_skill_counts() {
  local canon
  canon="$(count_skills "$CANONICAL_SKILLS")"
  local global_n
  global_n="$(count_skills "$GLOBAL_MIRROR")"
  echo "verify: canonical=${canon} global=${global_n}"
  local target
  for target in "${SKILL_TARGETS[@]}"; do
    local n
    n="$(count_skills "$target")"
    echo "verify: ${target}=${n}"
    if [[ "$n" != "$canon" ]]; then
      echo "warning: count mismatch for ${target} (got ${n}, want ${canon})" >&2
    fi
  done
  echo "verify: dsh 原生读取 ${CANONICAL_SKILLS}（rank 500），skill 数 = ${canon}"
  if [[ "$global_n" != "$canon" ]]; then
    echo "warning: global mirror count mismatch (got ${global_n}, want ${canon})" >&2
  fi
}

collect_global_rules() {
  shopt -s nullglob
  GLOBAL_RULES=( "${CANONICAL_RULES}"/global-*.mdc )
  shopt -u nullglob

  if (( ${#GLOBAL_RULES[@]} == 0 )); then
    echo "error: no global-*.mdc rules found in $CANONICAL_RULES" >&2
    exit 1
  fi
}

# Cursor 直接读 ~/.cursor/rules；本仓库只做 Git 镜像。
sync_rules_to_repo() {
  collect_global_rules

  mkdir -p "$RULE_REPO_CURSOR"

  local expected=()
  local base
  for rule in "${GLOBAL_RULES[@]}"; do
    expected+=("$(basename "$rule")")
  done

  local copied=0
  for rule in "${GLOBAL_RULES[@]}"; do
    base="$(basename "$rule" .mdc)"
    cp "$rule" "${RULE_REPO_CURSOR}/${base}.mdc"
    copied=$((copied + 1))
  done

  if [[ -f "${CANONICAL_RULES}/README.md" ]]; then
    cp "${CANONICAL_RULES}/README.md" "${RULE_REPO_CURSOR}/README.md"
  fi

  # prune stale mirror rules
  shopt -s nullglob
  local f name keep e
  for f in "${RULE_REPO_CURSOR}"/global-*.mdc; do
    name="$(basename "$f")"
    keep=0
    for e in "${expected[@]}"; do
      [[ "$e" == "$name" ]] && keep=1 && break
    done
    if [[ "$keep" == "0" ]]; then
      rm -f "$f"
      echo "repo: removed stale mirror ${name}"
    fi
  done
  shopt -u nullglob

  echo "repo: mirrored ${copied} global rule(s) to ${RULE_REPO}/global/"
}

# Mirror agent_KB hook scripts/templates into this repo for backup / manual reinstall.
mirror_agent_kb_tooling() {
  local dest="${RULE_REPO}/agent_KB"
  mkdir -p "${dest}/scripts" "${dest}/templates"

  if [[ ! -d "$AGENT_KB_DIR" ]]; then
    echo "warning: agent_KB missing at $AGENT_KB_DIR — skip tooling mirror" >&2
    return 0
  fi

  local f
  for f in hook-project.sh cursor-auto-hook-agent-kb.sh install-cursor-auto-hook.sh; do
    if [[ -f "${AGENT_KB_DIR}/scripts/${f}" ]]; then
      cp "${AGENT_KB_DIR}/scripts/${f}" "${dest}/scripts/${f}"
      chmod +x "${dest}/scripts/${f}"
    else
      echo "warning: missing ${AGENT_KB_DIR}/scripts/${f}" >&2
    fi
  done

  if [[ -f "${AGENT_KB_DIR}/_templates/project-agents.md" ]]; then
    cp "${AGENT_KB_DIR}/_templates/project-agents.md" "${dest}/templates/project-agents.md"
  fi
  if [[ -f "${AGENT_KB_DIR}/_templates/project.md" ]]; then
    cp "${AGENT_KB_DIR}/_templates/project.md" "${dest}/templates/project.md"
  fi
  if [[ -f "${AGENT_KB_DIR}/projects/_POINTER_TEMPLATE.md" ]]; then
    cp "${AGENT_KB_DIR}/projects/_POINTER_TEMPLATE.md" "${dest}/templates/POINTER_TEMPLATE.md"
  fi

  if [[ ! -f "${dest}/hooks.json.snippet" ]]; then
    cat >"${dest}/hooks.json.snippet" <<'EOF'
{
  "version": 1,
  "hooks": {
    "workspaceOpen": [
      { "command": "./hooks/auto-hook-agent-kb.sh", "timeout": 30 }
    ],
    "sessionStart": [
      { "command": "./hooks/auto-hook-agent-kb.sh", "timeout": 30 }
    ]
  }
}
EOF
  fi

  echo "agent_KB: mirrored tooling -> ${dest}/"
}

# Refresh LaunchAgent daily-sync script from rule/scripts (plist reload only if installer asked).
deploy_daily_sync_agent() {
  local src="${RULE_REPO}/scripts/daily-sync.sh"
  local dest_dir="${HOME}/Library/Application Support/agent-standards-sync"
  local dest="${dest_dir}/daily-sync.sh"
  if [[ ! -f "$src" ]]; then
    echo "warning: missing $src" >&2
    return 0
  fi
  mkdir -p "$dest_dir" "${HOME}/Library/Logs/agent-standards-sync"
  if ! cp "$src" "$dest" 2>/dev/null; then
    echo "warning: cannot write ${dest} (TCC / 权限) — 沿用已有副本，跳过刷新" >&2
    return 0
  fi
  chmod +x "$dest" 2>/dev/null || true
  echo "daily-sync: refreshed $dest"
}

# Ensure runtime scripts exist (restore from rule backup if needed) and install Cursor hooks.
deploy_agent_kb_cursor_hook() {
  mkdir -p "${AGENT_KB_DIR}/scripts" "${AGENT_KB_DIR}/_templates"

  local backup="${RULE_REPO}/agent_KB"
  local f
  for f in hook-project.sh cursor-auto-hook-agent-kb.sh install-cursor-auto-hook.sh; do
    if [[ ! -f "${AGENT_KB_DIR}/scripts/${f}" && -f "${backup}/scripts/${f}" ]]; then
      cp "${backup}/scripts/${f}" "${AGENT_KB_DIR}/scripts/${f}"
      echo "agent_KB: restored scripts/${f} from rule backup"
    fi
    if [[ -f "${AGENT_KB_DIR}/scripts/${f}" ]]; then
      chmod +x "${AGENT_KB_DIR}/scripts/${f}"
    fi
  done

  if [[ ! -f "${AGENT_KB_DIR}/_templates/project-agents.md" && -f "${backup}/templates/project-agents.md" ]]; then
    cp "${backup}/templates/project-agents.md" "${AGENT_KB_DIR}/_templates/project-agents.md"
    echo "agent_KB: restored _templates/project-agents.md from rule backup"
  fi

  local installer="${AGENT_KB_DIR}/scripts/install-cursor-auto-hook.sh"
  if [[ -x "$installer" ]]; then
    "$installer" || echo "warning: install-cursor-auto-hook.sh failed" >&2
  elif [[ -x "${backup}/scripts/install-cursor-auto-hook.sh" ]]; then
    # Point installer at live agent_KB via AGENT_KB env
    AGENT_KB="$AGENT_KB_DIR" "${backup}/scripts/install-cursor-auto-hook.sh" \
      || echo "warning: backup install-cursor-auto-hook.sh failed" >&2
  else
    echo "warning: no install-cursor-auto-hook.sh found" >&2
  fi
}

main() {
  while (( $# > 0 )); do
    case "$1" in
      --prune-mirror) PRUNE_MIRROR=1 ;;
      --delete-mirror) MIRROR_DELETE=1 ;;
      -h|--help)
        echo "usage: $(basename "$0") [--prune-mirror] [--delete-mirror]"
        echo "  --prune-mirror   删除 global/ 里 canonical 已不存在的整个 skill 目录"
        echo "  --delete-mirror  镜像时逐文件 --delete，使 global/ 与 canonical 完全一致"
        echo "  (默认两个都是关闭的：镜像只补不删，避免误删 Git 里的真实副本)"
        exit 0
        ;;
      *) echo "warning: unknown option: $1" >&2 ;;
    esac
    shift
  done

  seed_canonical_from_mirror
  sync_codeskills
  sync_uiskills
  deploy_global_standards_skill
  apply_skill_ignore
  sync_skills
  mirror_skills_to_repo
  sync_rules_to_repo
  deploy_dsh_agents_md
  verify_skill_counts
  mirror_agent_kb_tooling
  deploy_agent_kb_cursor_hook
  deploy_daily_sync_agent
  if [[ -x "${RULE_REPO}/sync-global-commands.sh" ]]; then
    "${RULE_REPO}/sync-global-commands.sh" || echo "warning: sync-global-commands.sh failed" >&2
  fi
  if [[ -x "${RULE_REPO}/sync-global-mcp.sh" ]]; then
    "${RULE_REPO}/sync-global-mcp.sh" || echo "warning: sync-global-mcp.sh failed" >&2
  fi
  if [[ -x "${RULE_REPO}/sync-global-env.sh" ]]; then
    "${RULE_REPO}/sync-global-env.sh" || echo "warning: sync-global-env.sh failed (skills/rules already synced)" >&2
  fi
  echo "Done."
  echo "  codeskill repo   : $CODESKILL_DIR"
  echo "  ui-skills dir    : $UISKILLS_DIR"
  echo "  skills canonical : $CANONICAL_SKILLS  (Cursor / WorkBuddy / dsh 共用)"
  echo "  skills global    : $GLOBAL_MIRROR"
  echo "  rules canonical  : $CANONICAL_RULES  (Cursor 直接读取)"
  echo "  rules repo mirror: $RULE_REPO/global/"
  echo "  dsh 全局指令     : ${DSH_HOME}/AGENTS.md"
  echo "  workbuddy skills : ${WORKBUDDY_HOME}/skills/"
  echo "  agent_KB tooling : $RULE_REPO/agent_KB/"
  echo "  daily-sync       : $HOME/Library/Application Support/agent-standards-sync/daily-sync.sh"
  echo "  commands repo    : $RULE_REPO/commands/"
  echo "  sync script      : $SYNC_SCRIPT"
}

main "$@"
