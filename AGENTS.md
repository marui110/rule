# Agent 指令

本机 agent / IDE：**Cursor** · **WorkBuddy** · **DeepSeek Harness**（Claude Code / Codex / VS Code Copilot / CC Switch / Trae 已移除）。

| 层级 | 路径 |
|------|------|
| 全局（跨项目） | `~/.cursor/rules/global-*.mdc`（见 `global-agent-manifest.mdc`） |
| 全局 Skills（运行时 canonical） | `~/.agents/skills/` → Cursor / WorkBuddy symlink；dsh 原生读取 |
| **Skill 生效清单** | `skills/keep.txt`（白名单，当前 69 个）· `skills/ignore.txt`（黑名单）· 停用项在 `~/.agents/skills.disabled/`；见 `skills/README.md` |
| Git 全量镜像 | `~/Documents/code/skill/global/` |
| 场景路由 / 目录 | `~/Documents/code/skill/SKILL_ROUTER.md`、`SKILLS_INDEX.md` |
| codeskill 权威源 | `~/Documents/code/skill/codeskill/`（含 `evolve-skills`） |
| UI Skills（ibelick） | `~/Documents/code/skill/ui-skills/` → `ui-skills-root` 等；规则 `global-ui-skills.mdc` |
| 全局规范入口（一份源两处落地） | `agents/agent-standards-skill.md` → `~/.agents/skills/global-agent-standards/SKILL.md`（WorkBuddy/Cursor 用户级 skill）+ `~/.dsh/AGENTS.md`（DeepSeek Harness 全局指令） |
| Agent 项目脚手架 | `global-agent-project-structure.mdc`（新建 Agent 编排项目时） |
| 规则镜像（本仓库） | `global/cursor/` |
| Slash 命令（本仓库） | `commands/*.md` → `~/.cursor/commands` |
| 本项目 | `project/.cursor/rules/*.mdc` |

本地规则优先于全局。命中意图时**自动**读对应 skill（见 `SKILL_ROUTER.md` / `global-agent-workflow`）。

**同步所有 Agent + 本仓库：**

```bash
~/Documents/code/rule/sync-global-agent-standards.sh
```

canonical（`~/.agents/skills`）如果因为历史迁移出现悬空 symlink，脚本会先用 Git 镜像
`~/Documents/code/skill/global/` 的真实副本自愈（`seed` 步骤），再往外发 symlink。
镜像里多出来的目录默认只告警不删；确认要清理时用 `sync-global-agent-standards.sh --prune-mirror`。

**同步 Slash 命令（Cursor）：**

```bash
~/Documents/code/rule/sync-global-commands.sh
```

**同步 MCP（canonical → Cursor / WorkBuddy；dsh 走自身设置页）：**

```bash
~/Documents/code/rule/sync-global-mcp.sh --import   # 先从 Cursor 导入再部署
~/Documents/code/rule/sync-global-mcp.sh            # 仅按 mcp/canonical.json 部署
```

备份源：`mcp/canonical.json`（含 `chrome-devtools` 等）。细则：`mcp/README.md`。
**统一 Python / Node 运行时：**

```bash
~/Documents/code/rule/sync-global-env.sh
```

- Python → uv：`~/.local/bin/python3`（当前 3.15.0）
- Node.js → Homebrew（`/opt/homebrew/bin/node`）
- 详见 `env/README.md`

## UI Skills

`~/Documents/code/` 下所有项目的 UI 任务：

1. `npx ui-skills start` 或读 `ui-skills-root`
2. 再加载选出的 skill（≤3）
3. 细则见 `global-ui-skills.mdc`

更新：

```bash
# 手动立刻更新上游 + 部署到各 Agent
~/Documents/code/rule/daily-sync-agent-standards.sh

# 或分步
npx skills add ibelick/ui-skills -g -y   # 可选；日常由 daily-sync 经 .git-upstream 更新 skills/
~/Documents/code/rule/sync-global-agent-standards.sh
```

**定时（每天 09:00）**：LaunchAgent `com.user.agent-standards-daily-sync`  
- 脚本：`~/Library/Application Support/agent-standards-sync/daily-sync.sh`（权威源 `scripts/daily-sync.sh`）  
- 会先拉 ui-skills 上游 / skill monorepo，再跑全量 sync  
- 安装/重载：`~/Documents/code/rule/scripts/install-daily-sync.sh`  
- 若后台报 `Operation not permitted`：给 `/bin/bash` 开「完全磁盘访问权限」  
- 日志：`~/Library/Logs/agent-standards-sync/`

## Skills 自进化

- codeskill 权威源：`~/Documents/code/skill/codeskill/`（含 `evolve-skills`）
- ui-skills：`~/Documents/code/skill/ui-skills/skills/`
- 运行时：`~/.agents/skills/` → Cursor / WorkBuddy symlink（dsh 原生读）
- Git 镜像：`~/Documents/code/skill/global/`
- Meta skill：`evolve-skills`
- 规则：`global-skills-evolution.mdc`
- 用户纠正 / 重复踩坑 → 读 `evolve-skills` → 改对应权威源 → 跑同步脚本

## 个人知识库

- 根目录：`/Users/rui/Documents/code/agent_KB`
- 协议：`/Users/rui/Documents/code/agent_KB/AGENTS.md`（唯一行为源）
- 本项目页：`/Users/rui/Documents/code/agent_KB/projects/rule.md`
- 写入：仅 `inbox/`；正式区需用户确认晋升
- 工具备份 / Cursor 自动挂接：`agent_KB/`（本仓）+ `scripts/hook-project.sh`
- 新业务仓：`~/Documents/code/agent_KB/scripts/hook-project.sh <dir>` 创建完整 `AGENTS.md`
- 安装自动 hook：`~/Documents/code/agent_KB/scripts/install-cursor-auto-hook.sh`（同步脚本也会部署）

工具与模板：`agent_KB/scripts/`、`agent_KB/templates/`。