#!/usr/bin/env python3
"""deliver-guard — 办公文件（docx/pptx/xlsx）编辑铁律的机械闸（SOUL 硬规则2 · 主人 2026-12-21 定为铁律）

铁律两条：
  A 修改/覆盖前必先备份；
  B 发现目标与我上次交付不一致（＝主人改过），**主人改过的部分一律不许动**。

账本目录 ~/.orca/deliver-ledger/
  index.json                 路径 → {sha, ts, note, snap, kind}
  snap/<name>@<ts>.<ext>     我上次交付的副本（比对基线）
  backups/<name>@<ts>.<ext>  edit 前对现件的时间戳备份

用法
  deliver-guard.py mark  <文件> [--note '交付说明']     # 交付成功后登记副本
  deliver-guard.py check <文件>                         # 只查指纹：CLEAN/DIRTY/UNTRACKED/NEW
  deliver-guard.py diff  <文件>                         # 列出主人改动区（禁改清单）
  deliver-guard.py edit  <文件>                         # 写前闸门：check＋备份现件，输出备份路径
  deliver-guard.py list

退出码 0=可写 3=DIRTY(先 diff，只改未变更区) 4=已存在但无基线 2=参数/文件错误
"""
import sys, os, json, hashlib, time, shutil, argparse, difflib

ROOT = os.path.expanduser('~/.orca/deliver-ledger')
LEDGER = os.path.join(ROOT, 'index.json')
RUN = os.environ.get('DELIVER_GUARD_PY') or sys.executable


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def load():
    return json.load(open(LEDGER)) if os.path.exists(LEDGER) else {}


def save(d):
    os.makedirs(ROOT, exist_ok=True)
    tmp = LEDGER + '.tmp'
    json.dump(d, open(tmp, 'w'), ensure_ascii=False, indent=1)
    os.replace(tmp, LEDGER)


CANDS = ['/Users/rui/.orca/tools/ppt-venv/bin/python', '/tmp/docxenv/bin/python', os.environ.get('PYTHON', '/usr/bin/python3')]


def ensure_libs():
    """diff/mark 需要 python-docx/pptx/openpyxl；系统 python 缺失时自动换解释器重跑。"""
    try:
        import docx, pptx, openpyxl  # noqa
        return
    except ImportError:
        pass
    me = sys.argv[0]
    for c in CANDS:
        if c == sys.executable or not os.path.exists(c):
            continue
        import subprocess
        if subprocess.run([c, '-c', 'import docx, pptx, openpyxl'], capture_output=True).returncode == 0:
            os.execv(c, [c, me] + sys.argv[1:])
    print("NOLIBS 当前解释器缺 python-docx/pptx/openpyxl：diff 不可用（check/pre/edit 不受影响）")
    return


def units(p):
    """把办公文件拆成可比对的文本单元。"""
    ext = os.path.splitext(p)[1].lower()
    u = {}
    if ext == '.docx':
        import docx
        d = docx.Document(p)
        for i, para in enumerate(d.paragraphs):
            if para.text.strip():
                u[f'para#{i}|{para.style.name}'] = para.text.strip()
        for ti, t in enumerate(d.tables):
            for ri, row in enumerate(t.rows):
                u[f'table{ti}#r{ri}'] = ' | '.join(c.text.strip() for c in row.cells)
    elif ext == '.pptx':
        from pptx import Presentation
        pr = Presentation(p)
        for si, s in enumerate(pr.slides, 1):
            def walk(shapes, path):
                for sh in shapes:
                    if sh.shape_type == 6:
                        walk(sh.shapes, path + '/' + (sh.name or 'grp')); continue
                    if sh.has_text_frame and sh.text_frame.text.strip():
                        u[f'slide{si}|{path}/{sh.name}'] = sh.text_frame.text.strip().replace('\n', '/')
            walk(s.shapes, '')
    elif ext in ('.xlsx', '.xlsm'):
        import openpyxl
        wb = openpyxl.load_workbook(p, data_only=True)
        for ws in wb.worksheets:
            for row in ws.iter_rows():
                for c in row:
                    if c.value not in (None, ''):
                        u[f'{ws.title}!{c.coordinate}'] = str(c.value)
    else:
        txt = open(p, encoding='utf-8', errors='ignore').read().splitlines()
        for i, line in enumerate(txt):
            if line.strip():
                u[f'L{i+1}'] = line.rstrip()
    return u


def cmd_mark(p, note):
    if not os.path.exists(p):
        print(f"NOFILE {p}"); return 2
    d = load()
    ts = time.strftime('%Y%m%d-%H%M%S')
    os.makedirs(os.path.join(ROOT, 'snap'), exist_ok=True)
    snap = os.path.join(ROOT, 'snap', f'{os.path.basename(p)}@{ts}{os.path.splitext(p)[1]}')
    shutil.copy2(p, snap)
    d[p] = {'sha': sha(p), 'ts': time.strftime('%Y-%m-%d %H:%M:%S'), 'note': note, 'snap': snap}
    save(d)
    print(f"MARKED {d[p]['sha'][:16]}… 基线副本 {snap}")
    return 0


def cmd_check(p):
    d = load()
    if not os.path.exists(p):
        print(f"NEW 目标不存在，可直接写: {p}"); return 0
    rec = d.get(p)
    cur = sha(p)
    if rec is None:
        print(f"UNTRACKED 现件存在但无基线：以现件为唯一基底做增量，或先 mark 建档再改: {p}")
        return 4
    if cur != rec['sha']:
        print(f"DIRTY 现件 ≠ 我上次交付（{rec['ts']}）→ 主人改过。铁律B：先 `diff` 取禁改清单，只在其之外改；写前用 `edit` 生成备份。")
        return 3
    print(f"CLEAN 与上次交付一致，可覆盖: {cur[:16]}…"); return 0


def cmd_diff(p):
    ensure_libs()
    d = load()
    rec = d.get(p)
    if not os.path.exists(p):
        print(f"NOFILE {p}"); return 2
    if rec is None or not os.path.exists(rec.get('snap', '')):
        print("NOBASE 无基线副本，无法判定主人改动区：把现件当唯一基底，禁止用外部旧稿/脚本整份覆盖。")
        return 4
    try:
        base, now = units(rec['snap']), units(p)
    except Exception as e:
        print(f"UNPARSED 现件或基线无法解析（{type(e).__name__}: {str(e)[:80]}）→ 视为已损坏/被覆盖，禁止再写，先让主人确认或从 backups/ 恢复")
        return 6
    changed, added, removed = [], [], []
    for k, v in now.items():
        if k not in base: added.append((k, v))
        elif base[k] != v: changed.append((k, base[k], v))
    removed = [(k, v) for k, v in base.items() if k not in now]
    print(f"基线 {rec['ts']} → 现件：改动 {len(changed)} / 新增 {len(added)} / 删除 {len(removed)}")
    print("== 主人改动区（铁律B：这些单元不许覆盖、不许重写、不许“顺手优化”）==")
    for k, a, b in changed:
        print(f"  ~ {k}\n     基线: {a[:90]}\n     现值: {b[:90]}")
    for k, v in added: print(f"  + {k}: {v[:90]}")
    for k, v in removed: print(f"  - {k}: {v[:90]}")
    return 0 if (changed or added or removed) else 0


def occupied(p):
    """返回占用该文件的 Office 进程名（含未保存的 ~$ 锁），无占用返回 None。"""
    d, base = os.path.dirname(p), os.path.basename(p)
    if os.path.exists(os.path.join(d, '~$' + base)):
        return 'Office 锁文件 ~$' + base
    try:
        out = os.popen(f'lsof -- "{p}" 2>/dev/null').read()
    except Exception:
        return None
    procs = {l.split()[0] for l in out.splitlines()[1:] if l.strip()}
    return ', '.join(sorted(procs)) if procs else None


def backup(p, tag='edit'):
    ts = time.strftime('%Y%m%d-%H%M%S')
    os.makedirs(os.path.join(ROOT, 'backups'), exist_ok=True)
    bak = os.path.join(ROOT, 'backups', f'{os.path.basename(p)}@{ts}{os.path.splitext(p)[1]}')
    shutil.copy2(p, bak)
    print(f"BACKUP[{tag}] 已备份现件 → {bak}")
    return bak


def cmd_pre(p, window=900):
    """钩子闸：0＝放行（已占用检查＋备份/建基线），非 0＝拦截。"""
    d = load()
    if not os.path.exists(p):
        print(f"NEW 目标不存在，可直接创建: {p}"); return 0
    busy = occupied(p)
    if busy:
        print(f"LOCKED 文件正被占用（{busy}）→ 铁律A：等主人关闭并保存后再写。"); return 5
    rec = d.get(p)
    if rec is None:
        backup(p, 'first')
        return cmd_mark(p, 'pre 自动建档（写入前现件＝主人版）')
    cur = sha(p)
    if cur == rec['sha']:
        last = rec.get('bak')
        if not (last and os.path.exists(last) and sha(last) == cur):
            rec['bak'] = backup(p, 'clean')
        else:
            print(f"BACKUP[clean] 同指纹备份已在 → {last}")
        save(d)
        return 0
    if time.time() - rec.get('allow_until', 0) < 0:
        print(f"WINDOW 本轮已判定过（{rec['ts']}），放行连续改稿；剩 {int(rec['allow_until']-time.time())}s")
        return 0
    print(f"DIRTY 现件({cur[:12]}…) ≠ 基线({rec['sha'][:12]}…，{rec['ts']}) → 主人在这份文件上改过。")
    print("→ 铁律B：先 `diff` 取禁改清单，只在未变更区增量改；确认后可 `pre <文件> --force` 开 15 分钟改稿窗口（窗口内仍需只动未变更区）。")
    if '--force' in sys.argv:
        backup(p, 'forced')
        d[p]['allow_until'] = time.time() + window
        save(d)
        return 0
    return 3


def cmd_edit(p):
    rc = cmd_check(p)
    if rc == 3:
        print("→ 已阻断：先跑 diff 拿禁改清单；确需写入用 `edit <文件> --force`（仍会备份），且只能改未变更单元。")
        if '--force' not in sys.argv: return 3
    if not os.path.exists(p):
        print("NEW 无需备份（目标不存在）"); return 0
    busy = occupied(p)
    if busy:
        print(f"LOCKED 文件正被占用（{busy}）→ 铁律A：等主人关闭并保存后再写，不得抢写。")
        return 5
    ts = time.strftime('%Y%m%d-%H%M%S')
    os.makedirs(os.path.join(ROOT, 'backups'), exist_ok=True)
    bak = os.path.join(ROOT, 'backups', f'{os.path.basename(p)}@{ts}{os.path.splitext(p)[1]}')
    shutil.copy2(p, bak)
    print(f"BACKUP 已备份现件 → {bak}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['mark', 'check', 'diff', 'edit', 'pre', 'list', 'untrack'])
    ap.add_argument('path', nargs='?')
    ap.add_argument('--note', default='')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    d = load()
    if a.cmd == 'untrack':
        p = os.path.abspath(os.path.expanduser(a.path))
        if d.pop(p, None):
            save(d); print(f"UNTRACKED {p}"); return 0
        print(f"不在账本: {p}"); return 2
    if a.cmd == 'list':
        for k, v in d.items():
            print(f"{v['ts']}  {v['sha'][:12]}…  {k}")
        return 0
    if not a.path:
        print('缺少文件路径'); return 2
    p = os.path.abspath(os.path.expanduser(a.path))
    if a.cmd == 'mark':  return cmd_mark(p, a.note)
    if a.cmd == 'check': return cmd_check(p)
    if a.cmd == 'diff':  return cmd_diff(p)
    if a.cmd == 'pre':   return cmd_pre(p)
    return cmd_edit(p)


if __name__ == '__main__':
    sys.exit(main())
