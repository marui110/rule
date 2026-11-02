# 跨 Agent 运行时环境统一

## Canonical

| 工具 | 路径 |
|------|------|
| Python | uv 托管：`~/.local/bin/python3` → `~/.local/share/uv/python/cpython-…`（当前 3.15.0） |
| Node.js | Homebrew：`/opt/homebrew/bin/node` |
| PATH | `~/.local/bin` → homebrew → 系统路径 |

`terminal.integrated.env.osx` 仅同步 PATH，不写入代理变量。

配置源：`env/canonical.json`

安装 / 升级 uv Python：

```bash
uv python install 3.15 --default --preview-features python-install-default
# 或装最新：uv python install <version> --default --preview-features python-install-default
```

## 部署目标

| 目标 | 写入位置 | 说明 |
|------|----------|------|
| Cursor | `~/Library/Application Support/Cursor/User/settings.json` | `terminal.integrated.env.osx` + python/node 解释器键 |
| 登录 shell | `~/.zprofile` | 受管 PATH 块 |
| WorkBuddy | `~/.workbuddy/app/app-config.json` → `bundledRuntime` | 关掉自带托管运行时，回落到系统检测（uv python 3.15 / Homebrew node） |
| DeepSeek Harness | 无需配置 | 启动时跑 `$SHELL -ilc` 读登录 shell 环境，自动跟随 `~/.zprofile` |

### WorkBuddy 使用 uv Python / 系统 Node

WorkBuddy 默认在 PATH 前面插自己的托管运行时（`~/.workbuddy/binaries/python/versions/3.13.12`、
`.../node/versions/22.22.2-6`），所以 `python3` / `node` 会解析到托管版本。关掉的办法：

```json
// ~/.workbuddy/app/app-config.json
"bundledRuntime": {
  "enabled": true,
  "tools": { "node": false, "python": false, "gitBash": true, "brokeredShell": true }
}
```

- 只关 `node` / `python`，保留 `gitBash` 与 `brokeredShell`（沙箱 shell 依赖它们）
- 关掉后走 `systemDetectionCache`：`~/.local/bin/python3`(uv 3.15.0) / `/opt/homebrew/bin/node`(26.x)
- 已装的两个托管版本**没有卸载**，想回退把 `false` 改回 `true` 即可
- 生效时机：新会话/重启 app；注意「安全中心 → 文件备份」开关会强制把 `bundledRuntime` 全部重置为启用

## 用法

```bash
python3 ~/Documents/code/rule/scripts/sync-global-env.py
```

> 2026-11-01 起 `.sh` 包装脚本已删除，直接用 Python 入口。改完 `env/canonical.json` 跑一次即可。
