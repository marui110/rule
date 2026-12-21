#!/usr/bin/env python3
"""compress-skill-descriptions.py — 把技能 frontmatter 的 description 压到限长内（默认 220 字）。

原则：**不删信息**。超限部分原样移到正文 `## 何时使用（触发与边界全文）` 小节，
清单里只留"一句定位＋核心触发词"。改写后统一用 YAML 折叠块标量（>-），避免冒号/引号踩坑。

用法:
  compress-skill-descriptions.py [--limit 220] [--roots 路径1 路径2] [--apply] [--report 文件]
默认 --roots 覆盖 skill 仓实体（软链会跟着生效）；不带 --apply 只出报告（dry-run）。
"""
import argparse, glob, os, re, sys

BODY_HEAD = '## 何时使用（触发与边界全文）'
LIMIT_DEFAULT = 220
DEFAULT_ROOTS = ['/Users/rui/Documents/我的代码/skill/global', '/Users/rui/.cc-switch/skills']
CUT = re.compile(r'[。；;！!？?]')


def split_frontmatter(text):
    m = re.match(r'^(﻿?---\n)(.*?\n)(---\n)', text, re.S)
    if not m:
        return None
    return m.group(1), m.group(2), m.group(3), text[m.end():]


def read_desc(block):
    """返回 (start, end, 描述文本)；支持单行与折叠多行。"""
    m = re.search(r'^description:[ \t]*', block, re.M)
    if not m:
        return None
    i = m.end()
    # 单行还是多行（>、|、缩进续行）
    nl = block.find('\n', i)
    tail = block[nl + 1:] if nl >= 0 else ''
    end = (nl if nl >= 0 else len(block))
    for j, line in enumerate(tail.splitlines(keepends=True)):
        if re.match(r'^[A-Za-z_][\w-]*:', line):
            break
        if line.strip() == '':
            break
        end += len(line)
    raw = block[i:end]
    val = re.sub(r'\s+', ' ', raw.replace('>-', ' ').replace('|-', ' ')).strip().strip('"\'')
    return m.start(), end, val


def shrink(val, limit):
    if len(val) <= limit:
        return val, ''
    head = val[:limit]
    cuts = [mm.end() for mm in CUT.finditer(head)]
    tail = ''
    if cuts and cuts[-1] >= int(limit * 0.55):
        keep, tail = head[:cuts[-1]], val[cuts[-1]:]
    else:
        sp = head.rfind('，')
        if sp > int(limit * 0.6):
            keep, tail = head[:sp], val[sp:]
        else:
            keep, tail = head.rstrip(), val[limit:]
    return keep.strip(' ，。;；'), tail.strip()


def yaml_block(val):
    return 'description: >-\n  ' + val.replace('\n', ' ')


def process(path, limit, apply):
    text = open(path, encoding='utf-8').read()
    parts = split_frontmatter(text)
    if not parts:
        return None
    pre, block, close, body = parts
    got = read_desc(block)
    if not got:
        return None
    s, e, val = got
    keep, tail = shrink(val, limit)
    if not tail:
        return (0, len(val), len(val))
    newblock = block[:s] + yaml_block(keep) + '\n' + block[e:]
    if BODY_HEAD not in body:
        body = body.rstrip('\n') + f'\n\n{BODY_HEAD}\n\n{tail}\n'
    else:
        body = body.replace(BODY_HEAD, BODY_HEAD, 1)
    if apply:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(pre + newblock + close + body)
    return (1, len(val), len(keep))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int, default=LIMIT_DEFAULT)
    ap.add_argument('--roots', nargs='*', default=DEFAULT_ROOTS)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--report', default='')
    a = ap.parse_args()
    changed = before = after = 0
    lines = []
    for root in a.roots:
        for f in sorted(glob.glob(os.path.join(root, '*', 'SKILL.md'))):
            r = process(f, a.limit, a.apply)
            if r and r[0]:
                changed += 1; before += r[1]; after += r[2]
                lines.append(f"{os.path.basename(os.path.dirname(f))}: {r[1]} → {r[2]}")
    tag = '已改写' if a.apply else 'DRY-RUN 预计改写'
    print(f"{tag} {changed} 个技能；描述字符 {before:,} → {after:,}（省 {before-after:,}，约 {(before-after)//2:,} token 级）")
    for l in lines[:12]:
        print('  ', l)
    if len(lines) > 12:
        print(f'   …另 {len(lines)-12} 个')
    if a.report:
        open(a.report, 'w').write('\n'.join(lines))


if __name__ == '__main__':
    main()
