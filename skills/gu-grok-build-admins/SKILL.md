---
name: gu-grok-build-admins
description: Grok University《Grok Build for Admins》(Recorded webinar／Grok Build) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/grok-build-for-admins.md。
source: learn.grok.com/courses/grok-build-for-admins（2026-12-12 登录后全文抓取）
---

# Grok Build for Admins｜逐节干货

- Recorded webinar｜Grok Build｜全文：`agent_KB/inbox/grok-university-2026-12/grok-build-for-admins.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  * 类型：Recorded webinar｜领域：Grok Build

## 课程简介

## Session notes
    · Key takeaways
  * Start with the baseline. Privacy mode (zero data retention) is on by default for enterprise. Connect Single Sign-On (SSO) and consider requiring it, turn on System for Cross-domain Identity Management
  * Team defaults are the floor; groups only add. When a user's team and groups disagree, the most permissive value wins: highest spend limit, union of models, loosest setting. So keep team defaults stric
  * Model cost is controlled at the variant level. Beyond turning providers and models on or off, admins can turn off thinking, fast, expanded-context, and high-effort variants. Effort levels on one model
  * Spend limits can be hard or soft. Hard limits cut users off. Soft limits send an alert. Percentage alerts warn earlier in the month. The Cursor router can be made the default for new agents to nudge p
  * Guardrails stack in layers. The run mode decides what needs approval. Auto-review is the recommended mode. The sandbox decides what can actually run and blocks network by default. Model Context Protoc
  * Cloud agents get their own controls. Repo access, conversation retention, network egress, and private networking. Self-hosting is available but adds overhead.
  * Grok Bot reuses the same governance. Shared plugins and MCP policies, network egress control, team rules that members can't turn off, and enforced auto-review.
  * Observability has several sources. The audit log covers admin and security events, hooks handle prompt-level logging, and OpenTelemetry, the admin application programming interface (API), and analytic
  * Automations can run under a service account so team-wide jobs don't drain one person's budget.
