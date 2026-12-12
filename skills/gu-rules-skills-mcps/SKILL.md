---
name: gu-rules-skills-mcps
description: Grok University《Rules, Skills, and MCPs》(Recorded webinar／Grok Build) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/rules-skills-and-mcps.md。
source: learn.grok.com/courses/rules-skills-and-mcps（2026-12-12 登录后全文抓取）
---

# Rules, Skills, and MCPs｜逐节干货

- Recorded webinar｜Grok Build｜全文：`agent_KB/inbox/grok-university-2026-12/rules-skills-and-mcps.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  * 类型：Recorded webinar｜领域：Grok Build

## 课程简介

## Session notes
    · Key takeaways
  * Rules apply at three levels. Team rules are typically set by an admin for things everyone must follow, such as security practices. Project rules live in the repo's .cursor folder. User rules hold pers
  * Rules are always on, so keep them short. Rules sit in context on every prompt and carry overhead, so limit them to mandatory items. If the agent ignores a rule, iterate on it; asking the agent to writ
  * Skills load on demand, so they can be verbose. The agent decides when a skill applies. Give skills working examples and link to markdown docs instead of copying them in. Don't add skills freely: a rar
  * Skills travel between coding agents. They are portable across Cursor, Grok Build, Claude Code, and Codex. Skills copied into the .cursor folder work out of the box, and a create-skill skill makes new 
  * Hooks always run. They fire on lifecycle events such as a file edit or a shell command, and can format code, block secrets, or run npm audit. This moves review work earlier so continuous integration (
  * MCP servers give the agent your tools. Connect GitHub to act on pull request comments, plus ticketing and Slack. The presenter's biggest win is observability: with Grafana or Sentry and the code base,
  * Plan up front so long builds don't stall. Plan mode asks its clarifying questions before the build, and a brief spec brings more questions. His user rules make the agent keep an implementation plan, m
  * Standards are what make results repeatable. The live build came out almost identical to his earlier run. Without the rules and skills, he says each run would produce a different app, possibly in a dif
