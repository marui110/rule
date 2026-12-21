#!/usr/bin/env python3
"""install-office-guard.py — 装机/换机时重装「办公文件编辑铁律」钩子（幂等）

做三件事：
 1) 确保解释器有 python-docx / python-pptx / openpyxl（用 rule 的 ppt-venv，缺则建）
 2) 把 rule/scripts/office-write-guard.py 注册进 ~/.claude/settings.json 的 PreToolUse + PostToolUse
 3) 备份 settings.json（时间戳）并打印结果；--dry-run 只报不动
"""
import json, os, shutil, subprocess, sys, time

RULE = '/Users/rui/Documents/我的代码/rule'
VENV = os.path.expanduser('~/.orca/tools/ppt-venv')
HOOK = f'{RULE}/scripts/office-write-guard.py'
# 2026-12-21 主人裁定：Grok Build 不装办公闸（只保留 KB 钩子与技能埋点），故此处只覆盖 Claude/Orca 与 WorkBuddy。
# 如需恢复 Grok：把 ~/.grok/hooks/kb.json 加进本列表，并同步 [compat.claude] hooks 取值。
SETTINGS_LIST = [os.path.expanduser('~/.claude/settings.json'),      # Claude Code + 全部 Orca bot
                 os.path.expanduser('~/.workbuddy/settings.json')]   # WorkBuddy（同套 hook schema）
DRY = '--dry-run' in sys.argv


def sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)


def ensure_python():
    py = f'{VENV}/bin/python'
    if not os.path.exists(py):
        print('建 venv', VENV)
        if not DRY:
            sh(f'python3 -m venv {VENV}')
    r = sh(f'{py} -c "import docx, pptx, openpyxl"')
    if r.returncode:
        print('装依赖 python-docx python-pptx openpyxl')
        if not DRY:
            sh(f'python3 -m pip install -q --index-url https://mirrors.aliyun.com/pypi/simple/ '
               f'--python {py} python-docx python-pptx openpyxl 2>/dev/null || '
               f'{py} -m pip install -q --index-url https://mirrors.aliyun.com/pypi/simple/ '
               f'python-docx python-pptx openpyxl')
            r = sh(f'{py} -c "import docx, pptx, openpyxl"')
    print('  解释器:', py, 'OK' if r.returncode == 0 else f'失败({r.stderr.strip()[:80]})')
    return py


def install_hook(py):
    for SETTINGS in SETTINGS_LIST:
        if not os.path.exists(SETTINGS):
            print('无', SETTINGS, '跳过'); continue
        _install_one(py, SETTINGS)


def _install_one(py, SETTINGS):
    d = json.load(open(SETTINGS))
    hooks = d.setdefault('hooks', {})
    cmd_pre, cmd_post = f'/usr/bin/python3 "{HOOK}" pre', f'/usr/bin/python3 "{HOOK}" post'
    added = []
    for ev, matcher, cmd in (('PreToolUse', 'Write|Edit|MultiEdit|Bash', cmd_pre),
                             ('PostToolUse', 'Write|Edit|MultiEdit|Bash', cmd_post)):
        lst = hooks.setdefault(ev, [])
        if any('office-write-guard.py' in h.get('command', '') for e in lst for h in e.get('hooks', [])):
            print(f'  {SETTINGS.split("/")[-2]} {ev} 已注册'); continue
        lst.append({'matcher': matcher, 'hooks': [{'type': 'command', 'command': cmd, 'timeout': 180,
                                                   'statusMessage': '办公文件铁律闸'}]})
        added.append(ev)
    if added and not DRY:
        bak = f'{SETTINGS}.bak_{time.strftime("%Y%m%d-%H%M%S")}'
        shutil.copy2(SETTINGS, bak)
        tmp = SETTINGS + '.tmp'
        json.dump(d, open(tmp, 'w'), ensure_ascii=False, indent=2)
        os.replace(tmp, SETTINGS)
        print(f'  {SETTINGS} 注册 {added}；备份 → {bak}')


if __name__ == '__main__':
    print(('DRY-RUN ' if DRY else '') + '办公文件铁律钩子安装')
    install_hook(ensure_python())
