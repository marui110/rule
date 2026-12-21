#!/usr/bin/env python3
"""skill-usage-log.py — PostToolUse 钩子：记录技能被调用的事实，供两周后按热度裁剪。

写 ~/.orca/skill-usage.jsonl，每行 {"ts","host","skill","session","cwd"}
宿主判定：ORCA 会话取 bot 名，其余按 APP/进程线索归为 claude/grok/cursor/workbuddy/unknown。
任何异常都静默放行（不得影响正常工作）。
"""
import sys, os, json, time


def host_of(cwd=''):
    if os.environ.get('ORCA_BOT_NAME'):
        return 'orca:' + os.environ['ORCA_BOT_NAME']
    if os.environ.get('ORCA_APP_VERSION') or '/.orca/bots/' in cwd:
        name = ''
        if '/.orca/bots/' in cwd:
            home = cwd.split('/.orca/bots/')[1].split('/')[0]
            try:
                name = json.load(open(os.path.expanduser(f'~/.orca/bots/{home}/bot.json'))).get('name', '')
            except Exception:
                name = home
        return 'orca:' + (name or 'session')
    p = (os.environ.get('__CFBundleIdentifier') or os.environ.get('TERM_PROGRAM') or '').lower()
    for k in ('workbuddy', 'grok', 'cursor'):
        if k in p:
            return k
    return 'claude'


def main():
    try:
        ev = json.load(sys.stdin)
    except Exception:
        ev = {}
    if (ev.get('tool_name') or ev.get('tool') or '') != 'Skill':
        return
    cwd0 = ev.get('cwd') or os.getcwd()
    ti = ev.get('tool_input') or ev.get('toolInput') or ev.get('input') or {}
    skill = ti.get('skill') or ti.get('name') or ''
    if not skill:
        return
    rec = {'ts': time.strftime('%Y-%m-%dT%H:%M:%S%z'), 'host': host_of(cwd0), 'skill': skill,
           'session': (ev.get('session_id') or '')[:8], 'cwd': cwd0[:120]}
    path = os.path.expanduser('~/.orca/skill-usage.jsonl')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
