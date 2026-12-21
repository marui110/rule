#!/usr/bin/env python3
"""polish-skill-descriptions.py — 收尾：让被截断的 description 停在句末，碎片移入正文小节。

避免"…asks to create,"这种半句结尾；已有「## 何时使用（触发与边界全文）」小节则追加，不重复。
用法: polish-skill-descriptions.py [--roots 路径 …] [--apply]
"""
import argparse, glob, os, re

H = '## 何时使用（触发与边界全文）'
SENT = re.compile(r'(?<=[A-Za-z0-9\)%])[.!?](?=\s|$)|[。！？；]')


def block_of(t):
    m = re.match(r'^(---\n)(.*?\n)(---\n)', t, re.S)
    if not m:
        return None
    return m.group(1), m.group(2), m.group(3), t[m.end():]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--roots', nargs='*', default=['/Users/rui/Documents/我的代码/skill/global',
                                                   '/Users/rui/.cc-switch/skills',
                                                   '/Users/rui/.agents/skills'])
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    fixed = 0
    for root in a.roots:
        for f in sorted(glob.glob(os.path.join(root, '*', 'SKILL.md'))):
            t = open(f, encoding='utf-8').read()
            parts = block_of(t)
            if not parts:
                continue
            pre, block, close, body = parts
            dm = re.search(r'^description:[ \t]*([^\n]*)(\n(?:[ \t]+[^\n]*\n?)*)', block, re.M)
            if not dm:
                continue
            head, cont = dm.group(1).strip(), dm.group(2)
            folded = head in ('>-', '>', '|', '|-', '|+')
            val = re.sub(r'\s+', ' ', (re.sub(r'^[ \t]+', '', cont) if folded else head.strip('"\''))).strip()
            if len(val) < 40:
                continue
            cuts = [x.end() for x in SENT.finditer(val)]
            if not cuts:
                continue
            tail = ''
            last = cuts[-1]
            if len(val) - last >= 25 and last >= int(len(val) * .5):
                tail, val = val[last:], val[:last].strip()
            elif val[-1] in ',，;；:：-—(':
                prev = [c for c in cuts if c < len(val)]
                if not prev or prev[-1] < int(len(val) * .5):
                    continue
                tail, val = val[prev[-1]:], val[:prev[-1]].strip()
            else:
                continue
            tail = tail.strip()
            if BODY_exists := (H in body):
                if tail and tail not in body:
                    body = body.replace(H, H + '\n\n' + tail, 1)
            else:
                body = body.rstrip('\n') + f'\n\n{H}\n\n{tail}\n'
            nb = block[:dm.start()] + 'description: >-\n  ' + val + '\n' + block[dm.end():]
            if a.apply:
                with open(f, 'w', encoding='utf-8') as fh:
                    fh.write(pre + nb + close + body)
            fixed += 1
    print(f"{'已收尾' if a.apply else 'DRY-RUN 待收尾'} {fixed} 个 description")


if __name__ == '__main__':
    main()
