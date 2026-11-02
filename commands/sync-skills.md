# Sync Global Skills

把上游 skill 落到 `~/.agents/skills/`（canonical），再链接给 Cursor / WorkBuddy（dsh 原生读取）。

> 2026-11-01 起 `sync-global-*.sh`、`daily-sync*.sh`、LaunchAgent 定时任务全部删除，以下是纯手动流程。

## 步骤

```bash
# 1. 更新上游（ibelick/ui-skills 等）
npx skills add ibelick/ui-skills -g -y
npx skills update -g

# 2. codeskill 权威源 → canonical
cp -R ~/Documents/code/skill/codeskill/* ~/.agents/skills/

# 3. 给 Cursor / WorkBuddy 补链接
for d in ~/.agents/skills/*/; do
  n=$(basename "$d")
  ln -sfn "$HOME/.agents/skills/$n" "$HOME/.cursor/skills/$n"
  ln -sfn "$HOME/.agents/skills/$n" "$HOME/.workbuddy/skills/$n"
done
```

## 完成后确认

- `~/.agents/skills/` 里 `SKILL.md` 齐全、无悬空 symlink
- Cursor / WorkBuddy 的 skill 数量与 canonical 一致
- `~/.dsh/AGENTS.md` 若改过规范内容，需手动 `cp` 一次
