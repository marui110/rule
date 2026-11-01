---
name: global-agent-standards
description: 全局工程规范入口（Cursor global-*.mdc 的镜像）。改代码、改 UI、提交、新建项目、跨 Agent 同步前读本 skill 取规则路径与工作流；纯问答/闲聊不要加载。
---

# 全局 Agent 规范（WorkBuddy / Cursor / DeepSeek Harness 共用）

本机 agent 清单：**Cursor** · **WorkBuddy** · **DeepSeek Harness**（Claude Code / Codex / VS Code Copilot 已不在本机使用）。

## 规则路径（优先级：项目 > 全局）

| 角色 | 路径 |
|------|------|
| 全局规则（唯一真相） | `~/.cursor/rules/global-*.mdc` |
| 规则 Git 镜像 | `~/Documents/code/rule/global/cursor/` |
| Cursor 项目规则 | `<repo>/.cursor/rules/*.mdc` |
| 任意 agent 项目入口 | `<repo>/AGENTS.md`（WorkBuddy 也读 `CODEBUDDY.md`） |
| DeepSeek Harness 全局指令 | `~/.dsh/AGENTS.md`（本文件） |

## Skills 路径

| 角色 | 路径 |
|------|------|
| 运行时 canonical（唯一真相） | `~/.agents/skills/<name>/SKILL.md` |
| codeskill 权威源 | `~/Documents/code/skill/codeskill/<name>/` |
| ui-skills 权威源 | `~/Documents/code/skill/ui-skills/skills/<name>/` |
| Cursor | `~/.cursor/skills/`（symlink） |
| WorkBuddy | `~/.workbuddy/skills/`（symlink） |
| DeepSeek Harness | 原生读 `~/.agents/skills`（rank 500），无需部署 |
| Git 全量镜像 | `~/Documents/code/skill/global/<name>/` |
| 场景路由 / 全量目录 | `~/Documents/code/skill/SKILL_ROUTER.md`、`SKILLS_INDEX.md` |

**不要直接改** `~/.cursor/skills`、`~/.workbuddy/skills`（都是 symlink）；改 codeskill / ui-skills / `~/.agents/skills`，然后跑同步。

## 自动触发（命中意图先读 SKILL.md，同轮只 1 个 L1 主 skill）

| 意图信号 | 先加载 |
|----------|--------|
| 会话启动 / 不知用哪个 skill | `using-agent-skills` |
| 界面 / 去 AI 味 / 设计 | `ui-skills-root`（或 `npx ui-skills start`） |
| 修 bug | `systematic-debugging` → `test-driven-development` |
| 新功能 | `spec-driven-development` / `writing-plans` |
| 合入前审查 | `code-review-and-quality` |
| 写回 skill | `evolve-skills` |
| Vercel 部署 | `deploy-to-vercel` |

完整场景表：`~/Documents/code/skill/SKILL_ROUTER.md`。

## 工作流

- 项目本地规则（`AGENTS.md`、`.cursor/rules/`、README、package.json）优先于全局
- 非平凡改动：先 spec → 再实现 → 后验证
- A 计划：探索 → spec → 任务拆解 → 计划
- B 实现：TDD（红 → 绿 → 重构）+ 薄切片；UI 任务先 `ui-skills-root`
- C 审查：对照验收标准 → `code-review-and-quality` → 完成前验证
- G 治理：诊断 → 简化 → 验证（行为不变）

## 个人知识库（agent_KB）

- 根目录：`/Users/rui/Documents/code/agent_KB`
- 协议：`/Users/rui/Documents/code/agent_KB/AGENTS.md`（唯一行为源）
- 默认可写仅 `inbox/`；通用结论可同轮晋升 `memory/`；playbook / profile / 项目级须确认
- `~/Documents/code/` 下新建或打开未挂接仓库 → 先跑 `~/Documents/code/agent_KB/scripts/hook-project.sh <dir>`

## 同步

```bash
~/Documents/code/rule/sync-global-agent-standards.sh   # skills + rules + dsh AGENTS.md + agent_KB hook
~/Documents/code/rule/sync-global-commands.sh          # Cursor slash 命令
~/Documents/code/rule/sync-global-mcp.sh               # Cursor + WorkBuddy MCP
~/Documents/code/rule/sync-global-env.sh               # Python / Node 运行时
~/Documents/code/rule/daily-sync-agent-standards.sh    # 含上游拉取（每日 09:00 定时）
```
