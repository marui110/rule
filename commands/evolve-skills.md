# Evolve Skills

将本次对话中的纠正、踩坑或可复用流程写回全局 Skills。

## 步骤

1. 读取 `~/Documents/我的代码/skill/codeskill/evolve-skills/SKILL.md` 并严格遵循
2. codeskill 改 `~/Documents/我的代码/skill/codeskill/`；其余改 `~/.agents/skills/`
3. 手动落地（无同步脚本）：

```bash
# 改的是 ~/.agents/skills 里的 skill → 补 symlink 即可
ln -sfn ~/.agents/skills/<name> ~/.cursor/skills/<name>
ln -sfn ~/.agents/skills/<name> ~/.workbuddy/skills/<name>
```

4. 用 3 条以内 bullet 向用户说明：触发场景、改了哪个 skill、为何改
