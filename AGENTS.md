# Agent 指令

本机 agent / IDE：**Grok Build** · **Claude Desktop** · **Claude Code（Orca 内使用，全局入口 `~/.claude/CLAUDE.md`＝五规镜像，KB 钩子挂 `~/.claude/settings.json`）**（Codex / VS Code Copilot / CC Switch / Trae / DeepSeek Harness 镜像已移除）。2026-12-13 修正：原文曾把 Claude Code 误列"已移除"，致五规在 Claude 面漏挂多日。

| 层级 | 路径 |
|------|------|
| 全局（跨项目） | `~/.cursor/rules/global-*.mdc`（见 `global-agent-manifest.mdc`） |
| 全局 Skills（运行时 canonical） | `~/.agents/skills/` → Grok Build / Claude Desktop symlink |
| **Skill 生效范围** | `~/.agents/skills/` 按角色精选（见 `skill/roles/`）；全量镜像仍在 `skill/global/`（~203）。同步：`python3 scripts/sync-role-skills.py --apply` |
| Git 全量镜像 | `~/Documents/我的代码/skill/global/` |
| 场景路由 / 目录 | `~/Documents/我的代码/skill/SKILL_ROUTER.md`、`SKILLS_INDEX.md` |
| codeskill 权威源 | `~/Documents/我的代码/skill/codeskill/`（含 `evolve-skills`） |
| UI Skills（ibelick） | `~/Documents/我的代码/skill/ui-skills/` → `ui-skills-root` 等；规则 `global-ui-skills.mdc` |
| 全局规范入口（一份源一处落地） | `agents/agent-standards-skill.md` → `~/.agents/skills/global-agent-standards/SKILL.md`（Claude Desktop/Grok Build 用户级 skill） |
| Agent 项目脚手架 | `global-agent-project-structure.mdc`（新建 Agent 编排项目时） |
| 规则镜像（本仓库） | `global/grok-build/` |
| Slash 命令（本仓库） | `commands/*.md` → `~/.cursor/commands` |
| 本项目 | `project/.cursor/rules/*.mdc` |

本地规则优先于全局。命中意图时**自动**读对应 skill（见 `SKILL_ROUTER.md` / `global-agent-workflow`）。

**维护方式：全手动（2026-11-01 起同步脚本已全部删除）**

本仓不再提供 `sync-global-*.sh`、`daily-sync*.sh` 与定时任务。改完本仓内容后，按下表手动落地：

| 改了什么 | 怎么生效 |
|----------|----------|
| `global/grok-build/*.mdc` | `cp global/grok-build/*.mdc ~/.cursor/rules/`（Grok Build 直接读这里） |
| `commands/*.md` | `cp commands/*.md ~/.cursor/commands/` |
| `agents/agent-standards-skill.md` | `cp agents/agent-standards-skill.md ~/.agents/skills/global-agent-standards/SKILL.md` |
| 新增 skill | `npx skills add <owner/repo> -g -y`（装进 `~/.agents/skills/`），再 `ln -sfn ~/.agents/skills/<name> ~/.cursor/skills/<name>` 与 `~/.claude/skills/<name>` |
| MCP | 手改 `~/.cursor/mcp.json` 与 `~/.claude/mcp.json`，字段参考 `mcp/canonical.json`；细则 `mcp/README.md` |

运行时环境（已固化，无需再同步）：Python → `~/.local/bin/python3`（uv 托管 3.13，当前 3.13.18）；uv → `/opt/homebrew/bin/uv`；Node → `/opt/homebrew/bin/node`。详见 `env/README.md`。

MCP 备份源：`mcp/canonical.json`（含 `chrome-devtools` 等）。细则：`mcp/README.md`。

## UI Skills

`~/Documents/我的代码/` 下所有项目的 UI 任务：

1. `npx ui-skills start` 或读 `ui-skills-root`
2. 再加载选出的 skill（≤3）
3. 细则见 `global-ui-skills.mdc`

更新上游 skill：

```bash
npx skills add ibelick/ui-skills -g -y    # 装进 ~/.agents/skills/
npx skills update -g                      # 全量更新已装 skill
```

装完后想给 Grok Build / Claude Desktop 用，需要自己补链接：

```bash
ln -sfn ~/.agents/skills/<name> ~/.cursor/skills/<name>
ln -sfn ~/.agents/skills/<name> ~/.claude/skills/<name>
```

> 定时任务（LaunchAgent `com.user.agent-standards-daily-sync`）、`scripts/daily-sync.sh`、
> `~/Library/Logs/agent-standards-sync/` 已于 2026-11-01 全部删除，不再自动同步。

## Skills 自进化

- codeskill 权威源：`~/Documents/我的代码/skill/codeskill/`（含 `evolve-skills`）
- ui-skills：`~/Documents/我的代码/skill/ui-skills/skills/`
- 运行时：`~/.agents/skills/` → Grok Build / Claude Desktop symlink
- Git 镜像：`~/Documents/我的代码/skill/global/`
- Meta skill：`evolve-skills`
- 规则：`global-skills-evolution.mdc`
- 用户纠正 / 重复踩坑 → 读 `evolve-skills` → 改对应权威源 → 手动 `cp` 落地（见上表）

## 个人知识库

- 根目录：`/Users/rui/Documents/我的代码/agent_KB`
- 协议：`/Users/rui/Documents/我的代码/agent_KB/AGENTS.md`（唯一行为源）
- 本项目页：`/Users/rui/Documents/我的代码/agent_KB/projects/rule.md`
- 写入：仅 `inbox/`；正式区需用户确认晋升
- 工具备份 / Grok Build 自动挂接：`agent_KB/`（本仓）+ `scripts/hook-project.sh`
- 新业务仓：`~/Documents/我的代码/agent_KB/scripts/hook-project.sh <dir>` 创建完整 `AGENTS.md`
- 安装自动 hook：`~/Documents/我的代码/agent_KB/scripts/install-cursor-auto-hook.sh`

工具与模板：`agent_KB/scripts/`、`agent_KB/templates/`。