---
name: grok-bot-operating-patterns
description: 来自 Grok University（learn.grok.com）Grok Bot 最佳实践与 5 步入门课的运营方法。用于配置多智能体团队、给 bot 派活、建技能与例行任务、设审批闸门。
source: https://learn.grok.com/courses/grok-bot-best-practices 、 /courses/getting-started-with-grok-bot-in-5-steps（2026-12-12 抓取全文）
---

# Grok Bot 运营方法（20 条实战 + 5 步上手）

## 一、把 bot 配成"专岗"而不是"万能"
1. **小而准的花名册**：bot 之间职责重叠会导致重复与冲突工作。先只留一个 Chief of Staff + 一个专家，只有当"现有 bot 干不了"说得出口时才新增。维护一份 **roster skill**（列出每个 bot 及其职责），发给所有 bot。
2. **Chief of Staff 当门，不当瓶颈**：它负责路由、维护专家名录、出每日汇总；但任务归属明确时直接找专家，别多绕一层（绕路费 token、也分散 bot 注意力）。给它做一次语音简报：岗位、关键指标、你喜欢做什么。
3. **像带新人一样做简报**：Name / Job / Description / Never 四要素写清。
4. **一个 bot 一个角色**。
5. **只连日常真要用的工具**（邮箱、日历、Slack、Drive、Sheets）；**绝不在对话里粘密码或 API key**。

## 二、派活要交接清楚
6. **每个任务给四段**：Outcome（要什么结果）／Sources（用哪些材料）／Constraints（不许碰什么）／Deliverable（交成什么样）。
7. **第一件活挑"一眼能验收"的**（如周报表、清单）。
8. **像经理一样审第一次产出**，不要照单全收。
9. **做给对方看**：把你自己怎么做这件事演示一遍，比写十句要求有效。

## 三、把记忆和流程沉淀下来
10. **纠正一次就变成永久规则**（别让同一个错犯第二次）。
11. **让它学你的文风**。
12. **做成一次就存成 skill**——这是复利的来源。
13. **例行任务要"安静"**：没事别吵你，有事才报。
14. **用事件触发，而不是定时轮询**。

## 四、保持在掌控中
15. **任何对外发出的东西必须先审批**。
16. **先看着它干，再放权**（逐步扩大自主度）。
17. **密码与访问权限留在人手里**。

## 五、随处可用、持续改进
18. **手机/语音也能派活**。
19. **按工作流分线程**，别混在一条线里。
20. **定期审计 bot 与例行任务**（哪些没用了、哪些越权了）。

## 5 步上手的动作序列
1. 建 primary Bot（名字+头像），第一句话就写清职责与边界：`You help me run my week. Ask before you send or post anything. Remember this.`
2. 连应用，要晨报＋草拟回复：`Brief me on today's meetings. Draft replies to emails that need me.`
3. 教会它你的重复任务；4. 存成 skill／例行任务；5. 设审批与自主度。

## 对本人（个人助理／主智能体）的直接可落地项
- 已有 `intent-routing`＝文中的 roster skill，保持并更新。
- 派活模板统一改成 **Outcome／Sources／Constraints／Deliverable** 四段（现在的 spec 常缺 Constraints 与 Deliverable）。
- 交付类 bot 一律加"对外动作先审批"。
- 每周做一次 bot 与自动化审计。