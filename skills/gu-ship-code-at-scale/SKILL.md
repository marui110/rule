---
name: gu-ship-code-at-scale
description: Grok University《Ship Code at Scale with Grok Bot and Cursor》(Recorded webinar／Grok Bot) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/ship-code-at-scale-with-grok-bot-and-cursor.md。
source: learn.grok.com/courses/ship-code-at-scale-with-grok-bot-and-cursor（2026-12-12 登录后全文抓取）
---

# Ship Code at Scale with Grok Bot and Cursor｜逐节干货

- Recorded webinar｜Grok Bot｜全文：`agent_KB/inbox/grok-university-2026-12/ship-code-at-scale-with-grok-bot-and-cursor.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  * 类型：Recorded webinar｜领域：Grok Bot

## 课程简介

## Session notes
    · Key takeaways
  * Collapse two-day bug relays into 90-minute threads. When a triage bot validates and deduplicates a report, a repro Team Bot posts light/dark screenshots, and a designer catches an edge case in the sam
  * Climb the trust curve in three stages: explore, share, codify. Start with a personal Grok Bot to explore messy tasks on its sandboxed VM, publish it as a Team Bot once the workflow proves out, and cod
  * Add plain-English skills to lock in lessons learned. When Ryan’s Grafana repro bot first tried reproducing a bug against Grafana’s public playground, a one-line skill taught it to always build locally
  * Use Grok Bot for open-ended VM exploration; use BDK for eval-tested precision. Reproducing tricky VPN setups fits Grok Bot’s flexible Linux VM, while routing hundreds of daily alerts across 8+ microse
  * BDK acts like “Rails for Bots” on top of the Cursor SDK. It packages tools, skills, MCP and host connections, subagents, Slack/Teams channels, long-lived human-in-the-loop waits, secrets, and session 
  * Chain narrow specialists instead of one monolith. Pairing a repo-routing BDK bot with repo-specific reproduction bots scales cleanly across front-end, backend, and mobile repositories.
