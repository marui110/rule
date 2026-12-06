#!/usr/bin/env python3
"""MCP 注册合并写入 ~/.claude.json：已有键跳过，绝不覆盖用户现状。"""
import argparse, json, pathlib
ap = argparse.ArgumentParser(); ap.add_argument('--canonical', required=True); ap.add_argument('--dry-run', action='store_true')
a = ap.parse_args()
can = json.load(open(a.canonical))['mcpServers']
p = pathlib.Path.home() / '.claude.json'
d = json.loads(p.read_text()) if p.exists() else {}
ms = d.setdefault('mcpServers', {})
for k, v in can.items():
    if k in ms: print('skip(存在)', k)
    else:
        print(('DRY add ' if a.dry_run else 'add ') + k)
        if not a.dry_run: ms[k] = v
if not a.dry_run: p.write_text(json.dumps(d, ensure_ascii=False, indent=2))
