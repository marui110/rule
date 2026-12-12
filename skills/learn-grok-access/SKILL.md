---
name: learn-grok-access
description: 访问 learn.grok.com（Grok University / SpaceXSI 学习站）的可用路径与已知网络限制。任何 bot 要读该站课程时用本技能，别用 curl。
source: 本机实测 2026-12-12
---

# 怎么访问 learn.grok.com

## 关键事实（实测）
- **curl／Python 直连失败**：`learn.grok.com` 本机 DNS 被 sinkhole 到 `173.252.88.67`（Facebook 段），`grok.com` 连接超时；DoH（1.1.1.1／8.8.8.8）也无返回。普通站点正常（example.com 200／0.9s）。
- **两条可用路径**：
  1. `chrome-devtools` MCP（本机 Chrome 可达，页面已渲染，可读全文）——首选。
  2. `firecrawl-mcp`（云端可达，但该站是 Ember SPA，`firecrawl_scrape` 只拿到壳，需 `waitFor` 仍不如 Chrome 稳）。

## 用 Chrome 抓课程正文的标准动作
1. `new_page` 或 `navigate_page` 到目标 URL，等 2–3 秒让 Ember 渲染。
2. `evaluate_script` 取 `(document.querySelector('main')||document.body).innerText`；要控 token 就只取 `h1..h4,p,li` 的文本并去重截断。
3. 目录：`https://learn.grok.com/catalog`；筛选参数 `?labels=["Product area"]&values=["Grok Bot"]`（Grok Bot 12／Grok Build 7／AI Fluency 3）。
4. 数据结构走 `POST /graphql`（持久化查询 token + `variables.slug`），响应里 `CourseGroupBySlug.courses[0]` 有 `freeWithRegistration`、`sampleLesson` 等；**课程需免费注册登录后才出节次列表**。

## 22 门课清单（2026-12-12）
**AI Fluency（3）**：AI Adoption Maturity Model（Article）／AI Durable Skills Framework（Article）／AI Foundations（eLearning，7 节）
**Grok Bot（12）**：Getting Started With Grok Bot in 5 Steps（Article）／Grok Bot Best Practices（Article）／Introduction to Grok Bot（eLearning）／Grok Bot for Marketing（eLearning）／Meet Grok Bot: Your Team of AI Agents／Grok Bot for Admins／Grok Bot for Customer Support／Grok Bot for Enterprise Teams／Grok Bot for Financial Services／Grok Bot for GTM／Ship Code at Scale with Grok Bot and Cursor／SpaceXSI for Higher Education（以上均为 Recorded webinar）
**Grok Build（7）**：Getting Started With Grok Build（eLearning）／Coding Agents（eLearning）／Directing Agents（eLearning）／Cloud Agents and Automations／Grok Build for Admins／Model Selection and Token Efficiency／Rules, Skills, and MCPs（webinar）

## 登录后取全文的最快路径（2026-12-12 实测）
在已登录的 Chrome 页面里执行同源 fetch，**一次拿到整门课的结构化正文**，无需逐节点页面：

```js
await fetch('/learn/courses?slug=<slug>&clientSlug=', {credentials:'include'})
```
- 返回 JSON:API 形态：`courseGroups`（标题、简介、customFields.lessons/product-area）、`sections`、`lessons`、`texts`（`body` 为 HTML 正文，按 `lesson` 字段关联）、`articles`（Article 类课程用这个键）、`videos`、`quizzes`。
- **注意键名差异**：eLearning 正文在 `texts`，Article 正文在 `articles`；只按 `lessons[].texts` 取会漏掉 Article。
- 抓下来的 `scripts` 字段全为空 → **webinar 只有 Session notes（课方要点），没有逐字稿**，不要当成讲稿引用。
- 一次循环 22 个 slug、每次隔 350ms 即可，产物存盘再离线清洗（HTMLParser 去标签→markdown）。

全量产物：`agent_KB/inbox/grok-university-2026-12/`（22 个 md + `_digests.md` 索引，约 30.6 万字）。

## 权限边界
- **4 篇 Article 公开全文可读**（已转成技能：`grok-bot-operating-patterns`、`ai-adoption-and-durable-skills`）。
- **eLearning 与 webinar（共 18 门）需登录**：游客只能看到简介、适用对象与节数，拿不到节次列表与视频／文稿。要"一节不落"必须先在 Chrome 里登录该站账号（免费注册）。
- 不要用他人凭据做越权抓取；需要主人自己登录或授权。