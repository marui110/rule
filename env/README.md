# 跨 Agent 运行时环境统一

## Canonical

| 工具 | 路径 |
|------|------|
| Python | uv 托管：`~/.local/bin/python3` → `~/.local/share/uv/python/cpython-3.13-macos-aarch64-none`（当前 3.13.18） |
| uv | Homebrew：`/opt/homebrew/bin/uv` |
| Node.js | Homebrew：`/opt/homebrew/bin/node` |
| PATH | `~/.local/bin` → `/opt/homebrew/bin` → `/usr/local/bin` → 系统路径 |

`terminal.integrated.env.osx` 仅同步 PATH，不写入代理变量。

配置源：`env/canonical.json`

安装 / 升级 uv Python：

```bash
/opt/homebrew/bin/uv python install 3.13 --default
# 或装最新：/opt/homebrew/bin/uv python install <version> --default
```

## 部署目标

| 目标 | 写入位置 | 说明 |
|------|----------|------|
| Grok Build | `~/Library/Application Support/Cursor/User/settings.json` | `terminal.integrated.env.osx` + `python.defaultInterpreterPath` + node 路径 |
| 登录 shell | `~/.zprofile` | 受管 PATH 块 |
| Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json`（同时兼容 `Claude-3p`） | 每个 stdio MCP server 的 `env.PATH` |
| Claude Code | `~/.claude/settings.json` | `env.PATH` |

### Claude Desktop / Grok Build 统一使用 uv Python 与 Homebrew Node

`python3` 解析到 uv 托管的 3.13，`uv` 与 `node` 解析到 Homebrew。Claude Desktop 是 GUI 应用，不读取 `~/.zprofile`，因此同步脚本直接把 PATH 写入 MCP server 的 `env` 和 `~/.claude/settings.json`；Grok Build 则写入 `terminal.integrated.env.osx` 与解释器键。

项目内的 `uv run` 仍按项目的 `.python-version` 与 `pyproject.toml` 选择解释器；如果要强制只用 uv 托管版本，在项目 `pyproject.toml` 加：

```toml
[tool.uv]
python-preference = "only-managed"
```

## 用法

```bash
/Users/rui/.local/bin/python3 ~/Documents/我的代码/rule/scripts/sync-global-env.py
```

> 2026-11-01 起 `.sh` 包装脚本已删除，直接用 Python 入口。改完 `env/canonical.json` 跑一次即可。