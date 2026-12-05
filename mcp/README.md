# MCP 跨 Agent 同步

各 Agent 的 MCP 配置格式不同，本目录用 **canonical JSON** 做中转，再转换成各平台格式。

## 数据源

| 角色 | 路径 |
|------|------|
| Canonical（Git 镜像 / 备份） | `mcp/canonical.json` |
| 本地密钥（不进 Git） | `mcp/secrets.local.json` |
| 导入源 Grok Build | `~/.cursor/mcp.json` |
| 入口脚本 | `scripts/sync-global-mcp.py`（无 `.sh` 包装） |

## 部署目标

本机 agent：**Grok Build** · **Claude Desktop**。

| Agent | 路径 | 格式说明 |
|-------|------|----------|
| Grok Build | `~/.cursor/mcp.json` | `{ "url" }` 或 `{ "command", "args" }` |
| Claude Desktop | `~/.claude/mcp.json` | `{ "mcpServers": { "type": "http\|stdio", ... } }`（合并写入，保留设置页里自己加的项） |

## 用法

```bash
# 从 Grok Build 导入到 canonical，再部署到全部 Agent
python3 ~/Documents/我的代码/rule/scripts/sync-global-mcp.py --import

# 仅按 mcp/canonical.json 部署（不改 canonical）
python3 ~/Documents/我的代码/rule/scripts/sync-global-mcp.py
```

> 2026-11-01 起 `.sh` 包装脚本已删除，直接用 Python 入口。

## 新增 MCP

1. 编辑 `mcp/canonical.json`（推荐，便于 Git 备份），或在 Grok Build 中添加后 `--import`
2. 需要密钥时写入 `mcp/secrets.local.json`（已 `.gitignore`）
3. 运行 `python3 scripts/sync-global-mcp.py`

### canonical 示例

```json
{
  "mcpServers": {
    "vercel": {
      "transport": "http",
      "url": "https://mcp.vercel.com"
    },
    "chrome-devtools": {
      "transport": "stdio",
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest", "--no-usage-statistics"]
    }
  }
}
```

### 当前已备份服务器

| Name | 说明 |
|------|------|
| `vercel` | Vercel HTTP MCP |
| `supabase` | Supabase HTTP MCP |
| `firecrawl-mcp` | Firecrawl stdio（密钥在 secrets.local） |
| `chrome-devtools` | [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp)（`npx chrome-devtools-mcp@latest`） |
| `context-mode` | [mksglu/context-mode](https://github.com/mksglu/context-mode)（`npx context-mode`；配套 skill `context-mode` / `ctx-*`） |

## 注意

- Claude Desktop 的 MCP 存在 `~/.claude/mcp.json`，同步时按 server 名合并，不会覆盖你手动加的项
- Claude Desktop 里 OAuth 类 MCP（如 Vercel）需在 app 内单独登录一次
- `~/.cursor/mcp.json` 若被 root 占用（历史上 sudo 写过）会写入失败；先 `sudo chown rui:staff ~/.cursor/mcp.json`
- 本地密钥（如 `FIRECRAWL_API_KEY`）**不放** `mcp/canonical.json`，放 `mcp/secrets.local.json`。同步时自动注入对应 server 的 `env`
- `chrome-devtools` 默认带 `--no-usage-statistics`；需要完整浏览器调试时确保本机已装 Chrome
- `context-mode` skill 依赖同名 MCP；重装 skill 后跑一次 `python3 scripts/sync-global-mcp.py`