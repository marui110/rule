#!/usr/bin/env python3
"""office-write-guard — Claude Code 钩子：办公文件（Word/PPT/Excel）写入前强制走铁律闸。

PreToolUse(Write|Edit|MultiEdit|Bash)：命中办公文件路径 → `deliver-guard.py pre`
    · 占用（Office 未关／~$ 锁）→ deny（铁律A）
    · 现件 ≠ 基线（主人改过）→ deny，要求先 diff 取禁改清单（铁律B）
    · 首次见到的文件 → 先备份再建基线，放行
PostToolUse(同名 matcher)：我写成功后 `mark` 刷新基线，下一轮才能判断"是不是主人又改了"。
非办公文件、只读命令、闸自身的管理命令一律放行，不阻塞正常工作。
"""
import sys, os, json, re, subprocess

GUARD = '/Users/rui/Documents/我的代码/rule/scripts/deliver-guard.py'
CANDS = ['/Users/rui/.orca/tools/ppt-venv/bin/python', '/tmp/docxenv/bin/python', '/usr/bin/python3']


def pick_py():
    for c in CANDS:
        if not os.path.exists(c):
            continue
        import subprocess as sp
        r = sp.run([c, '-c', 'import docx,pptx,openpyxl'], capture_output=True)
        if r.returncode == 0:
            return c
    return '/usr/bin/python3'


PY = pick_py()
TOOLS = ('Write', 'Edit', 'MultiEdit', 'NotebookEdit', 'Bash')
OFFICE = re.compile(r'(/[^\s"\'`|&;()<>*?]+?\.(?:docx|pptx|xlsx|doc|ppt|xls))', re.I)
OFF_EXT = re.compile(r'\.(docx|pptx|xlsx|doc|ppt|xls)$', re.I)
# 仅当命令里有"写"迹象时才拦；cat/grep/ls/md5/shasum 等只读不拦
WRITE_DIRECT = re.compile(
    r"(>>?\s|\bcp\b|\bmv\b|\btee\b|\brsync\b|\bscp\b|\bdd\b|\binstall\b|sed\s+-i"
    r"|zipfile|shutil\.copy|tar\s+-[a-z]*x|git\s+checkout|open\([^)]*,\s*['\"][wa])", re.I)
# python-docx / pptx / openpyxl 光读取不算写：要同段里真的出现保存动作才算
LOADER = re.compile(r'(Document\(|Presentation\(|Workbook\(|zipfile\.ZipFile\()', re.I)
SAVER = re.compile(r"(\.save\(|save_?as|writestr|ZipFile\([^)]*,\s*['\"]w)", re.I)


def has_write(seg):
    return bool(WRITE_DIRECT.search(seg)) or (bool(LOADER.search(seg)) and bool(SAVER.search(seg)))


def pick(d, keys):
    for k in keys:
        if d.get(k):
            return d[k]
    return None


def tool_of(ev):
    return pick(ev, ('tool_name', 'toolName', 'tool', 'name')) or ''


def input_of(ev):
    return pick(ev, ('tool_input', 'toolInput', 'input', 'params', 'arguments')) or {}


def shell_segments(cmd):
    """按 shell 分隔符切段，引号内的 ; && || 不切（否则 python -c 里的语句被拆散）。"""
    out, buf, q = [], [], None
    i = 0
    while i < len(cmd):
        c = cmd[i]
        if q:
            buf.append(c)
            if c == q and cmd[i - 1] != '\\':
                q = None
        elif c in ('"', "'"):
            q = c; buf.append(c)
        elif c == ';' or c == '\n':
            out.append(''.join(buf)); buf = []
        elif cmd[i:i + 2] in ('&&', '||'):
            out.append(''.join(buf)); buf = []; i += 2
            continue
        else:
            buf.append(c)
        i += 1
    out.append(''.join(buf))
    return out


def paths_from(ev):
    ti = input_of(ev)
    name = tool_of(ev)
    if name in ('Write', 'Edit', 'MultiEdit', 'NotebookEdit'):
        raw = [ti.get('file_path') or ti.get('notebook_path') or '']
    else:
        cmd = ti.get('command', '') or ''
        raw = []
        for s in shell_segments(cmd):
            if GUARD in s or 'office-write-guard.py' in s or 'skill-usage-log.py' in s:
                continue
            if not has_write(s):
                continue
            raw += OFFICE.findall(s)
    return [os.path.abspath(os.path.expanduser(r)) for r in raw if r and OFF_EXT.search(r)]


STATE = os.path.expanduser('~/.orca/deliver-ledger/hook-state.json')


def state_load():
    try:
        return json.load(open(STATE))
    except Exception:
        return {}


def state_save(d):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    tmp = STATE + '.tmp'
    json.dump(d, open(tmp, 'w'), ensure_ascii=False)
    os.replace(tmp, STATE)


def sha_of(p):
    try:
        import hashlib
        h = hashlib.sha256()
        with open(p, 'rb') as fh:
            for b in iter(lambda: fh.read(1 << 20), b''):
                h.update(b)
        return h.hexdigest()
    except Exception:
        return None


def run(args):
    try:
        r = subprocess.run([PY, GUARD] + args, capture_output=True, text=True, timeout=120)
        return r.returncode, (r.stdout or '').strip()
    except Exception as e:
        return 0, f'guard 异常放行: {e}'


def emit(obj):
    print(json.dumps(obj, ensure_ascii=False))
    sys.exit(0)


def event_of(ev):
    """事件名：优先命令行显式参数（跨宿主最稳），否则从载荷推断。"""
    for a in sys.argv[1:]:
        if a in ('pre', 'post'):
            return 'PreToolUse' if a == 'pre' else 'PostToolUse'
    for k in ('hook_event_name', 'hookEventName', 'event', 'hook_event', 'eventName'):
        if ev.get(k):
            return str(ev[k])
    return 'PreToolUse'   # 宿主没给事件名时按最严的写前拦截处理


def main():
    ev = json.load(sys.stdin)
    event = event_of(ev)
    if tool_of(ev) not in TOOLS:
        emit({})
    ps = [p for p in paths_from(ev) if os.path.exists(p)]
    if not ps:
        emit({})
    key = (ev.get('session_id') or 'x') + '|' + str(hash((event, tuple(ps))))
    if event == 'PreToolUse':
        st = state_load()
        st[key] = {p: sha_of(p) for p in ps}
        state_save(st)
        for p in ps:
            rc, msg = run(['pre', p])
            if rc != 0:
                emit({'hookSpecificOutput': {'hookEventName': event,
                                             'permissionDecision': 'deny',
                                             'permissionDecisionReason':
                                                 f'[办公文件铁律闸] {os.path.basename(p)}\n{msg}\n'
                                                 f'处置：python3 {GUARD} diff "{p}" 取主人改动区 → 只改未变更区 → '
                                                 f'确认无误后单独跑 `python3 {GUARD} pre "{p}" --force` 开 15 分钟改稿窗口。'
                                                 f'禁止用重新生成的整份覆盖现件。'},
                      'decision': 'block', 'reason': msg})
        emit({})
    if event == 'PostToolUse':
        st = state_load()
        before = st.pop(key, None) or {p: None for p in ps}
        state_save(st)
        for p, old in before.items():
            new = sha_of(p)
            if new and new != old:          # 只有真被本次命令改过的文件才刷基线
                run(['mark', p, '--note', 'hook: 本次写入后刷新基线'])
    emit({})


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(json.dumps({'systemMessage': f'office-write-guard 跳过（异常）: {e}'}, ensure_ascii=False))
