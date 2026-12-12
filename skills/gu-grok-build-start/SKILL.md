---
name: gu-grok-build-start
description: Grok University《Getting Started With Grok Build》(eLearning／Grok Build) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/getting-started-with-grok-build.md。
source: learn.grok.com/courses/getting-started-with-grok-build（2026-12-12 登录后全文抓取）
---

# Getting Started With Grok Build｜逐节干货

- eLearning｜Grok Build｜全文：`agent_KB/inbox/grok-university-2026-12/getting-started-with-grok-build.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  * 类型：eLearning｜领域：Grok Build

## 课程简介

## Find the work an agent can do for you
  > A feature request, a bug report, a review queue, and a test that failed overnight can all compete for the same day. An agent can handle a real share of it, but only when you hand it the right tasks. Start by seeing where your effo
  * Agent: An agent reads your code, plans the steps, edits files, runs commands, and checks its own work.
  * Agents Window: In the Agents Window in Grok Build Desktop, you start agents, chat with them, and follow their work.

## Follow the effort through your SDLC

## Grow from 1 agent to many
  > Teams adopt agents in stages. Most start with 1 agent that works alongside them while they watch and steer. Later, some teams run many agents on many tasks at once. Those agents keep working without waiting for a person at each st

## Pick a first task and define done
  > A good first task fits 1 of 3 kinds of work:
  * Fix: repair a bug, a failing test, or a small problem that keeps recurring.
  * Refactor: restructure existing code without changing what it does.
  * Add: build a small feature that a teammate or user requested.
  > Pick a task small enough to explain to a teammate in 2 sentences. When the task changes code you know, you can review the agent's change with confidence instead of guessing whether it fits.
  > Once you've picked the task, write a definition of done, which tells you, and later the agent, when the task has finished. Write it as a result you can check, such as passing tests, a page that shows the right value, or a function

## Try this
  * List the phases of your SDLC.
  * For each phase, note 1 task from last week that took more time than it should have.
  * Choose 1 of those tasks to hand to an agent, in a codebase you know well, and label it a fix, a refactor, or a small feature.
  * Write 1 line that says what done looks like for that task.
  * Read the task and its definition of done as if a new teammate handed them to you, and rewrite any word like better or cleaner as a result you can test.

## Open a codebase you know in Grok Build

## Choose where you work with Grok Build

## Open your codebase with a local agent

## Ask the agent to start your application
  > The database already had customer records, so the seed was skipped. Both pages respond with HTTP 200.
  * Click Download Grok Build Desktop, install the app, and open the Agents Window.
  * Open the repository for your first task with a local agent, and click New Chat.
  * Send the Start the application prompt shown above.
  * When the application opens in the built-in browser, click through 1 screen you know and confirm it behaves the way it does when you start it yourself. If it didn't start, read the agent's last few mes

## Choose AI-assisted or agent-first work
  > An agent can do a lot, but handing it every change isn't always the fastest path. For a 1-line fix, explaining the task can take longer than making the change. For a change that spans 10 files, doing it all by hand wastes the help

## Write the code yourself with AI-assisted work
  > In AI-assisted work, you write the code, and artificial intelligence (AI) helps inline, such as by suggesting completions as you write. As you write in a code file, AI suggestions appear in a popup box next to the line you're edit

## Direct the work with agent-first work
  > Agent-first work doesn't always mean edits. In the example below, the prompt asks the agent to read the suggested-credit client and the v2 route, run the suggested-credit tests, and summarize what it finds without editing any file
  > When a task needs edits, the agent makes them too. For instance, say you need to rename a field that shows up in 12 files. Instead of finding each one yourself, you can describe the rename and let the agent find and update every p

## Decide for each task
  > Ask yourself these questions before you start. A yes points you to the way of working in the same row:
  * Pick 2 tasks from your current work: 1 that fits AI-assisted work and 1 that fits agent-first work. Use the questions in Decide for each task.
  * Complete the AI-assisted task yourself, with AI suggestions.
  * Hand the agent-first task to the agent.
  * Compare the 2 experiences, and note which way of working fits your first task.

## Give the agent what it needs to do good work

## Give the agent 4 inputs
  > Grok Build picks models and gathers context for you, so you can focus on the work. The result depends on 4 parts:
  * Instructions: your prompt, plus any rules that apply. Rules are standing instructions that the agent follows.
  * Tools: the actions the agent can take, such as editing files, running commands, searching, and calling Model Context Protocol (MCP) servers. MCP servers connect the agent to external tools.
  * Model: the program that recognizes patterns and writes the response.
  * Context: the files, code, docs, and errors you give the agent.

## Follow the agent loop
  > An agent runs a loop. It repeats 4 steps until the job finishes:
  * Understand: it gathers the context the task needs.
  * Plan: it decides on the steps and the files to touch.
  * Act: it writes code, edits files, and runs commands.
  * Verify: it checks its work and debugs problems it finds.

## Describe outcomes, then judge results
  > Working with an agent splits the job 3 ways: you describe the outcome, the agent writes the code, and you judge the result. A request that describes an outcome well answers 4 questions a new teammate would ask:
  * What should change?
  * Where in the code should it change?
  * Which patterns or limits should the agent follow?
  * How will you both know the work has finished?
  > Fix the $400 suggested credit on dsp_1043 in lib/disputes/suggested-credit-api.ts. Follow the patterns in this repo. Done when tests pass.The suggested-credit client for dsp_1043 now calls v2, so the page shows the Scale cap of $2
  * Write 1 sentence that says what your first task should change.
  * Add the file, folder, or screen where the change belongs.
  * Add any pattern to follow or limit to respect, including anything out of scope.
  * End with your definition of done, and save the request for when you finish the task.
  * Read the request back and confirm it answers all 4 questions: what, where, which patterns or limits, and when done.

## Match the mode to the task
  > Not every request calls for new code. Sometimes you need an answer about unfamiliar code, a plan you can review, or a diagnosis of a failure. When the agent starts editing files before you've agreed on an approach, you end up revi
