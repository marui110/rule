#!/usr/bin/env python3
"""apply-grok-skill-ignore.py — 生成并写入 ~/.grok/config.toml 的 [skills] ignore 列表。

背景：Grok Build 的技能清单是 **多根并集**（~/.grok/skills ∪ ~/.agents/skills ∪
经 compat 扫到的 ~/.claude/skills、~/.cursor/skills）。实测 `grok inspect` 在 2026-12-21
显示 328 条——只裁 ~/.grok/skills 的桥接并不能降低清单，必须按名字 ignore。

保留集 = rule/skills/host-core.grok.json ∪ dingtalk-*（编排/文档宿主仍需要）。
用法: apply-grok-skill-ignore.py [--dry-run]
"""
import argparse, glob, json, os, re, shutil, time

CORE = '/Users/rui/Documents/我的代码/rule/skills/host-core.grok.json'
CFG = os.path.expanduser('~/.grok/config.toml')
ROOTS = ['/Users/rui/.grok/skills', '/Users/rui/.agents/skills',
         '/Users/rui/.claude/skills', '/Users/rui/.cursor/skills']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    names_all = set()
    for r in ROOTS:
        names_all |= {os.path.basename(p) for p in glob.glob(r + '/*') if os.path.isdir(p) or os.path.islink(p)}
    keep = (set(json.load(open(CORE))['core']) | {n for n in names_all if n.startswith('dingtalk-')})
    names = set()
    for r in ROOTS:
        names |= {os.path.basename(p) for p in glob.glob(r + '/*') if os.path.isdir(p) or os.path.islink(p)}
    keep &= names
    drop = sorted(names - keep)
    paths, seen = [], set()
    for n in drop:
        for r in ROOTS:
            p = os.path.join(r, n)
            if os.path.exists(p) or os.path.islink(p):
                q = p.replace(os.path.expanduser('~'), '~')
                if q not in seen:
                    seen.add(q); paths.append(q)
    print(f"并集 {len(names)} 条 → 保留 {len(keep)} / 忽略 {len(paths)} 条路径")
    if a.dry_run:
        print('DRY-RUN 未写配置'); return
    arr = '[skills]\nignore = [\n' + ',\n'.join(f'    "{p}"' for p in sorted(paths)) + '\n]\n'
    t = open(CFG, encoding='utf-8').read()
    shutil.copy2(CFG, f'{CFG}.bak_{time.strftime("%Y%m%d-%H%M%S")}')
    m = re.search(r'^\[skills\]\n(?:[^\n]*\n)*?(?=^\[|\Z)', t, re.M)
    t = (t[:m.start()] + arr) if m else (t.rstrip('\n') + '\n\n' + arr)
    open(CFG, 'w', encoding='utf-8').write(t)
    print('已写入 [skills]ignore（含时间戳备份）')


if __name__ == '__main__':
    main()
