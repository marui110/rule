#!/usr/bin/env python3
"""skill-budget-check.py — 每会话技能清单预算与铁律资产体检（可进 CI / 周审）。

检查：
 1) 各宿主桥接面：条目数、断链、description 合计字符与 >220 字条数
 2) 核心清单一致性：~/.claude|.cursor|.grok 是否等于 rule/skills/host-core.json
 3) 铁律资产在位：deliver-guard.py / office-write-guard.py 存在，且两宿主 settings 已注册
退出码：0 通过；1 有违规（附明细）
用法: skill-budget-check.py [--limit 220] [--quiet]
"""
import argparse, glob, json, os, re, sys

HOSTS = {'claude': '~/.claude/skills', 'cursor': '~/.cursor/skills',
         'grok': '~/.grok/skills', 'workbuddy': '~/.workbuddy/skills'}
CORE_FILE = '/Users/rui/Documents/我的代码/rule/skills/host-core.json'
SCRIPTS = ['/Users/rui/Documents/我的代码/rule/scripts/deliver-guard.py',
           '/Users/rui/Documents/我的代码/rule/scripts/office-write-guard.py']
SETTINGS = {'claude': '~/.claude/settings.json', 'workbuddy': '~/.workbuddy/settings.json'}  # Grok 不装办公闸（12-21 主人裁定）


def desc_of(f):
    try:
        t = open(f, encoding='utf-8', errors='ignore').read(9000)
    except Exception:
        return None
    m = re.match(r'^---\n(.*?)\n---', t, re.S)
    if not m:
        return None
    fm = m.group(1).splitlines(); i = 0
    while i < len(fm):
        if fm[i].startswith('description:'):
            h = fm[i][len('description:'):].strip()
            if h in ('>-', '>', '|', '|-', '|+'):
                buf = []
                i += 1
                while i < len(fm) and (fm[i].startswith('  ') or not fm[i].strip()):
                    if fm[i].strip():
                        buf.append(fm[i].strip())
                    i += 1
                return ' '.join(buf)
            return h.strip('"\'')
        i += 1
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=220)
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args()
    bad = []
    core = set(json.load(open(CORE_FILE))['core']) if os.path.exists(CORE_FILE) else None
    if core is None:
        bad.append('缺 rule/skills/host-core.json（跑 apply-host-skill-core.py --set-core）')
    for h, pat in HOSTS.items():
        d = os.path.expanduser(pat)
        if not os.path.isdir(d):
            continue
        dirs = [p for p in glob.glob(d + '/*') if os.path.isdir(p) or os.path.islink(p)]
        dang = [p for p in dirs if os.path.islink(p) and not os.path.exists(p)]
        lens = [len(x) for x in (desc_of(os.path.join(p, 'SKILL.md')) or '' for p in dirs) if x]
        over = sum(1 for L in lens if L > a.limit)
        tot = sum(lens)
        if not a.quiet:
            print(f"{h:10s} 条目 {len(dirs):4d} · 描述 {tot:7,d} 字符 ≈{tot//2:6,d} token · >{a.limit}字 {over:3d} · 断链 {len(dang)}")
        if dang:
            bad.append(f'{h} 断链 {len(dang)}: ' + ', '.join(os.path.basename(x) for x in dang[:5]))
        if over:
            bad.append(f'{h} 有 {over} 条描述超 {a.limit} 字（跑 compress-skill-descriptions.py）')
        if h in ('claude', 'cursor', 'grok'):
            per = os.path.expanduser(f'/Users/rui/Documents/我的代码/rule/skills/host-core.{h}.json')
            use = set(json.load(open(per))['core']) if os.path.exists(per) else core
            names = {os.path.basename(p) for p in dirs}
            miss, extra = sorted(use - names), sorted(names - use)
            if miss or extra:
                bad.append(f'{h} 与 {os.path.basename(per)} 不一致：缺 {len(miss)} / 多 {len(extra)}')
            continue
        if False:
            names = {os.path.basename(p) for p in dirs}
            miss, extra = sorted(core - names), sorted(names - core)
            if miss or extra:
                bad.append(f'{h} 与核心清单不一致：缺 {len(miss)} / 多 {len(extra)}'
                           f'（跑 apply-host-skill-core.py --hosts ~/.{h}/skills --apply）')
    for s in SCRIPTS:
        if not os.path.exists(s):
            bad.append(f'缺脚本 {s}')
    for h, st in SETTINGS.items():
        p = os.path.expanduser(st)
        if not os.path.exists(p):
            continue
        t = open(p, encoding='utf-8').read()
        if 'office-write-guard.py' not in t:
            bad.append(f'{h} settings 未注册办公文件铁律钩子（跑 install-office-guard.py）')
    print(('体检通过：' if not bad else '体检发现问题：') + f'{len(bad)} 项')
    for b in bad:
        print('  ✗', b)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
