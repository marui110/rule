# skills/ — skill 生效清单

「装了多少」和「用哪些」分开管理。上游（`npx skills`）可以继续更新，但只有清单内的
skill 会被链接到 Cursor / WorkBuddy，并被 DeepSeek Harness 原生读到。

| 文件 | 作用 |
|------|------|
| `keep.txt` | **白名单**（优先）。只有列出的 skill 生效 |
| `ignore.txt` | **黑名单**。`keep.txt` 不存在时才生效：列出的失效，其余全生效 |

清单外的 skill 不会被删除，只会从 `~/.agents/skills/` 移到 `~/.agents/skills.disabled/`，
随时可以搬回来。

## 生效

```bash
~/Documents/code/rule/sync-global-agent-standards.sh
```

同步脚本里的 `apply_skill_ignore` 负责双向搬运：

- 清单外 → 移到 `~/.agents/skills.disabled/`，并清掉 Cursor / WorkBuddy 的旧链接
- 清单内且 `skills.disabled/` 里有 → 搬回 `~/.agents/skills/`

`seed_canonical_from_mirror`（用 Git 镜像自愈 canonical）和 `sync_skills`（发链接）
都会跳过清单外的 skill，所以**每日 09:00 的同步不会把它们复活**。

## 恢复某个 skill

在 `keep.txt` 里加一行名字（或在 `ignore.txt` 里注释掉那一行），重跑同步即可：

```bash
# 例如想用 Remotion 做视频
printf 'remotion-create\n' >> ~/Documents/code/rule/skills/keep.txt
~/Documents/code/rule/sync-global-agent-standards.sh
```

## 2026-11-01 首次收敛

202 → 69。砍掉的主要是：营销长尾 38、重复的工程流程 ADDyosmani 15、UI 美化重复
（jakubkrehel 11 + ibelick 4）、钉钉 15（本机无连接器）、caveman 5、ctx 运维类 2、
ponytail 3、taste 2、vercel 4、graphify / impeccable / diagnosing-bugs 各 1。
