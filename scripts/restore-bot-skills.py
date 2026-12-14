#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""换机后恢复各 bot 的技能装载：rule/skills 主副本 → 各 bot skills/，并建 .claude/.agents 软链。
用法：python3 restore-bot-skills.py [--dry-run]"""
import os, sys, glob, json, shutil, subprocess, argparse

RULE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(RULE, 'skills')
SETS = json.load(open(os.path.join(RULE, 'bots', 'skill-sets.json'), encoding='utf-8'))['sets']
BOTS = os.path.expanduser('~/.orca/bots')

ap = argparse.ArgumentParser(); ap.add_argument('--dry-run', action='store_true'); a = ap.parse_args()

live = {}
if os.path.isdir(BOTS):
    for d in sorted(glob.glob(BOTS + '/*')):
        cfg = os.path.join(d, 'bot.json')
        if os.path.exists(cfg):
            live[json.load(open(cfg, encoding='utf-8'))['name']] = d
if not live:
    sys.exit('未找到 ~/.orca/bots/*/bot.json——先建 bot（restore-machine.sh 第 6 步）再跑本脚本')

miss = [s for ls in SETS.values() for s in ls if not os.path.isfile(os.path.join(SRC, s, 'SKILL.md'))]
if miss:
    print('主副本缺失（先回拷再恢复）:', sorted(set(miss)))

for name, d in live.items():
    want = SETS.get(name)
    if want is None:
        print(f'  跳过 {name}：skill-sets.json 无该 bot 条目（先按现状补清单）')
        continue
    tgt = os.path.join(d, 'skills'); os.makedirs(tgt, exist_ok=True)
    done = 0
    for s in want:
        src = os.path.join(SRC, s)
        if not os.path.isdir(src):
            continue
        dst = os.path.join(tgt, s)
        if a.dry_run:
            done += 1; continue
        if os.path.islink(dst):
            os.remove(dst)
        elif os.path.isdir(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst); done += 1
    if not a.dry_run:
        for sub in ('.claude/skills', '.agents/skills'):
            td = os.path.join(d, sub)
            # 2026-12-13 修（事故复现）：Orca 现行设计把 .claude/skills 与 .agents/skills
            # 直接做成 → ../skills 的软链（开聊自动建），挂载已自带；本重建循环若照常执行，
            # 会穿透该软链把 skills 主目录整个清空。软链形态一律跳过。
            if os.path.islink(td):
                continue
            os.makedirs(td, exist_ok=True)
            for x in list(os.listdir(td)):
                p = os.path.join(td, x)
                if os.path.islink(p):
                    os.remove(p)
                elif os.path.isdir(p):
                    shutil.rmtree(p)   # 独立 td（无 Orca 软链）时清旧真实副本，防 symlink 撞 FileExistsError
                else:
                    os.remove(p)
            for s in want:
                if os.path.isdir(os.path.join(tgt, s)):
                    os.symlink(os.path.join(tgt, s), os.path.join(td, s))
    print(f'  {name:<12} 装载 {done}/{len(want)}')
print('完成。校验：逐个 bot 比对 skills 目录数与 .claude/skills 链接数是否相等。')
