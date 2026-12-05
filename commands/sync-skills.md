# Sync Global Skills

把**精选** skill 落到 `~/.agents/skills/`（canonical），再桥接 Grok Build / Claude Desktop，并部署角色 Subagent。

> 禁止把 `skill/global/` 全量 203 装进运行时（目录税）。角色清单见 `skill/roles/ROLE_SKILL_SETS.json`。
> 路径以 `/Users/rui/Documents/我的代码/` 为准（旧 `~/Documents/code/` 已不存在）。

## 推荐：按角色同步（默认）

```bash
# 预览
python3 /Users/rui/Documents/我的代码/rule/scripts/sync-role-skills.py

# 写入：shared + 六角色 + collab(钉钉) → ~/.agents/skills + ~/.cursor/skills + ~/.cursor/agents
python3 /Users/rui/Documents/我的代码/rule/scripts/sync-role-skills.py --apply

# 只要共享 + 开发 + 测试
python3 /Users/rui/Documents/我的代码/rule/scripts/sync-role-skills.py --apply --roles shared,dev,test
```

## 可选：上游更新后再跑角色同步

```bash
npx skills add ibelick/ui-skills -g -y
npx skills update -g
python3 /Users/rui/Documents/我的代码/rule/scripts/sync-role-skills.py --apply
```

## 完成后确认

- `~/.agents/skills/` 数量约等于角色并集（远小于 203），无悬空 symlink
- `~/.cursor/skills/` 与 canonical 一致
- `~/.cursor/agents/` 有 product / design / dev / test / ops / presales
