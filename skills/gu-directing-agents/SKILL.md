---
name: gu-directing-agents
description: Grok University《Directing Agents》(eLearning／Grok Build) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/directing-agents.md。
source: learn.grok.com/courses/directing-agents（2026-12-12 登录后全文抓取）
---

# Directing Agents｜逐节干货

- eLearning｜Grok Build｜全文：`agent_KB/inbox/grok-university-2026-12/directing-agents.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  * 类型：eLearning｜领域：Grok Build

## 课程简介

## Choose the work you'll hand to your agents

## Name a recent win

## Find what you keep re-explaining
  > A rule is a short instruction the agent always follows, such as "Use the shared error format in every handler." A skill is a set of steps for a specific task, such as how your team creates a new API. You may also remind every agen

## Find a task in your backlog
  * More than 1 part. It touches at least 2 separate areas, such as a data change, a route, and a UI screen.
  * A tool outside your code. It needs an update in an issue tracker, doc, or changelog.
  * A clear finish line. You can verify the result with tests or a short checklist.
  > Skip a 1-line tweak that's too small to split. Skip an open-ended design spike with unanswered questions. A well-scoped task lets you test context, Model Context Protocol (MCP) servers, and parallel subagents.

## Try this
  * Write 1 sentence that names a win you've had with Grok Build and what made it work.
  * List 2 or 3 instructions you've given an agent more than once in the past week, and mark the one you repeat most.
  * Pick 1 backlog task that also needs work in a tool outside your code, such as a bug fix that also needs an issue tracker update.
  * Check that the instruction you marked applies to more than 1 task. If it applies to only 1, mark another instruction from your list.
  * Check that your backlog task has at least 2 parts you can describe separately, such as the code fix and the issue tracker update. If it has only 1 part, pick a bigger one.
  * Save your notes.

## Check what fills your agent's context window
  > You ask an agent about a bug, and it reads the wrong files, misses the one that matters, or loses track of a decision you made earlier in the chat. Often the agent didn't pull in the right context for the problem. When you can see

## Check what your agent holds in context

## Keep context small to keep answers sharp
  > More context doesn't always help. Too much context hurts how well the agent reasons. Unrelated files, logs, and old tasks force the agent to sort extra noise. Its answers then drift from what you asked.
  > Watch for 3 signs that a chat carries too much noise:
  * The agent contradicts a decision you already agreed on earlier in the thread.
  * It repeats a fix or command you already ruled out.
  * It edits files outside the part of the codebase you asked about.

## Let Grok Build compact context for you

## Read the context ring
  > Match what you see in Context Usage to the right fix:
  * Model Context Protocol (MCP) is large before your first prompt. Open Customize, click MCPs, and turn off servers this task doesn't need.
  * Conversation jumped after 1 or 2 questions. A broad question sent the agent scanning across the repository. Narrow your next prompt by mentioning specific files with @.
  * The ring is nearly full mid-task. The agent has less room to reason about your next question. Finish the current step, or open a new agent and carry forward only what matters.
  * Open the repository for your backlog task, and click New Chat. Run /rename-chat before you switch to Ask mode — it's disabled in Ask mode — or rename the chat from its menu in the left panel, so you c
  * Switch to Ask mode, and enter a broad question about the whole codebase, such as the one below:
  > What is the domain-driven design of this application?Ledgerly is a single-workspace app. The domain is a Prisma schema plus a few pure rules in lib/, not a set of aggregate classes. Money is always integer cents, formatted only at
  * When the agent finishes, click the context ring, and note the total tokens used and the largest category. Keep this chat open and hold on to the number, because you compare it with a targeted question

## Point each agent at the context it needs
  > A broad question sends an agent across the whole codebase to find the answer. That search fills the context window and takes time, even when you already know where the answer lives. Use @-mentions to hand the agent exactly the fil

## Add context with mentions
  > You can mention many kinds of sources, not only files:
  * Files and folders: @[path]. Enter @ and the start of a file or folder path, such as @components/invoice-table.tsx or @lib/disputes/. Pick it from the list. Example: What status rules live in @componen
  * Terminals: @Terminals. Attach recent command output and stack traces from an open terminal. Example: @Terminals Why did this test fail?
  * Chats: @[chat-name] or Chats in the @ menu. Pull in findings from another agent chat, such as @Agent1 or @CreditBug. Example: Using @Agent1, which screens call @invoice-table.tsx?
  * Canvas: @Canvas or @[canvas-name]. Attach a saved canvas, such as a task tracker or spec board. Example: Check @Dispute resolution progress and list which parts still need tests.
  * Branch, Diff with Main: @Branch. Attach every change on your branch compared with main. Example: @Branch Summarize what changed and flag anything risky.
  * Browser: @Browser. Attach page, URL, and console output from the built-in Grok Build browser. Example: @Browser Why does clicking Overdue on /invoices still show every row?Use any of the 6 @ mention s
  > A mention tells the agent where to look, so it can skip the search. To mention a file, enter @ and the start of the file's path, such as @components/invoice-t for components/invoice-table.tsx. Then click the file in the list.
  > Every source works the same way. For instance, suppose a test just failed on your branch, and the branch has 1 small commit. In Ask mode, mention the terminal and the branch in the same prompt:

## Add what helps, not everything you have
  > A gap often looks like a guess. The agent may describe what a function probably does instead of what it does, because it never read the file. Start with the 1 file you know the agent needs. If the first reply guesses at a helper i
  > Mentions also cut repeat work. If you know a bug lives in 1 folder, mention that folder and the failing terminal output. The agent starts from the evidence instead of rediscovering it.

## Reuse another agent's work with Chats
  > In this example, the chat you renamed Agent1 mapped every domain in the codebase, which used a large share of its window. A new agent only needs to know whether changing 1 component affects the rest of the application. Instead of 
  * Click New Chat. Run /rename-chat before you switch to Ask mode — it's disabled in Ask mode — or rename the chat from its menu in the left panel:
