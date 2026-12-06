#!/usr/bin/env python3
"""skill 链重建：~/.agents/skills 软链指向 skill 仓 global/ 实体（幂等）。"""
import argparse, pathlib
ap = argparse.ArgumentParser(); ap.add_argument('--skill-root', required=True); ap.add_argument('--dry-run', action='store_true')
a = ap.parse_args()
root = pathlib.Path(a.skill_root).expanduser().resolve() / 'global'
agg = pathlib.Path.home() / '.agents' / 'skills'
agg.mkdir(parents=True, exist_ok=True)
n = 0
for d in sorted(root.iterdir()):
    if not (d / 'SKILL.md').exists(): continue
    tgt = agg / d.name
    if tgt.is_symlink() and tgt.resolve().parent.parent == root: continue
    print(('DRY ' if a.dry_run else '') + f'link {tgt} -> {d}'); n += 1
    if not a.dry_run:
        tgt.unlink(missing_ok=True); tgt.symlink_to(d)
print(f'链接处理 {n} 条')
