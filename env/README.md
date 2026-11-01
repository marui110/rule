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
| WorkBuddy / DeepSeek Harness | —（继承登录 shell） | 均为 GUI app，从 launchd 拿 PATH；改完 `~/.zprofile` 需重启 app 生效 |

## 用法

```bash
~/Documents/code/rule/sync-global-env.sh
```

也可随总同步脚本一起运行：

```bash
~/Documents/code/rule/sync-global-agent-standards.sh
```
