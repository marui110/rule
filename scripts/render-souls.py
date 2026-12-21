#!/usr/bin/env python3
"""render-souls.py — 用 shared-clauses 单一真相源渲染各 bot SOUL 的公共条款区块（幂等）。

区块标记：`<!-- BEGIN:块id -->` … `<!-- END:块id -->`
策略：已有标记 → 用块内容替换；无标记但存在旧版正文 → 按候选正则包成标记区；都没有 → 插入到指定段落末尾。
用法: render-souls.py [--check|--apply] [--mirror-homes]
退出码：--check 时有漂移/未锚定 → 1。
"""
import argparse, glob, json, os, re, shutil

CLAUSES = '/Users/rui/Documents/我的代码/rule/global/shared-clauses.md'
SOULS = sorted(glob.glob('/Users/rui/Documents/我的代码/rule/bots/*/SOUL.md'))

# (块id, 候选锚点正则, 兜底插入段落)
PLAN = [
    ('first-requirement', [r'^> \*\*第一要求.*?\n\n'], None),
    ('chief-standard', [r'^> \*\*主智能体标准.*?\n\n'], None),
    ('office-iron-law', [r'^- \*\*办公文件编辑铁律.*?(?=\n(?:- |## |\Z))',
                         r'^\d+\. \*\*办公文件编辑铁律.*?(?=\n\d+\. |\n## |\Z)'], 'Never'),
    ('redlines', [r'^- [^\n]*内部商机[^\n]*\n', r'^- \*\*红线\*\*.*?(?=\n(?:- |## |\Z))'], None),
]


def blocks():
    t = open(CLAUSES, encoding='utf-8').read()
    return {m.group(1): m.group(2).strip('\n') for m in
            re.finditer(r'^## @([\w-]+)\s*\n(.*?)(?=^## @|\Z)', t, re.M | re.S)}


def marked(t, bid):
    return re.compile(rf'<!-- BEGIN:{bid} -->.*?<!-- END:{bid} -->', re.S)


def wrap(t, bid, body):
    """返回 (新文本, 状态) 状态∈ replaced / wrapped / inserted / noop / noanchor"""
    rx = marked(t, bid)
    if rx.search(t):
        new = rx.sub(lambda m: f'<!-- BEGIN:{bid} -->\n{body}\n<!-- END:{bid} -->', t, count=1)
        return (new, 'replaced') if new != t else (t, 'noop')
    return t, None


def insert_region(t, bid, body, sec):
    m = re.search(rf'^## {re.escape(sec)}\s*$', t, re.M)
    if not m:
        return t, 'noanchor'
    nxt = re.search(r'^## ', t[m.end():], re.M)
    end = m.end() + (nxt.start() if nxt else len(t) - m.end())
    chunk = f'\n<!-- BEGIN:{bid} -->\n{body}\n<!-- END:{bid} -->\n'
    return t[:end].rstrip('\n') + '\n' + chunk + t[end:], 'inserted'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--mirror-homes', action='store_true')
    a = ap.parse_args()
    B = blocks()
    log = []
    for f in SOULS:
        name = os.path.basename(os.path.dirname(f))
        t = open(f, encoding='utf-8').read()
        orig = t
        for bid, pats, sec in PLAN:
            if bid not in B:
                continue
            if name == '个人助理' and bid in ('office-iron-law', 'chief-standard', 'first-requirement'):
                continue          # Chief 版硬规则 2 全文即真相源，不回包
            body = B[bid]
            t, st = wrap(t, bid, body)
            if st in ('replaced', 'noop', 'inserted'):
                if st == 'replaced':
                    log.append(f'{name}:{bid} 内容刷新')
                continue
            done = False
            for p in pats:                      # 包旧版正文
                m = re.search(p, t, re.M | re.S)
                if m and m.group(0).strip():
                    t = t[:m.start()] + f'<!-- BEGIN:{bid} -->\n{body}\n<!-- END:{bid} -->\n' + \
                        (t[m.end():] if not t[m.end():].startswith('\n') else t[m.end():])
                    log.append(f'{name}:{bid} 包标记（旧文删除）')
                    done = True
                    break
            if done:
                continue
            if sec:
                t, st2 = insert_region(t, bid, body, sec)
                log.append(f'{name}:{bid} {"新注入" if st2=="inserted" else "缺 "+sec+" 段"}')
            else:
                log.append(f'{name}:{bid} 无锚点（跳过）')
        if a.apply and t != orig:
            with open(f, 'w', encoding='utf-8') as fh:
                fh.write(t)
    if a.mirror_homes and a.apply:
        for bot in glob.glob('/Users/rui/.orca/bots/*/bot.json'):
            home = os.path.dirname(bot)
            try:
                nm = json.load(open(bot)).get('name')
            except Exception:
                continue
            src, dst = f'/Users/rui/Documents/我的代码/rule/bots/{nm}/SOUL.md', os.path.join(home, 'SOUL.md')
            if os.path.exists(src) and os.path.exists(dst) and open(src).read() != open(dst).read():
                shutil.copy2(src, dst)
                log.append(f'镜像 home SOUL → {nm}')
    print(f"{'检查' if a.check else '渲染'} 完成，处理项 {len(log)}")
    for l in log[:18]:
        print('  ', l)
    bad = [l for l in log if '缺 ' in l and '无锚点' not in l]   # 无锚点=该 bot 本就没有此条款，不算漂移
    if a.check:
        raise SystemExit(1 if bad or any('刷新' in l or '包标记' in l or '新注入' in l for l in log) else 0)


if __name__ == '__main__':
    main()
