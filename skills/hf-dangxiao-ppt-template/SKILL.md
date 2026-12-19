---
name: hf-dangxiao-ppt-template
description: 用「海锋总党校中青班培训材料」联通模板生成售前方案/上会 PPT。触发短语:「按这个模板做PPT」「用公司模板出演示」「套这个模板」「党校模板/海锋模板」。视觉永远照模板, 内容每次换新。
---

# hf-dangxiao-ppt-template

蒸馏源: `/Users/rui/Documents/联通资料/方案库/教育/海锋总党校中青班培训材料0529v7.pptx`
(sha256 1738e73b…963a · 55页 · 16:9 · 主题WPS红黑版) 证据全文: `reports/evidence.json`

## 核心原则(强路)

生成 = **复制模板原页 + 改文本/删形状**, 母版/版式/主题/页眉页脚/字体栈原样继承。
禁止凭 style.yaml 文字描述从零重画。所有 slot 是**惰性 textbox(非占位符)** → 按名称或几何匹配写入。

## 输入 / 输出

- 输入: 内容大纲 → 写成 plan.json(schema 见 manifest.json / examples/plan-sample.json)
- 输出: 新 .pptx + `reports/` 校验报告

## 执行步骤

1. 环境: `/Users/rui/.orca/tools/ppt-venv/bin/python`(缺则按 manifest.runtime.bootstrap 重建; 依赖 lxml)。
2. 选基底页: 读 `examples/behavior-index.yaml`, 按角色克隆模板页 —— 封面=1, 目录=2/21/28, 内容=5/14/20/32(表), 收束=50, 附录=51。**不克隆 30/23(95/60形状极重自绘页)**, 除非素材本身就是架构图。
3. 写 plan.json: 每页 `from` + `delete`(旧内容形状名 regex) + `set`(slot/match → paras 或 table cells) + `notes`。规则全部来自 `style.yaml`, **占位符提示文字不是规则**。
4. 生成: `python generate.py plan.json -o out.pptx`。非零退出/警告 → 按警告拆页或精简, 重跑。
5. 门禁: `python validate.py out.pptx --report reports/validation-report.md`。VIOLATION>0 → **改 plan 重新生成, 禁止直接修补产物**; 版式哈希被破坏 → 从干净 `assets/template.pptx` 重做整轮。
6. 原生验收(必做): osascript 让 PowerPoint 打开→保存→重开, 无修复提示且页数正确才算交付; 无法执行时向主人明示"原生验收待人工"。
7. 视觉抽检: 可用 pptx skill (`~/.claude/skills/pptx/scripts/thumbnail.py`) 出缩略图对比模板原页。

## 硬约束(优先级高于美观, 全文见 style.yaml constraints)

- 新内容字号: 正文≥12pt(模板实测下限, 低于全局规范已标注模板例外), 标题=24pt, 封面/收束=44pt; **溢出只能拆页/精简, 禁止缩字号硬塞**。
- 单页正文≤14行, 列表≤5条×≤8词, 卡片≤2行/≤40字, 标题≤34字断言句。
- 配色只许 style.yaml contrast_whitelist 组合(黑/#1D1D1A/#C00000/白底系); #1574FC 等 chip 色仅限大字号白字; 禁止改 theme 色板与字体栈(微软雅黑+Arial)。
- Logo/页眉带/红竖标/页码 = 版式层 chrome, 不可移动替换; 新形状不得侵入 y<0.1225 页眉带与右下页码区。
- 图片必须先登记 `assets/index.json`; Logo(image4.png)禁裁剪/变形/重着色; SmartArt/图表不存在, 新数据一律原生 a:tbl, 禁截图。

## 内容约束

- 标题角色=断言: 「1.2 小节号：一句完整判断」, 主题词式标题不合格。
- 叙事弧: 封面→目录(每部分前重复, 高亮当章)→编号小节→小结→收束金句→附录。
- 语气: 正式短句、结论先行、数字锚点; 金句仅收束页。
- 红线(主人级): **内部商机金额/敏感经营数据不得进入对外材料**。

## 禁止

- 从零新建母版版式; 改 theme1; 用未登记素材; 把提示文字当规则; 缩字号硬塞; 在已污染产物上修补; 删形状不删 `<p:timing>`(generate.py 已自动处理)。

## 验收标准

1. `validate.py` VIOLATIONS=0; 2. PowerPoint 原生打开→另存→重开无修复且页数正确(2026-12-19 样例已达: NATIVE_OK slides=5); 3. 视觉比对模板原页: chrome/字体/配色/版式白名单一致(负向测试已验证门禁能抓 41 字超长标题)。

## 已知例外 / 需人工确认

- 模板存量 7–11pt 微标与 宋体/Impact 残留 = 历史遗留, 继承件按模板基线豁免, 新内容不得引入。
- 部分表页(38/41/44)用真占位符且标题 14–16pt, 与新内容规则不一致 → 生成一律走 24pt title_band。
- master bodyStyle lvl1=32pt 与实不符 → 以实测 12–16pt 为准。
- 微软雅黑在未装该字体的机器上回退 PingFang SC 的字宽差异 → 交付前用目标机 PowerPoint 复核溢出。
- 收束页/目录页组合文字为图形组, validate 豁免, 生成时人工目检高亮当章样式是否错位。
