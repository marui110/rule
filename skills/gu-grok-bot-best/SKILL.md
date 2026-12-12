---
name: gu-grok-bot-best
description: Grok University《Grok Bot Best Practices》(Article／Grok Bot) 的逐节干货。要用该课做法、判据、步骤时查这里；全量原文在 agent_KB/inbox/grok-university-2026-12/grok-bot-best-practices.md。
source: learn.grok.com/courses/grok-bot-best-practices（2026-12-12 登录后全文抓取）
---

# Grok Bot Best Practices｜逐节干货

- Article｜Grok Bot｜全文：`agent_KB/inbox/grok-university-2026-12/grok-bot-best-practices.md`
- 结构：`##` 节 → `·` 节内小标题 → `*` 条目/步骤 → `>` 判据与硬性提醒
  1. Start small and grow your roster on purpose
  > Bots that overlap lead to duplicate and conflicting work. Start with a small roster, a Chief of Staff and one specialist. Add a new Bot only when you can explain why an existing Bot can't do the work. Save a roster skill that list
  1. Use a Chief of Staff as your front door, not a bottleneck
  > A Chief of Staff Bot can do many tasks. It can route requests, keep a roster of your specialists, pull together a daily summary, and keep things organized for you. Pin it to the top of the sidebar so it's always one click away. Yo
  1. Brief your Bot like a new teammate
  > Brief the Bot in chat the way you'd brief a colleague on their first day. An easy way to do this is by talking to your Bot in a voice memo. Cover these 4 lines, and ask the Bot to remember them:
  > The Never line is the one people skip. It's the line that lets you hand the Bot real work. Use Never lines for content too, not just actions.
  > Example: Name: Account Brief Writer. Job: Account briefs. Description: Reads the CRM and recent email for an account, and returns a one-page brief for me to check. Never: Invent ARR or commercial figures. Label anything that is un
  1. Give each Bot one role
  > Example: Instead of one Bot called People Helper, create a Recruiting Coordinator. It books candidate interviews and drafts offer letters for your review. It follows up if the interviewer hasn’t posted feedback for over 8 hours.
  1. Connect the tools you use every day
  > Example: A sales rep connects email, calendar, CRM, and the shared drive before asking the Bot to do meeting prep. For a partner portal with no connected app, the Bot signs in on its computer instead.
  1. Give every task 4 parts
  > A clear prompt tells the Bot what to do, where to work, what to avoid, and what finished work looks like. The better your prompt, the better your outcome. When a task comes back incomplete, the cause is usually a vague ask, a miss
  > Constraints: what the Bot must avoid or ask before doing.
  > Example: Summarize this week's customer feedback from the support channel and the survey sheet. Skip anything already logged in the tracker. Return a one-page summary with a link to each source, and stop before you post it anywher
  1. Pick a first task you can check
  1. Review the first result like a manager
  > Read a Bot's first output the way you'd read a new hire's first piece of work. Ask yourself 3 questions: Did it finish without a nudge, did proof come with it, and would you forward it as it is? For important decisions, ask the Bo
  1. Show the Bot how you do the task
  1. Turn corrections into lasting rules
  > In a long chat, the Bot stops tracking older messages. You can still scroll back and read them, but the Bot won't always use them. Tell the Bot to remember rules that last, and put facts that change in a file. Have the Bot propose
  > Example: An operations Bot flags a case as late even though the case is waiting on the customer. You tell the Bot to add a rule to its time limits file so future runs skip cases that wait on a customer.
  1. Make the Bot write like you
  > Example: Pull 20 recent emails I sent to customers, skip short internal messages, and save a style profile you can reuse. Then draft a follow-up message in that style and leave it as a draft.
  1. Make it work once, then save it as a skill
  > Example: After 2 good weekly pipeline summaries in chat, ask the Bot to save the steps as a skill called Weekly Pipeline Summary. Next week, ask the Bot for that skill by name instead of writing the request again.
  1. Design routines that stay quiet
  > A good routine is silent most days unless you need to review it. Quiet routines also keep usage, and cost, down. Choose a schedule that matches when the work is useful, not one that runs every 15 minutes and pings you all day. Add
  > Example: Every weekday around 8:00 AM, check my inbox for messages that need a reply and draft responses in this chat. If nothing needs a reply, send no message. If email is unavailable, say so. Never send. A weekly memory feed ca
  1. Start routines when something happens
  > Example: When someone posts in a feedback Slack channel, add it to the feedback tracker. Include who posted, the date, and a link to the message. Never reply in Slack.
  1. Require approval before anything leaves
  > Add Always Ask rules once in Settings > Permissions for actions you can't undo: send, publish, buy, delete, and sign. When a Bot reaches one of these actions, it stops and shows an approval card with the proposed action and its in
  > Add Always Ask rules in Settings > Permissions.
  > Example: Have your primary Bot tell each Bot to remember this rule: Never, without asking: send, publish, buy, delete, or sign. Then ask the Bot to send a test message. It stops and shows a draft card with Discard and Send. Click 
  1. Expand autonomy only after you've watched it work
  > Trust builds run by run. Keep a human approval step while you learn how a Bot behaves. Change an action from an Always Ask rule to an Allow without Asking rule only after you've watched it work at least 3 times. Keep sends, refund
  1. Keep passwords and access in your hands
  > When a Bot hits a sign-in page, a human verification check, or a two-factor code, open its computer and take over. Complete the step and hand control back. The Bot stays signed in next time. All your Bots share one computer. A sit
  1. Delegate from your phone and by voice
  1. Keep workstreams organized
  > You don't need a new Bot for every task. When other people need to do the same tasks, create a Team Bot instead of everyone building their own. Use the reply icon to start a thread inside a Bot for each workstream. Pin the Bots yo
  1. Audit your Bots and routines regularly
  > Bots and routines pile up over time, and some keep running after they stop being useful. Once a week, ask your Chief of Staff to review all your Bots and routines. Have it flag anything broken or duplicated and suggest what to pau
