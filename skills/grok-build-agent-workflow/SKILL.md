---
name: grok-build-agent-workflow
description: Grok Build 编码 agent 的工作法：选活、控上下文、多 agent 分工、规则/技能/MCP 分层、模型与 token 选择。用于给编码类 bot 派活、写 AGENTS.md/规则、决定新开会话还是续聊。
source: learn.grok.com 课程 getting-started-with-grok-build、coding-agents、directing-agents、cloud-agents-and-automations、model-selection-token-efficiency、rules-skills-and-mcps（2026-12-12 全文抓取，见 agent_KB/inbox/grok-university-2026-12）
---

# Grok Build 编码 agent 工作法

## 一、先选对活
- 任务用三类标：**Fix**（修 bug／失败测试／反复出现的小问题）、**Refactor**（不改行为的重组）、**Add**（别人要的小功能）。
- 挑"两句话能给同事讲清"的规模；写**定义完成（definition of done）**，把 better／cleaner 这类词换成**可测的结果**。
- 适合交给 agent 的信号：**多于一个部分**、**要用代码之外的工具**（改代码同时要更新 issue）、**有明确终点**。单行改动不值得拆。

## 二、上下文是主控台
- 上下文＝系统提示 + 你的消息 + 工具结果 + 历史回复；模型一次只能吃这么多，**超了就会读错文件、丢掉早先的决定**。
- 保持小的做法：**每个任务开新会话**；同一段工作确有需要前文时才续聊（如"接着做上次那个 auth 重构"）；用 side chat 与"指向文件"代替整仓灌入；别每轮重发整个项目。
- 让 agent 自己找上下文（agentic search、Explore 子 agent）比手动贴文件更省。
- 提示词好坏的差别不在辞藻，而在**是否落到具体文件、既有组件与边界**：`参考 src/app/profile/page.tsx 的版式，用现成的 useUserPreferences hook 存设置` 远胜"做个设置页"。
- 常见失败模式：**scope creep**——一次要太大改动又没计划。

## 三、多 agent 并行
- 从 1 agent 1 会话起步，再到"每个 agent 只管它需要的那份上下文"。
- 云端并行 agent 工作期间互不冲突，但**合并前必须查**（跑测试、看 diff）；一个任务一个会话。
- 顺序：**crawl → walk → run**；环境每个 workspace 配一次。

## 四、规则 / 技能 / MCP / Hook 的分层
| 机制 | 特点 | 写法 |
|---|---|---|
| Rules | **始终在场**，三个层级（全局／项目／目录） | 短，只放每次都要遵守的（如统一错误格式） |
| Skills | **按需加载**，可在编码 agent 之间迁移 | 可以写得详细，一节一段流程 |
| Hooks | **一定执行**（不靠模型自觉） | 硬约束、格式化、拦截 |
| MCP | 把外部工具交给 agent | 工具描述要写清何时用 |
- 判据：**永远要遵守→Rule；特定任务的步骤→Skill；必须发生不能靠模型→Hook**。
- "Standards are what make results repeatable"——可复制的结果来自标准，不是靠运气提示。

## 五、模型与花费
- 计费按 **token 进出**，输出通常比输入贵几倍；要短答就明确要短。
- **没有一个模型通吃**；effort 只在划算时调高；"Fast mode"不等于模型更快。
- 不确定就用自动路由（router）替你选模型。
- 管理类要点：模型成本在 variant 粒度控制；花费上限可硬可软；**自动化用服务账号跑**，别耗尽个人的额度。

## 六、直接落到本机的三条
1. 给前端／服务端／架构师 bot 派编码活时，任务书里写死 Fix/Refactor/Add 与 definition of done。
2. 反复给同一条指令 → 立刻沉淀成 rule；反复教同一套步骤 → 立刻存成 skill（对应本机 `skills/`）。
3. 长会话开始答非所问时，先新开会话而不是追加解释。