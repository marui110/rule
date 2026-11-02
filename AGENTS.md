# Agent 指令

本机 agent / IDE：**Cursor** · **WorkBuddy** · **DeepSeek Harness**（Claude Code / Codex / VS Code Copilot / CC Switch / Trae 已移除）。

| 层级 | 路径 |
|------|------|
| 全局（跨项目） | `~/.cursor/rules/global-*.mdc`（见 `global-agent-manifest.mdc`） |
| 全局 Skills（运行时 canonical） | `~/.agents/skills/` → Cursor / WorkBuddy symlink；dsh 原生读取 |
| **Skill 生效范围** | `~/.agents/skills/` 当前 **69 个**（2026-11-01 精简，原 202 个已停用删除） |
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

**维护方式：全手动（2026-11-01 起同步脚本已全部删除）**

本仓不再提供 `sync-global-*.sh`、`daily-sync*.sh` 与定时任务。改完本仓内容后，按下表手动落地：

| 改了什么 | 怎么生效 |
|----------|----------|
| `global/cursor/*.mdc` | `cp global/cursor/*.mdc ~/.cursor/rules/`（Cursor 直接读这里） |
| `commands/*.md` | `cp commands/*.md ~/.cursor/commands/` |
| `agents/agent-standards-skill.md` | `cp agents/agent-standards-skill.md ~/.agents/skills/global-agent-standards/SKILL.md`；同一份内容再 `cp agents/agent-standards-skill.md ~/.dsh/AGENTS.md` |
| 新增 skill | `npx skills add <owner/repo> -g -y`（装进 `~/.agents/skills/`），再 `ln -sfn ~/.agents/skills/<name> ~/.cursor/skills/<name>` 与 `~/.workbuddy/skills/<name>` |
| MCP | 手改 `~/.cursor/mcp.json` 与 `~/.workbuddy/mcp.json`，字段参考 `mcp/canonical.json`；细则 `mcp/README.md` |

运行时环境（已固化，无需再同步）：Python → `~/.local/bin/python3`（uv，3.15.0）；Node → `/opt/homebrew/bin/node`。详见 `env/README.md`。

MCP 备份源：`mcp/canonical.json`（含 `chrome-devtools` 等）。细则：`mcp/README.md`。

## UI Skills

`~/Documents/code/` 下所有项目的 UI 任务：

1. `npx ui-skills start` 或读 `ui-skills-root`
2. 再加载选出的 skill（≤3）
3. 细则见 `global-ui-skills.mdc`

更新上游 skill：

```bash
npx skills add ibelick/ui-skills -g -y    # 装进 ~/.agents/skills/
npx skills update -g                      # 全量更新已装 skill
```

装完后想给 Cursor / WorkBuddy 用，需要自己补链接：

```bash
ln -sfn ~/.agents/skills/<name> ~/.cursor/skills/<name>
ln -sfn ~/.agents/skills/<name> ~/.workbuddy/skills/<name>
```

> 定时任务（LaunchAgent `com.user.agent-standards-daily-sync`）、`scripts/daily-sync.sh`、
> `~/Library/Logs/agent-standards-sync/` 已于 2026-11-01 全部删除，不再自动同步。

## Skills 自进化

- codeskill 权威源：`~/Documents/code/skill/codeskill/`（含 `evolve-skills`）
- ui-skills：`~/Documents/code/skill/ui-skills/skills/`
- 运行时：`~/.agents/skills/` → Cursor / WorkBuddy symlink（dsh 原生读）
- Git 镜像：`~/Documents/code/skill/global/`
- Meta skill：`evolve-skills`
- 规则：`global-skills-evolution.mdc`
- 用户纠正 / 重复踩坑 → 读 `evolve-skills` → 改对应权威源 → 手动 `cp` 落地（见上表）

## 个人知识库

- 根目录：`/Users/rui/Documents/code/agent_KB`
- 协议：`/Users/rui/Documents/code/agent_KB/AGENTS.md`（唯一行为源）
- 本项目页：`/Users/rui/Documents/code/agent_KB/projects/rule.md`
- 写入：仅 `inbox/`；正式区需用户确认晋升
- 工具备份 / Cursor 自动挂接：`agent_KB/`（本仓）+ `scripts/hook-project.sh`
- 新业务仓：`~/Documents/code/agent_KB/scripts/hook-project.sh <dir>` 创建完整 `AGENTS.md`
- 安装自动 hook：`~/Documents/code/agent_KB/scripts/install-cursor-auto-hook.sh`

工具与模板：`agent_KB/scripts/`、`agent_KB/templates/`。