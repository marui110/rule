---
name: gu-coding-agents
description: Grok University《Coding Agents》(eLearning／Grok Build) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/coding-agents.md。
source: learn.grok.com/courses/coding-agents（2026-12-12 登录后全文抓取）
---

# Coding Agents｜逐节干货

- eLearning｜Grok Build｜全文：`agent_KB/inbox/grok-university-2026-12/coding-agents.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  * 类型：eLearning｜领域：Grok Build

## 课程简介

## Working with agents
  * Watch it!
  * Read it!
  > Developers are now writing a lot of code with agents. Instead of typing every line by hand, they talk to an agent and have it write the code for them.
    · What's an agent harness?
  > Cursor is an AI editor with a built-in coding agent. The agent runs inside what's called a "harness," which is made up of three things:
  * Instructions: The system prompt and rules that guide behavior
  * Tools: File editing, codebase search, terminal execution, and more
  * Model: The agent model you pick for the task
    · Writing effective prompts
  > Your first entry point into working with agents is the prompt you give them. Consider two different approaches:
  > Compare that with a more detailed prompt that references existing patterns in your codebase:
  > Look at the existing profile page in src/app/profile/page.tsx for our layout pattern. Use the same form components from src/components/ui/Form.tsx. Settings should include:
  * Display name (text input)
  * Email notifications (toggle)
  * Theme preference (dropdown: light, dark, system)
  > Store settings using our existing useUserPreferences hook. Follow the same API route pattern as src/app/api/user/profile/route.ts.
  > The second prompt is much better because it gives the agent specific instructions grounded in your codebase: existing files, components, and clear scope. The agent follows your patterns instead of inventing new ones.
    · Managing your context
    · Common failure pattern: scope creep
    · What's next

## Understanding your codebase
    · Agentic search
    · Search by meaning
    · Asking good questions
    · The Explore subagent
  > You don't have to invoke this manually. The agent will use it when it decides it's relevant. However, you can also ask to use the subagent directly if you prefer.
    · Architectural diagrams
    · Common failure pattern: changing before understanding
  > Before asking for changes, ask the agent to explore first:

## Developing features
    · Start with a plan
  > When you submit a prompt to plan mode, the agent asks you questions to help figure out the requirements first:
  > Where should notification preferences be stored?
  * Database (UserPreferences table)
  * localStorage (client-only)
  * Database with localStorage cache
  > Once you answer, the agent generates a structured plan with milestones it can review and verify as it builds the feature. This plan is editable, so you can make changes if something looks off:
  > Add a notification preferences page to user settings. Users can toggle email, push, and in-app notifications per category (marketing, product updates, security alerts). Preferences stored in the database with optimistic UI updates
  * Follow the existing settings page layout in src/pages/Settings.tsx
  * Use the UserPreferences table with a JSONB column for notification config
  * Reuse our existing Toggle component from the UI library
  * Add notification_preferences column to UserPreferences table
  * Create NotificationPreferences component following Settings.tsx patterns
  * Add API route at app/api/user/notifications/route.ts
  * Wire up optimistic updates using our existing useOptimistic hook
  * Add tests for preference toggling and API validation
  > Sometimes the agent builds something that misses the mark. Instead of trying to fix it through follow-up prompts, go back to the plan. Revert the changes and refine the plan to be more specific before running it again.
    · Test-driven development with agents
  > Engineers have used test-driven development for a long time, but it wasn't always the most popular way of writing code. With agents, it's much easier to write tests first, and those tests pay off as your codebase grows.
  * Write tests first. Ask the agent to write tests based on the expected inputs and outputs. Be explicit you're doing TDD, so it doesn't create mock functions for code that doesn't exist yet.
  * Confirm the tests fail. Tell the agent to run the tests and verify they fail. You're not trying to write feature code at this point.
  * Commit the tests. When you're satisfied with the test coverage and quality, commit them. This locks in your requirements for the agent to build against.
  * Ask the agent to write code. Tell it to make all tests pass without modifying the tests. Keep iterating until everything passes.
  * Commit the code. Review the output, confirm it behaves as expected, and commit.
  > Write tests for a discountCode() function that:
  * Returns the discounted price when given a valid code
  * Throws InvalidCodeError for expired codes
  * Applies fixed-amount discounts correctly (e.g., "10OFF" = $10 off)
  * Never returns a negative price (floor at $0)
    · Design to code
  * Mockups: Paste a wireframe or Figma export and ask the agent to build the component
  * Visual debugging: Screenshot an unexpected UI state and ask the agent to investigate
  * Iteration: Take a screenshot of the current result and describe what needs to change
    · Common failure pattern: building without verification
  > The biggest risk when building features quickly is skipping verification. Agents can generate a lot of code fast, but speed without correctness can create more work down the road.
  > Here's a concrete list of ways to help the agent verify its work:
  * Tests for logic and behavior
  * Type checking for structural correctness
  * Linters to enforce code style and patterns
  * Browser tools or MCP servers to pull feedback on UI changes

## Finding and fixing bugs
    · Debugging fundamentals
  > Good debugging follows the same principles whether a human or an agent does the work:
  * Create a reliable reproduction. If you can't reproduce the bug, you can't verify the fix. Write down the exact steps, inputs, and conditions that trigger the issue.
  * Reduce to a minimal case. Strip away everything not related to the bug. The smaller the reproduction, the easier it is to find the root cause.
  * Isolate variables. Change one thing at a time. If you change three things and the bug goes away, you don't know which change fixed it.
  * Form specific hypotheses. Come up with a few ideas for what could be the root cause. "The bug is probably in the payment code" is too vague. "The bug occurs because calculateTotal() doesn't account fo
  * Instrument your code. Add logging at the inputs and outputs of where you suspect the issue. Compare expected values to what you see.
  * Prevent regressions with tests. Once you find and fix the bug, write a test that would have caught it. This prevents the same bug from coming back.
