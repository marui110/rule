---
name: gu-cloud-agents-and-automations
description: Grok University《Cloud Agents and Automations》(Recorded webinar／Grok Build) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/cloud-agents-and-automations-building-a-self-driving-codebase.md。
source: learn.grok.com/courses/cloud-agents-and-automations-building-a-self-driving-codebase（2026-12-12 登录后全文抓取）
---

# Cloud Agents and Automations｜逐节干货

- Recorded webinar｜Grok Build｜全文：`agent_KB/inbox/grok-university-2026-12/cloud-agents-and-automations-building-a-self-driving-codebase.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  * 类型：Recorded webinar｜领域：Grok Build

## 课程简介

## Session notes
    · Key takeaways
  * Plan locally, build in the cloud. Do the back-and-forth planning with a local agent, then hand the longer build phase to a cloud agent. Cloud agents fit tasks that are straightforward, non-ambiguous, 
  * Parallel agents don't collide while they work. Each cloud agent gets its own VM and fresh checkout, so you don't need Git worktrees even when tickets touch the same files. In the Q&A, overlap between 
  * Check the work before you merge. Cursor-hosted cloud agents record a video of themselves using the change and attach it to the PR. You can also take control of the VM, review the diff, or move the wor
  * Two security agents ship built in. A per-PR reviewer runs a set of preset checks plus your custom instructions on every PR, and can comment or send Slack messages if you grant it permission. A schedul
  * A custom automation has five parts. A trigger (a cron schedule, events from GitHub, Slack, Microsoft Teams, Sentry, Linear, or PagerDuty, or a webhook from anything else), instructions (tagging an exi
  * Crawl, walk, run. Start an automation by having it comment on what it finds. Once you trust its findings, let it open fix PRs, and chain automations together.
  * Set up the environment once per workspace. An admin has to enable cloud agents first. Then an agent-led setup works out dependencies and writes an update script that runs each time a VM starts. Secret
  * One task, one conversation. Start a new agent for each new task, since a long-running conversation costs more and performs worse. Don't split one task into several conversations to save money.
