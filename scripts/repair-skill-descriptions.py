#!/usr/bin/env python3
"""repair-skill-descriptions.py — 修压缩脚本留下的两类脏值：
   1) 原 frontmatter 用 `description: >` / `|` 块标量时，值首字符残留 '>' / '|'（宿主渲染成 &gt;）
   2) 仍超上限的描述再切一次，溢出文本并入正文「何时使用」小节
用法: repair-skill-descriptions.py [--limit 220] [--apply]
"""
import argparse, glob, os, re

BODY_HEAD = '## 何时使用（触发与边界全文）'
CUT = re.compile(r'[。；;！!？?]')
LEAD = re.compile(r'^[>|][-+]?[0-9]*\s*')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=220)
    ap.add_argument('--roots', nargs='*', default=['/Users/rui/Documents/我的代码/skill/global',
                                                   '/Users/rui/.cc-switch/skills'])
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    fixed_lead = retarget = 0
    for root in a.roots:
        for f in sorted(glob.glob(os.path.join(root, '*', 'SKILL.md'))):
            t = open(f, encoding='utf-8').read()
            m = re.match(r'^(---\n)(.*?\n)(---\n)', t, re.S)
            if not m:
                continue
            pre, block, close, body = m.group(1), m.group(2), m.group(3), t[m.end():]
            dm = re.search(r'^description:[ \t]*([^\n]*)(\n(?:[ \t]+[^\n]*\n?)*)', block, re.M)
            if not dm:
                continue
            head, cont = dm.group(1).strip(), dm.group(2)
            folded = head in ('>-', '>', '|', '|-', '|+')
            val = (re.sub(r'^[ \t]+', '', cont) if folded else head.strip('"\''))
            val = re.sub(r'\s+', ' ', val).strip()
            newval, changed = val, False
            if LEAD.match(newval):                      # 去掉残留的 '>' '|' 标记
                newval = LEAD.sub('', newval).strip(); changed = True
            tail = ''
            if len(newval) > a.limit:
                h = newval[:a.limit]
                cuts = [x.end() for x in CUT.finditer(h)]
                cut = cuts[-1] if cuts and cuts[-1] >= int(a.limit * .55) else a.limit
                tail = newval[cut:].strip()
                newval = newval[:cut].strip(' ，。;；')
                retarget += 1
            if not changed and not tail:
                continue
            fixed_lead += 1 if changed else 0
            newblock = block[:dm.start()] + 'description: >-\n  ' + newval.replace('\n', ' ') + '\n' + block[dm.end():]
            if tail:
                if BODY_HEAD in body:
                    body = body.replace(BODY_HEAD, BODY_HEAD + '\n\n' + tail, 1)
                else:
                    body = body.rstrip('\n') + f'\n\n{BODY_HEAD}\n\n{tail}\n'
            if a.apply:
                with open(f, 'w', encoding='utf-8') as fh:
                    fh.write(pre + newblock + close + body)
    print(f"{'已修' if a.apply else 'DRY-RUN 待修'} {fixed_lead} 个描述（残留块标量 {fixed_lead}）；再切溢出 {retarget} 个")


if __name__ == '__main__':
    main()
