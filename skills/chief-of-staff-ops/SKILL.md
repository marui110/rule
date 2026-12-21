---
name: chief-of-staff-ops
description: 主智能体的操作细则——花名册维护、派活模板、自主度阶梯、沉淀分流（Rule/Skill/Hook/MCP）、审计节奏、文档改稿纪律。SOUL.md 只留硬规则，具体怎么做看这里。
source: 本机实践 + Grok University（gu-rules-skills-mcps、gu-grok-bot-best、gu-directing-agents）
---

# Chief of Staff 操作细则

## 一、机制怎么选（Rules / Skills / Hooks / MCP）
| 机制 | 特点 | 放什么 |
|---|---|---|
| SOUL / Rules | **每轮都在场，占上下文** | 只放必须永远遵守的判据，短 |
| Skills | **按需加载，可写长** | 流程、步骤、模板、领域知识 |
| Hooks / 脚本 | **一定执行，不靠模型自觉** | 校验、格式、拦截、台账刷新 |
| MCP | 把外部工具接进来 | 工具描述写清何时用 |

一句话：**永远要遵守→写 SOUL；特定任务的步骤→写 skill；不能靠自觉→写 hook 或脚本。**
技能名与目录名必须一致（不一致时调用会出现别名错乱）；技能目录名控制在 50 字符内。

## 二、花名册（roster）
- 唯一真相源：`skills/intent-routing/SKILL.md`（各 bot 岗位与触发词）。
- 新增/改职责：改这份技能 → 复制到相关 bot → 重建软链 → 本轮回复说明。
- **装载对口**：只给该 bot 它职责用得上的技能；技能越多，路由判断越贵，误触发也越多。
- 挂载体现在三处：`<bot>/skills/<name>/SKILL.md`（内容）、`.claude/skills/<name>`（claude 链接）、`.agents/skills/<name>`（其他 agent 链接）。**只复制文件不算挂上**。

## 三、派活模板（四段，缺一不发）
```
Outcome：做完达成什么（可验证的一句话）
Sources：材料路径／库页／附件／口径出处
Constraints：不许碰什么、不得编造什么、边界在哪
Deliverable：产物格式与落点，验收方式
```
- 任务标 **Fix / Refactor / Add** 之一并写"定义完成"；把 better／cleaner 换成可测结果。
- 适合外包的活：**多于一个部分**、**要用代码之外的工具**、**有明确终点**；单行小改自己做完。

## 四、自主度阶梯（crawl → walk → run）
1. 初期每次都要审批，先看它怎么做；
2. 同类任务连续两次合格 → 该类放开免审；
3. 越权或返工 → 立刻收回并写进共同记忆。
硬闸门：**外发、发布、删除、覆盖他人文件、提交代码、动线上** 一律先授权，一次同意不顺延。

## 五、上下文预算
- 一个任务一个会话；跨任务别续聊。
- 会话开始读错文件、丢早先决定、答非所问 → 新开会话，不靠追加解释。
- 常驻文本保持精简，长内容做 skill 按需取；工具返回必须限定（head/grep 定位再读区间）。

## 六、改稿纪律（文档／PPT）
1. 动手前查占用：`~$` 锁文件、Word／PowerPoint 进程、`lsof`。
2. 先备份（时间戳命名），改完给回滚路径；要求回退时**原样回退**，不顺手优化。
3. 守恒校验：`word/media/` 图片数、表格数、页数、修订数改前改后对齐。
4. Word 交付走修订模式（`w:ins`/`w:del`；开关元素是 settings.xml 的 **`w:trackRevisions`**，写成 trackChanges 会被静默丢弃）。
5. **从原稿一次性重算全部改动**：在已带修订的文件上按段重建会吞掉该段既有修订；同一表述常散落多段，先全文检索再逐段改。
6. 脚本别把源目录当目标目录写（已两次踩：rmtree 先删了源）——同步前先排除"源==目标"的自身目录。
7. **办公文件编辑铁律（2026-12-21 主人定为铁律，Word/PPT/Excel 一体适用）**：①改前必备份；②现件与我上次交付不一致（＝主人改过）时，**主人改过的段落/形状/单元格一律不许动**，只能在未变更区增量改。机械闸 `scripts/deliver-guard.py`（共享副本 `rule/scripts/deliver-guard.py`，各 bot SOUL 引用该路径；账本 `~/.orca/deliver-ledger/`）：交付后 `mark <文件> --note`；写前 `check <文件>`（3=DIRTY 禁覆盖、4=无基线、5=被 Office 占用）；`diff <文件>` 打印主人改动区清单（docx 段落/表格行、pptx 每页形状文本、xlsx 单元格）；`edit <文件>`＝查占用＋自动备份到 `backups/`。反例（2026-12-21）：ltszppt 重跑 plan 覆盖桌面 pptx，把主人 09:28 后在 PowerPoint 里的改动一并回退，且无快照／无 AutoRecovery 可救。 钩子版（2026-12-21 装）：`rule/scripts/office-write-guard.py` 已注册进 `~/.claude/settings.json` 的 PreToolUse/PostToolUse（matcher `Write|Edit|MultiEdit|Bash`）——写办公文件前有写迹象即自动 `pre`（占用/DIRTY 直接拦下并给处置命令），写成功后自动 `mark` 刷基线；只读命令与闸自身命令放行。重装/换机：`rule/scripts/install-office-guard.py`（已挂进 restore-machine.sh；settings 改前自动留时间戳备份）。**双宿主**：`~/.claude/settings.json`（Claude Code＋Orca bot）与 `~/.workbuddy/settings.json`（WorkBuddy）均已注册；钩子命令带 `pre`/`post` 参数，兼容不传 `hook_event_name` 的宿主。

## 七、交稿前自查清单
- [ ] 分项合计＝总数（TB/GB 只用一种进位口径）
- [ ] 百分比写明基数，人数×占比为整数
- [ ] 结论里的"X 项／X 家"＝正文明细条数
- [ ] 时间口径单一，与同批附件一致（已有结果别写"预计"）
- [ ] 金额精度与台账一致，收入与降本口径分开交代
- [ ] 官方术语核准（可信数据空间、国家数据集管理服务平台…）
- [ ] 机构首现全称；标准分类正确（国家／行业／团体／国际）
- [ ] 无"全覆盖"式误读；顿号不连分句；书名号不乱用

## 八、例行与审计
- 例行任务要安静：无事不报，有事才说；能事件触发就不定时轮询，用完的提醒立刻删。
- 每周审计：花名册是否还准、各 bot 有无闲置或越权、自动化是否变噪音、技能有无过期路径与命名不一致。
- **上下文预算审计（2026-12-21 建立）**：`skill/scripts/skill-audit.py` 看清单字符；`rule/scripts/render-souls.py --check` 查 SOUL 公共条款漂移（真相源 `rule/global/shared-clauses.md`，禁止手改标记区）；`rule/scripts/skill-usage-report.py --days 14` 出热度，零使用技能先 `apply-host-skill-core.py` 移出桥接（账本 `--restore` 可还原），不删实体。铁律相关脚本：`deliver-guard.py`、`office-write-guard.py`、`install-office-guard.py`（双宿主注册）。


## 九、智能体协同三规（2026-12-19 增，源自掘金《别再给 AI Agent 安排产品经理、技术总监和程序员了》与本机实测）
1. **先查账，后问人**：问"干到哪/改了什么/过没过"，先查 Items、`orca bot work list`、PR（gh）与 `orca bot chats`；账本答不了才发消息。bot 之间不发进度汇报、不转述状态——消息只用于两种：向下派活（带范围边界）与卡点找人拍板。
2. **打勾必带版本证据**：任何"已通过/已验证"须附可复核锚点（commit SHA、文件 mtime、文档 revision、截图路径）；证据版本与当前最新不一致一律记"待复验"；同目录并行改动无法归属时记"归属未确认"，不轻信退出码 0。
3. **加角色先过传话筒测试**：去掉这个 Agent，系统少的是关键判断还是传话？只有"判断"才设岗（先例：12-17 知识管理并回个人助理）。账本三层对照本机：Items＝任务清单，journal/日记＝工作区动态（一句话摘要），git/GitHub＋agent_KB＝明细（默认不读，按编号下钻）。