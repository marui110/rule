#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""换机恢复：ateng-rag 三面配置合并（Claude user / Cursor / WorkBuddy）＋Orca 11 bot 挂载提示。
幂等：已有键跳过。用法：python3 restore-ateng-rag.py [--dry-run]"""
import json,os,subprocess,sys
dry = "--dry-run" in sys.argv
spec = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","mcp","ateng-rag.json")))
name, entry = spec["name"], spec["entry"]
for rel in ("~/.cursor/mcp.json","~/.workbuddy/mcp.json"):
    p=os.path.expanduser(rel)
    if not os.path.isdir(os.path.dirname(p)): continue
    d=json.load(open(p)) if os.path.exists(p) else {}
    if entry["command"] and d.setdefault("mcpServers",{}).get(name):
        print(f"  skip {rel}（已有）"); continue
    d["mcpServers"][name]=entry
    if dry: print(f"DRY: write {rel}"); continue
    json.dump(d,open(p,'w'),indent=2,ensure_ascii=False); print(f"  ok {rel}")
if not dry and "ateng-rag" not in subprocess.run(["claude","mcp","get-json","ateng-rag","--scope","user"],capture_output=True,text=True).stdout.replace(" ",""):
    r=subprocess.run(["claude","mcp","add-json","ateng-rag",json.dumps(entry),"--scope","user"],capture_output=True,text=True)
    print("  claude user:", "ok" if r.returncode==0 else r.stderr[:80])
print("  Orca 侧（逐 bot，创建后执行）:")
for b in spec["orca_bots"]:
    print(f'    orca bot tools add "env MCP_RAG_READ_ONLY=true MCP_RAG_DATA_DIR=/Users/rui/.local/share/ateng-rag HF_ENDPOINT=https://hf-mirror.com /Users/rui/.local/bin/ateng-mcp-server-rag" --name ateng-rag --bot "{b}"')
print("  索引重建：uvx --from ateng-mcp-server-rag python ~/Documents/我的代码/agent_KB/scripts/kb-rag-sync.py")
