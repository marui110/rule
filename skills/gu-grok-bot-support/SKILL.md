---
name: gu-grok-bot-support
description: Grok University《Grok Bot for Customer Support》(Recorded webinar／Grok Bot) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/grok-bot-for-customer-support.md。
source: learn.grok.com/courses/grok-bot-for-customer-support（2026-12-12 登录后全文抓取）
---

# Grok Bot for Customer Support｜逐节干货

- Recorded webinar｜Grok Bot｜全文：`agent_KB/inbox/grok-university-2026-12/grok-bot-for-customer-support.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  * 类型：Recorded webinar｜领域：Grok Bot

## 课程简介

## Session notes
    · Key takeaways
  * Grok Bot runs without you. Each bot has its own computer, so it keeps working when your laptop is closed. Routines are cron jobs or event-based triggers, and you create one by asking for it in plain c
  * Connect your stack, and build what's missing. Marketplace connectors cover tools such as Plain, Zendesk, Intercom, Slack, and Notion. If a connector doesn't exist, you can have Grok Bot spin up a clou
  * Crawl, walk, run toward replies. First have the bot read tickets and summarize the root issue. Next have it post draft replies as notes on the ticket for review. Let it reply to customers only once yo
  * Instructions in the knowledge base shape every reply. In the demo, the bot follows a written process on every run (read, look up knowledge, reply or hand off, act, leave a note). With no matching docs
  * It applies internal policy without leaking it. It refunded a customer inside the refund window and canceled the subscription in Stripe. It denied a customer outside the window with a vague reply that 
  * Keep a person in charge of the knowledge base. When an answer was missing, the bot recommended adding it rather than doing it alone. David says you probably want the final say there, since a wrong ent
  * The same knowledge base can answer teammates. An internal question-and-answer agent in Slack lets someone on the billing team ask for the internal refund procedure, which is not public information.
  * Start with one bot. The demo uses four bots (build, reply, alert, tune), but David recommends one generically named bot taught one workflow. Split into specialists when the scope grows or you need sev
  * Cost depends on how involved the loop is. His medium to complex tickets cost about $1 to $2 each. Batching simple tickets with a script brought them to about 20 cents each, compared with per-resolutio
