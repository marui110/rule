#!/usr/bin/env python3
"""apply-host-skill-core.py — 按"核心清单"裁剪各宿主的技能桥接，砍掉每会话的清单固定开销。

核心清单默认 = ~/.claude/skills 现有条目（135，已按职责筛过）。
被移除的链接不删实体，只在账本里记下 (名称 → 真实路径)，随时 --restore 还原。

用法:
  apply-host-skill-core.py --hosts /Users/rui/.grok/skills [--dry-run|--apply|--restore]
  apply-host-skill-core.py --set-core            # 把当前 ~/.claude/skills 冻结为核心清单文件
账本: ~/.orca/deliver-ledger/skill-core.json
"""
import argparse, glob, json, os, time, pathlib

LEDGER = os.path.expanduser('~/.orca/deliver-ledger/skill-core.json')
CORE_FILE = os.environ.get('HOST_CORE_FILE', '/Users/rui/Documents/我的代码/rule/skills/host-core.json')
LIBS = ['/Users/rui/Documents/我的代码/skill/global', '/Users/rui/.cc-switch/skills',
        '/Users/rui/.agents/skills', '/Users/rui/Documents/我的代码/skill/codeskill',
        '/Users/rui/Documents/我的代码/skill/ui-skills/skills']


def load():
    return json.load(open(LEDGER)) if os.path.exists(LEDGER) else {'removed': {}}


def save(d):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    json.dump(d, open(LEDGER, 'w'), ensure_ascii=False, indent=1)


def core_names(path=None):
    path = path or CORE_FILE
    if os.path.exists(path):
        return set(json.load(open(CORE_FILE))['core'])
    return {os.path.basename(p) for p in glob.glob('/Users/rui/.claude/skills/*')
            if os.path.isdir(p) or os.path.islink(p)}


def resolve(name):
    for lib in LIBS:
        p = os.path.join(lib, name)
        if os.path.isdir(p):
            return os.path.realpath(p)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--hosts', nargs='*', default=['/Users/rui/.grok/skills'])
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--restore', action='store_true')
    ap.add_argument('--set-core', action='store_true')
    ap.add_argument('--core-file', default='')
    a = ap.parse_args()
    global CORE_FILE
    if a.core_file:
        CORE_FILE = os.path.abspath(os.path.expanduser(a.core_file))
    if a.set_core:
        names = sorted(core_names())
        pathlib.Path(CORE_FILE).write_text(json.dumps(
            {'updated': time.strftime('%Y-%m-%d %H:%M'), 'core': names}, ensure_ascii=False, indent=1))
        print(f'核心清单已冻结 {len(names)} 条 → {CORE_FILE}')
        return
    core = core_names()
    led = load()
    for host in a.hosts:
        cur = {os.path.basename(p): p for p in glob.glob(host + '/*')
               if os.path.isdir(p) or os.path.islink(p)}
        drop = sorted(set(cur) - core)
        add = sorted(core - set(cur))
        print(f"{host}: 现有 {len(cur)} · 核心 {len(core)} · 待移除 {len(drop)} · 待补链 {len(add)}")
        if not a.apply:
            print('   DRY-RUN（--apply 才动）'); continue
        for n in drop:
            tgt = os.path.realpath(cur[n])
            os.unlink(cur[n]) if os.path.islink(cur[n]) else None
            led['removed'].setdefault(host, {})[n] = {'target': tgt, 'ts': time.strftime('%Y-%m-%d %H:%M')}
        for n in add:
            t = resolve(n)
            if t and not os.path.exists(os.path.join(host, n)):
                os.symlink(t, os.path.join(host, n))
        save(led)
        print(f"   已执行：移除 {len(drop)}（账本可还原），补链 {len(add)}")
    if a.restore:
        for host, items in led.get('removed', {}).items():
            for n, v in items.items():
                dst = os.path.join(host, n)
                if not os.path.exists(dst) and os.path.isdir(v['target']):
                    os.symlink(v['target'], dst)
            print(f"   已还原 {host}: {len(items)} 条")
        led['removed'] = {}
        save(led)


if __name__ == '__main__':
    main()
