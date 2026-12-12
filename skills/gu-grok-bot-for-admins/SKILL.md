---
name: gu-grok-bot-for-admins
description: Grok University《Grok Bot for Admins》(Recorded webinar／Grok Bot) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/grok-bot-for-admins.md。
source: learn.grok.com/courses/grok-bot-for-admins（2026-12-12 登录后全文抓取）
---

# Grok Bot for Admins｜逐节干货

- Recorded webinar｜Grok Bot｜全文：`agent_KB/inbox/grok-university-2026-12/grok-bot-for-admins.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  * 类型：Recorded webinar｜领域：Grok Bot

## 课程简介

## Session notes
    · Key takeaways
  * Thin clients, cloud execution, zero data retention. Desktop and mobile apps act as thin clients; bots execute in the cloud inside an isolated Linux VM per user while the agent harness calls models wit
  * Control tools, local access, and network egress up front. Admins reuse Grok Build’s MCP catalog, disable specific destructive MCP tools (such as delete actions in Google Drive), toggle local file exec
  * Layer deterministic hooks with model-based Auto-review. Team Rules inject standing policies into every bot’s system prompt, Auto-review evaluates responses, MCP calls, and computer actions before sens
  * Bootstrap VMs with your own security stack. Team setup scripts run at VM boot with admin-only secrets hidden from bots so you can install corporate VPNs or EDR agents like CrowdStrike, then bulk-resta
  * Audit both human and bot actions. Audit logs capture admin and user events, while OpenTelemetry auto-exports stream full bot prompts, responses, and MCP tool calls to your collector.
  * Roll out via pilot groups, then push default Team Bots. Enterprise plans keep Grok Bot off until enabled; start with a pilot or SCIM group (Grok Build seat holders already have access), partner with f
  * Team Bots separate shared channel memory from personal DM memory. In Slack channels a Team Bot updates shared memory; in direct messages or the Grok Bot app it keeps per-user memory and defaults to th
  * Measure automation level alongside spend. Usage analytics classify work by department and automation tier (unautomated Q&A, human-approved semi-automated, and fully automated routines), paired with te
