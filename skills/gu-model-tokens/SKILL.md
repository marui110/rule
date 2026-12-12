---
name: gu-model-tokens
description: Grok University《Model Selection and Token Efficiency》(Recorded webinar／Grok Build) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/model-selection-token-efficiency.md。
source: learn.grok.com/courses/model-selection-token-efficiency（2026-12-12 登录后全文抓取）
---

# Model Selection and Token Efficiency｜逐节干货

- Recorded webinar｜Grok Build｜全文：`agent_KB/inbox/grok-university-2026-12/model-selection-token-efficiency.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  * 类型：Recorded webinar｜领域：Grok Build

## 课程简介

## Session notes
    · Key takeaways
  * You pay for tokens in and out of the model. Agent actions such as reading files and running grep are largely free. Output tokens cost more than input and include the model's reasoning, and provider ca
  * Start a new chat for each task. The model remembers nothing between turns, so the harness feeds it the context again each time. Near the context limit the agent compacts, and a chat kept for months lo
  * No one model wins everything. As of the recording, the presenter uses cost-effective models such as Grok 4.7 or Composer 2.5 for everyday and well-scoped work. He saves expensive models such as Fable 
  * Raise effort only when it pays. Above high, returns diminish; in the evals shown, extra high added nothing over high, and max cost about $13 per task for about the same score as high.
  * Fast mode doesn't make the model faster. It moves your request up the queue, which only shortens the time to the first token, and on some Anthropic and GPT models can cost two to five times more. Use 
  * The Cursor router picks the model for you. Balance is the recommended mode. Admins can set a soft default (new chats start on the router) or a hard default (locked to the router) for teams or groups.
  * Plan your shot and ground the prompt. Name files, line numbers, and error types, keep to one task per turn, define done with tests or success criteria, and paste only the log lines you need. In the pr
  * Keep standing context small. Rules are sent on every turn, so keep them short. Prefer skills for elaborate workflows, because the agent reads a skill only when it's relevant. Prune Model Context Proto
  * Use side chats and pointers to protect context. A side chat asks a question with the parent's context without interrupting it or adding to its window, and an @-mentioned chat arrives as a pointer, not
