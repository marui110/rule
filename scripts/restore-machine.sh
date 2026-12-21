#!/usr/bin/env bash
# 换机一键恢复：rule/skill/agent_KB 三仓 + skill 链 + KB 钩子 + MCP 注册 + bot 编制（卡需人按）
# 用法: bash scripts/restore-machine.sh [--dry-run]
set -uo pipefail
DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1
run(){ if [ $DRY = 1 ]; then echo "DRY: $*"; else eval "$@"; fi; }
RULE="$(cd "$(dirname "$0")/.." && pwd)"; SKILL="$RULE/../skill"; KB="$RULE/../agent_KB"

say(){ echo "▶ $*"; }
chk(){ command -v "$1" >/dev/null 2>&1 && echo "  ok $1" || NEED_SYS+=("$2"); }
NEED_SYS=()
say "1. 依赖检查"; chk git git; chk uv 'uv（https://docs.astral.sh/uv/）'; chk node node; chk brew brew
[ ${#NEED_SYS[@]} -gt 0 ] && { echo "  缺：${NEED_SYS[*]}——先装再重跑（系统级安装不代办）"; exit 1; }

say "2. 仓库定位"
for d in "$RULE" "$SKILL" "$KB"; do [ -d "$d/.git" ] && echo "  ok $d" || echo "  缺 $d → git clone 对应 github.com/marui110 仓到 ~/Documents/我的代码/"; done

say "3. KB 钩子与索引"
run "python3 '$KB/scripts/install-kb-hooks.py'"
run "python3 '$KB/scripts/install-kb-daily.sh'"

say "4. skill 链（规范源=skill 仓 global/，聚合 ~/.agents，再走角色 sync）"
D=$([ $DRY = 1 ] && echo "--dry-run" || echo "")
run "python3 '$RULE/scripts/restore-links.py' --skill-root '$SKILL' $D"
run "python3 '$RULE/scripts/sync-role-skills.py' --apply"
run "python3 '$SKILL/scripts/skill-audit.py'"

say "5. MCP 注册（合并写 ~/.claude.json，已有键跳过）"
run "python3 '$RULE/scripts/restore-mcp.py' --canonical '$RULE/mcp/canonical.json' $D"

say "5.5 ateng-rag 四面配置与挂载提示（幂等，详见 mcp/ateng-rag.json）"
run "python3 '$RULE/scripts/restore-ateng-rag.py' $D"

say "6. bot 编制（Orca 安全设计：创建卡必须人按，此处逐条打印命令）"
python3 - "$RULE/bots/manifest.json" <<'PY'
import json,sys
for b in json.load(open(sys.argv[1]))['bots']:
    if b['name']=='个人助理': continue
    print(f"  orca bot create --offer --name '{b['name']}' --agent {b['agent']}   # SOUL 用 bots/{b['name']}/SOUL.md 覆盖")
PY

say "7. bot 技能装载（主副本 rule/skills → 各 bot skills/ + .claude/.agents 软链；须在 bot 建好后跑）"
run "python3 '$RULE/scripts/restore-bot-skills.py' $D"

# 办公文件编辑铁律钩子（Word/PPT/Excel 写入前查占用＋备份＋主人改动区拦截）
run "python3 '$RULE/scripts/install-office-guard.py'"

# SOUL 公共条款由共享真相源渲染（改条款只改 rule/global/shared-clauses.md）
run "python3 '$RULE/scripts/render-souls.py' --apply --mirror-homes"
# 技能使用埋点：两周后用 skill-usage-report.py 按热度裁剪（数据 ~/.orca/skill-usage.jsonl）
run "python3 '$RULE/scripts/skill-usage-report.py' --days 14 || true"

# 每宿主技能核心清单（claude/cursor 用 host-core.json，grok 用更小的 host-core.grok.json）
run "python3 '$RULE/scripts/apply-host-skill-core.py' --hosts '$HOME/.claude/skills' '$HOME/.cursor/skills' --apply"
run "python3 '$RULE/scripts/apply-host-skill-core.py' --core-file '$RULE/skills/host-core.grok.json' --hosts '$HOME/.grok/skills' --apply"

# 规则面镜像（grok-build 源 → ~/.cursor/rules）＋上下文预算体检
run "cp -f '$RULE'/global/grok-build/*.mdc '$HOME/.cursor/rules/'"
run "python3 '$RULE/scripts/apply-grok-skill-ignore.py'"   # Grok 清单是多根并集，须按名字 ignore
run "python3 '$RULE/scripts/skill-budget-check.py' --quiet"

say "8. 人工清单"
cat <<'MAN'
  [ ] sudo ln -sfn "/Applications/Grok Build.app/Contents/Resources/app/bin/grok-build" /usr/local/bin/grok-build
  [ ] sudo ln -sfn "/Applications/Grok Build.app/Contents/Resources/app/bin/code" /usr/local/bin/code   # 兼容旧命令名
  [ ] cursor-agent login；claude /login；Orca 登录；gh auth login
  [ ] CC Switch 内填供应商 key（见 rule/bots/credentials.md 表）；新版密钥落点在 ~/.grok/build-desktop/byok.json
  [ ] 按上面输出的命令逐张按 Create 建 bot，再把 bots/<名>/SOUL.md 复制进 ~/.orca/bots/<目录>/
  [ ] 联通资料：整目录从原机/网盘搬到 ~/Documents/联通资料 后跑 kb-external-scan.py scan
MAN
N=$(python3 -c "import json;print(len(json.load(open('$RULE/bots/manifest.json'))['bots']))")
echo "完成。校验：$N bot SOUL 在位、各 bot skills 数＝skill-sets.json 条目数、mcp 计数按 canonical、kb-retrieve 冒烟一问、skill-audit 无新漂移。"
