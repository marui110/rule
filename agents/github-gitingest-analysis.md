# GitHub 链接 → gitingest 提取再分析（全局规范 · 2026-12-14 用户指令）

> 规则源：`~/Documents/我的代码/rule/agents/github-gitingest-analysis.md`  
> Cursor alwaysApply：`rule/global/grok-build/global-github-gitingest.mdc` → `~/.cursor/rules/`  
> 适用于：用户输入或任务材料中出现 `github.com` 仓库/路径链接，且需要**分析该项目**时。

## 强制流程

1. **识别**：材料中含 `https://github.com/...`（或 `http://` / `www.github.com`）仓库或子路径链接，且任务是理解 / 评估 / 对比 / 学习 / 接入该项目（非仅「打开这个 issue 链接」类单点跳转）。
2. **打开** [gitingest.com](https://gitingest.com)（或同等官方入口）。
3. **粘贴**完整 GitHub 链接 → 点击 **Ingest**。
4. **提取**返回的纯文本（目录树 + 文件内容摘要/正文）作为**分析依据**。
5. **再分析**：基于提取文本做结构、模块、依赖、入口、风险结论；回答须引用可核对的路径/文件名，禁止空口编造仓库结构。

## 参数

| 项 | 值 |
|----|-----|
| 触发域名 | `github.com`（含 `www.`） |
| 工具 | gitingest.com → Ingest |
| 产出 | 文本化仓库内容，供本地分析 |
| 优先 | 提取文本 > 仅凭 README 猜测 > 编造结构 |

## 边界 / 不适用

- **不适用**：链接只是参考脚注、不要求分析仓库；或用户已给出本地 clone 路径且明确「只看本地」——以本地为准，可跳过 gitingest。
- **私有仓 / 需登录**：gitingest 失败时如实说明，改请用户提供导出文本、本地路径或可访问镜像；不得假装已 ingest。
- **体量**：提取文本过大时先摘要目录与入口文件，再按需下钻；禁止整仓无差别灌入上下文。
- **密钥**：ingest 文本中的密钥/凭证不得写入 agent_KB 或提交 git。
- **网络**：gitingest 或 GitHub 不可达时声明阻塞，不编造文件树。

## 与其它规范

- 仍遵守回答标准五规（事实 / MLA / 拆解）；外部页面引用可用 MLA，仓库内路径用 `owner/repo:path`。
- 代码改动另受 `dev-governance-four-gates` 约束。
