# 凭据与登录态清单（只记位置与验证法，值严禁入库）

| 凭据 | 位置/形态 | 新机验证与获取 |
|---|---|---|
| Orca 账号（bot tools 的 vercel/supabase 代理 token 随登录态） | `~/.orca/`（应用态） | 装 Orca 并登录；`orca bot tools` 出现 vercel/supabase 即通 |
| Claude Code OAuth | 系统钥匙串（`~/.claude/.credentials.json` 不存在，实测） | `claude` 内 `/login`；验证：新会话不报未登录 |
| cursor-agent CLI | 本机未见于 `~/.local/share/cursor-agent` 明文（仅 versions 目录），疑钥匙串 | `cursor-agent status`；未登录则 `cursor-agent login`（浏览器 OAuth） |
| Grok Build IDE | `~/.cursor/cli-config.json` 等应用态 | 装 Grok Build.app（Cursor 换皮，见 KB 判定页）；首次启动自动建 `~/.cursor` |
| cc-switch 供应商 API Key | `~/.cc-switch/cc-switch.db`（值不导出） | 新机重建：CC Switch UI 逐家填——魔搭 AccessToken(去 ms- 前缀)/OpenCode Zen key/百炼保留行；NVIDIA 已裁不接 |
| GitHub (gh + git push) | `~/.config/gh/hosts.yml`（含 OAuth token，勿拷贝明文进仓） | `gh auth login`；git 身份逐仓已配（rule/skill=marui110/Rui 见各仓 config） |
| firecrawl | keyless MCP，无需凭据 | `firecrawl_search` 冒烟一问（creditsUsed 有数即通） |
| 钉钉/Copilot 等 | 各应用自管登录态 | 按需登录 |
