#!/usr/bin/env python3
"""skill-usage-report.py — 汇总技能调用埋点，输出热度与零使用候选，供裁剪决策。

数据源 ~/.orca/skill-usage.jsonl（skill-usage-log.py 写）
参照面 rule/skills/host-core.json（全局核心清单）与 ~/.grok|.claude|.workbuddy/skills 实际桥接

用法: skill-usage-report.py [--days 14] [--top 15] [--csv 路径]
"""
import argparse, collections, glob, json, os, time


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=14)
    ap.add_argument('--top', type=int, default=15)
    ap.add_argument('--csv', default='')
    a = ap.parse_args()
    path = os.path.expanduser('~/.orca/skill-usage.jsonl')
    cut = time.time() - a.days * 86400
    cnt = collections.Counter(); hosts = collections.defaultdict(set); first = {}
    if os.path.exists(path):
        for line in open(path, encoding='utf-8'):
            try:
                r = json.loads(line)
            except Exception:
                continue
            ts = time.mktime(time.strptime(r['ts'][:19], '%Y-%m-%dT%H:%M:%S'))
            if ts < cut:
                continue
            s = r['skill']; cnt[s] += 1; hosts[s].add(r.get('host', '?'))
            first.setdefault(s, r['ts'])
    core = set(json.load(open('/Users/rui/Documents/我的代码/rule/skills/host-core.json'))['core']) \
        if os.path.exists('/Users/rui/Documents/我的代码/rule/skills/host-core.json') else set()
    bridged = set()
    for d in ('~/.claude/skills', '~/.grok/skills', '~/.workbuddy/skills', '~/.cursor/skills'):
        bridged |= {os.path.basename(p) for p in glob.glob(os.path.expanduser(d) + '/*')}
    print(f"统计窗口 近 {a.days} 天 · 有调用技能 {len(cnt)} 个 · 总调用 {sum(cnt.values())} 次")
    if cnt:
        print(f"{'调用':>5}  {'技能':32s} 宿主")
        for s, n in cnt.most_common(a.top):
            print(f"{n:5d}  {s:32s} {','.join(sorted(hosts[s]))[:40]}")
    zero = sorted(bridged - set(cnt))
    print(f"\n窗口内零调用：{len(zero)} 个（占桥接 {len(bridged)} 个的 {len(zero)*100//max(1,len(bridged))}%）")
    print('  样例：', ', '.join(zero[:12]))
    outside = sorted(set(cnt) - bridged)
    if outside:
        print('  调用了但未桥接（可能来自 bot 私有技能）：', ', '.join(outside[:8]))
    if a.csv:
        with open(a.csv, 'w', encoding='utf-8') as f:
            f.write('skill,calls,hosts,first_seen,in_core,bridged\n')
            for s in sorted(set(cnt) | bridged):
                f.write(f"{s},{cnt.get(s,0)},{'|'.join(sorted(hosts.get(s, [])))},{first.get(s, '')},"
                        f"{int(s in core)},{int(s in bridged)}\n")
        print('CSV →', a.csv)


if __name__ == '__main__':
    main()
