#!/usr/bin/env python3
"""hf-dangxiao-ppt-template generate.py — 强路生成: 以 assets/template.pptx 为基底复制原页, 只改文本/删形状; 版式/母版/主题原样继承.
用法: python generate.py plan.json -o out.pptx [--template 路径]
plan = {"slides":[ {"from":N, "delete":[name_re,...],
                   "set":[{"slot":"title_band"|"lead_text", "paras":[[str|{t,sz,b,color}]]} |
                          {"match":{"name":"regex","nth":0}, "paras":[...]} |
                          {"match":{"name":"组合 4"}, "group_text":"一 建设背景"} |
                          {"match":{"table_index":0}, "cells":[[...],[...]]}],
                   "notes":"讲稿" } ]}
同一 from 出现多次 → 自动克隆新页. 生成后裁剪未引用部件. 警告非空即退出码1.
"""
import sys, os, re, json, copy, shutil, zipfile, argparse
from lxml import etree

NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
PKG = '{http://schemas.openxmlformats.org/package/2006/relationships}'
def qn(t):
    p, l = t.split(':')
    return '{%s}%s' % (NS[p], l)

SLOT_EMU = {'title_band': (363322, 157087, 10747722, 469265),
            'lead_text': (492760, 1007110, 11136630, 1568450)}
CJK = re.compile(r'[⺀-鿿＀-￯]')

def mk_rpr(p, sz, b, color, font='微软雅黑'):
    rPr = etree.SubElement(p, qn('a:rPr'))
    rPr.set('lang', 'zh-CN'); rPr.set('altLang', 'en-US')
    if sz: rPr.set('sz', str(int(sz * 100)))
    if b: rPr.set('b', '1')
    if color:
        sf = etree.SubElement(rPr, qn('a:solidFill'))
        if color.startswith('#'):
            c = etree.SubElement(sf, qn('a:srgbClr')); c.set('val', color[1:])
        elif color.startswith('scheme:'):
            c = etree.SubElement(sf, qn('a:schemeClr')); c.set('val', color.split(':')[1])
    for tg in ('a:latin', 'a:ea'):
        e = etree.SubElement(rPr, qn(tg)); e.set('typeface', font)
    return rPr

def set_txbody(txBody, paras):
    ppr = txBody.find(qn('a:p') + '/' + qn('a:pPr'))
    for p in txBody.findall(qn('a:p')): txBody.remove(p)
    for para in paras:
        p = etree.SubElement(txBody, qn('a:p'))
        if ppr is not None: p.append(copy.deepcopy(ppr))
        for run in para:
            d = {'t': run} if isinstance(run, str) else dict(run)
            r = etree.SubElement(p, qn('a:r'))
            mk_rpr(r, d.get('sz', 14), d.get('b'), d.get('color'), d.get('font', '微软雅黑'))
            t = etree.SubElement(r, qn('a:t'))
            t.text = d['t']
            if d['t'] != d['t'].strip(): t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    # 无 run 的空段兜底: 保证至少一个空段存在
    if not txBody.findall(qn('a:p')): etree.SubElement(txBody, qn('a:p'))

def all_shapes(root):
    out = []
    for tg in ('p:sp', 'p:pic', 'p:graphicFrame', 'p:grpSp'):
        out += root.findall('.//' + qn(tg))
    return out

def get_txbody(s):
    tx = s.find(qn('p:txBody'))
    if tx is None: tx = s.find('.//' + qn('a:txBody'))
    return tx

def geom_of(sp):
    x = sp.find('.//' + qn('a:xfrm'))
    if x is None: return None
    o, e = x.find(qn('a:off')), x.find(qn('a:ext'))
    if o is None or e is None: return None
    return (int(o.get('x')), int(o.get('y')), int(e.get('cx')), int(e.get('cy')))

def name_of(sp):
    nv = sp.find('.//' + qn('p:cNvPr'))
    return nv.get('name', '') if nv is not None else ''

def resolve(spec, root):
    if 'slot' in spec:
        g = SLOT_EMU[spec['slot']]
        hits = []
        for s in all_shapes(root):
            gg = geom_of(s)
            if gg and abs(gg[0] - g[0]) < 90000 and abs(gg[1] - g[1]) < 130000: hits.append(s)
        return hits
    rx = re.compile(spec['name'])
    cands = sorted([s for s in all_shapes(root) if rx.fullmatch(name_of(s)) and geom_of(s)],
                   key=lambda s: (geom_of(s)[1], geom_of(s)[0]))
    if spec.get('nth') is not None: cands = cands[spec['nth']:spec['nth'] + 1]
    return cands

def cell_rpr_defaults(tx):
    r = tx.find('.//' + qn('a:rPr'))
    sz = int(r.get('sz')) / 100 if r is not None and r.get('sz') else 12
    b = r is not None and r.get('b') == '1'
    color = None
    if r is not None:
        sf = r.find(qn('a:solidFill'))
        if sf is not None:
            c1 = sf.find(qn('a:srgbClr')); c2 = sf.find(qn('a:schemeClr'))
            color = ('#' + c1.get('val')) if c1 is not None else (('scheme:' + c2.get('val')) if c2 is not None else None)
    return sz, b, color

def do_slide_xml(root, ops, warn):
    deleted = False
    for pat in ops.get('delete', []):
        rx = re.compile(pat)
        for s in all_shapes(root):
            if rx.search(name_of(s)):
                s.getparent().remove(s); deleted = True
    if deleted:  # 防悬空动画引用 (pptx 规则: 删形状须连 timing 一起删)
        tm = root.find(qn('p:timing'))
        if tm is not None:
            root.remove(tm); warn.append('注: 本页有动画, 因删除形状已整段移除 <p:timing>')
    for spec in ops.get('set', []):
        if 'cells' in spec:
            tbs = root.findall('.//' + qn('a:tbl'))
            i = spec.get('match', {}).get('table_index', 0)
            if i >= len(tbs): warn.append(f'未找到表格 #{i}'); continue
            tb = tbs[i]
            rows = spec['cells']
            for tr in tb.findall(qn('a:tr'))[len(rows):]: tb.remove(tr)
            while len(tb.findall(qn('a:tr'))) < len(rows):
                tb.append(copy.deepcopy(tb.findall(qn('a:tr'))[-1]))
            for tr, row in zip(tb.findall(qn('a:tr')), rows):
                for tc, cell in zip(tr.findall(qn('a:tc')), row):
                    if cell is None: continue
                    tx = tc.find(qn('a:txBody'))
                    if tx is None:
                        tx = etree.SubElement(tc, qn('a:txBody'))
                        bp = etree.SubElement(tx, qn('a:bodyPr')); etree.SubElement(tx, qn('a:p'))
                    sz, b, color = cell_rpr_defaults(tx)
                    set_txbody(tx, [[{'t': x, 'sz': sz, 'b': b, 'color': color} for x in str(cell).split('\n')]])
            continue
        ms = spec.get('match', spec)
        hits = resolve(ms, root)
        if not hits: warn.append(f'未命中: {json.dumps(ms, ensure_ascii=False)}'); continue
        for s in hits:
            if 'group_text' in spec:
                for sp2 in s.findall('.//' + qn('p:sp')):
                    t2 = get_txbody(sp2)
                    if t2 is None: continue
                    txt = ''.join(x.text or '' for x in t2.findall('.//' + qn('a:t')))
                    if not txt.strip() or re.fullmatch(r'[0-9一二三四五六七八九十.、\s\-—+]+', txt.strip()): continue
                    szs = [int(r.get('sz')) / 100 for r in t2.findall('.//' + qn('a:rPr')) if r.get('sz')]
                    set_txbody(t2, [[{'t': spec['group_text'], 'sz': max(szs) if szs else 12,
                                      'b': any(r.get('b') == '1' for r in t2.findall('.//' + qn('a:rPr')))}]])
                    break  # 每组只重写主文字形状
                continue
            tx = get_txbody(s)
            if tx is None: warn.append(f'目标无文本体: {name_of(s)}'); continue
            szw = geom_of(s)
            for para in spec['paras']:
                for run in para:
                    d = run if isinstance(run, dict) else {}
                    t = d.get('t', run if isinstance(run, str) else '')
                    szv = d.get('sz', 14)
                    if t and szw:
                        wu = sum(1.0 if CJK.match(ch) else 0.55 for ch in t)
                        need = max(1, -(-int(wu) // max(1, int(szw[2] / (szv * 12700)))))
                        avail = max(1, int(szw[3] / (szv * 12700 * 1.3)))
                        if need > avail:
                            warn.append(f'容量预警 {name_of(s)}: {len(t)}字@{szv}pt 需{need}行>可容{avail}行 → 精简或拆页')
            set_txbody(tx, spec['paras'])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plan'); ap.add_argument('-o', '--out', required=True)
    ap.add_argument('--template', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets/template.pptx'))
    a = ap.parse_args()
    plan = json.load(open(a.plan))
    work = a.out + '.unpacked'
    if os.path.exists(work): shutil.rmtree(work)
    zipfile.ZipFile(a.template).extractall(work)
    PP = 'ppt/presentation.xml'
    prels = f'{work}/ppt/_rels/presentation.xml.rels'
    pr = etree.parse(f'{work}/{PP}')
    rt = etree.parse(prels)
    rid_of = {r.get('Id'): r.get('Target') for r in rt.getroot()}
    sldIds = pr.getroot().find(qn('p:sldIdLst')).findall(qn('p:sldId'))
    n2 = {}
    for i, sid in enumerate(sldIds, 1):
        t = rid_of[sid.get(qn('r:id'))].replace('../', '')
        if not t.startswith('ppt/'): t = 'ppt/' + t
        n2[i] = (t, sid.get(qn('r:id')), int(sid.get('id')))
    maxsid = max(v[2] for v in n2.values())
    ridn = max(int(x[3:]) for x in rid_of if x.startswith('rId')) + 1
    new_entries, warn, src_used = [], [], {}
    for ops in plan['slides']:
        src = ops['from']
        if src not in n2: warn.append(f'源页不存在: {src}'); continue
        if src in src_used and src_used[src] is not None:
            part = f'ppt/slides/slide{max(int(re.search(r"slide(\\d+)", p).group(1)) for p in list(src_used.values()) + [f"slide{n}" for n in n2]) + 1}.xml'
            shutil.copy(f'{work}/{n2[src][0]}', f'{work}/{part}')
            srel = f'{work}/ppt/slides/_rels/{os.path.basename(n2[src][0])}.rels'
            drel = f'{work}/ppt/slides/_rels/{os.path.basename(part)}.rels'
            if os.path.exists(srel):
                t = etree.parse(srel)
                for rl in list(t.getroot()):
                    if 'notesSlide' in rl.get('Target', ''): t.getroot().remove(rl)
                t.write(drel, xml_declaration=True, encoding='UTF-8', standalone=True)
            ctp = f'{work}/[Content_Types].xml'; ct = etree.parse(ctp)
            ov = etree.SubElement(ct.getroot(), '{http://schemas.openxmlformats.org/package/2006/content-types}Override')
            ov.set('PartName', '/' + part)
            ov.set('ContentType', 'application/vnd.openxmlformats-officedocument.presentationml.slide+xml')
            ct.write(ctp, xml_declaration=True, encoding='UTF-8', standalone=True)
            rid = f'rId{ridn}'; ridn += 1
            rel = etree.SubElement(rt.getroot(), PKG + 'Relationship')
            rel.set('Id', rid); rel.set('Type', NS['r'] + '/slide'); rel.set('Target', part.replace('ppt/', ''))
            sid_int = maxsid + 100 + len(new_entries)
        else:
            part, rid, sid_int = n2[src]
        src_used.setdefault(src, part)
        fp = f'{work}/{part}'
        t = etree.parse(fp)
        do_slide_xml(t.getroot(), ops, warn)
        if ops.get('notes'):
            nrels = fp + '.rels' if os.path.exists(fp + '.rels') else f'{work}/{os.path.dirname(part)}/_rels/{os.path.basename(part)}.rels'
            nrels = f'{work}/ppt/slides/_rels/{os.path.basename(part)}.rels'
            nt = None
            if os.path.exists(nrels):
                for rl in etree.parse(nrels).getroot():
                    if 'notesSlide' in rl.get('Target', ''):
                        nt = os.path.normpath(os.path.join(os.path.dirname(part), rl.get('Target'))).replace(os.sep, '/')
                        break
            if nt and os.path.exists(f'{work}/{nt}'):
                ntree = etree.parse(f'{work}/{nt}')
                done = False
                for spn in ntree.getroot().findall('.//' + qn('p:sp')):
                    ph = spn.find('.//' + qn('p:ph'))
                    if ph is not None and ph.get('type') == 'body':
                        tb = get_txbody(spn)
                        if tb is not None:
                            set_txbody(tb, [[{'t': ops['notes'], 'sz': 12}]]); done = True
                        break
                if not done: warn.append(f'slide{src}: 备注无 body 占位, notes 未写入')
                else: ntree.write(f'{work}/{nt}', xml_declaration=True, encoding='UTF-8', standalone=True)
            else:
                warn.append(f'slide{src}: 无 notes 部件, 讲稿未写入(需人工确认)')
        t.write(fp, xml_declaration=True, encoding='UTF-8', standalone=True)
        new_entries.append((rid, sid_int))
    keep_rids = {rid for rid, _ in new_entries}
    for rel in list(rt.getroot()):
        if rel.get('Type', '').endswith('/slide') and rel.get('Id') not in keep_rids:
            rt.getroot().remove(rel)
    rt.write(prels, xml_declaration=True, encoding='UTF-8', standalone=True)
    lst = pr.getroot().find(qn('p:sldIdLst'))
    for s in list(lst): lst.remove(s)
    for rid, sid in new_entries:
        e = etree.SubElement(lst, qn('p:sldId')); e.set('id', str(sid)); e.set(qn('r:id'), rid)
    pr.write(f'{work}/{PP}', xml_declaration=True, encoding='UTF-8', standalone=True)
    # 传递闭包 + 裁剪
    referenced = set()
    def walk(part):
        part = part.replace(os.sep, '/')
        if part in referenced or part.startswith('http'): return
        referenced.add(part)
        rp = f'{work}/{os.path.dirname(part)}/_rels/{os.path.basename(part)}.rels'
        if os.path.exists(rp):
            for rl in etree.parse(rp).getroot():
                if rl.get('TargetMode') == 'External': continue
                base = '' if part == '_rels/.rels' else os.path.dirname(part)
                walk(os.path.normpath(os.path.join(base, rl.get('Target'))))
    walk('_rels/.rels'); walk(PP)
    removed = []
    for dirpath, dirs, files in os.walk(work):
        for f in files:
            p = os.path.relpath(os.path.join(dirpath, f), work).replace(os.sep, '/')
            if p.startswith(('ppt/slides/', 'ppt/notesSlides/', 'ppt/media/')) and '/_rels/' not in p:
                if p not in referenced:
                    os.remove(f'{work}/{p}'); removed.append(p)
                    rpx = f'{work}/{os.path.dirname(p)}/_rels/{p.split("/")[-1]}.rels'
                    if os.path.exists(rpx): os.remove(rpx)
    ctp = f'{work}/[Content_Types].xml'; ct = etree.parse(ctp)
    for ov in list(ct.getroot()):
        if ov.tag.endswith('}Override') and ov.get('PartName', '')[1:] not in referenced:
            ct.getroot().remove(ov)
    ct.write(ctp, xml_declaration=True, encoding='UTF-8', standalone=True)
    if os.path.exists(a.out): os.remove(a.out)
    zf = zipfile.ZipFile(a.out, 'w', zipfile.ZIP_DEFLATED)
    zf.write(f'{work}/[Content_Types].xml', '[Content_Types].xml')
    for dirpath, dirs, files in os.walk(work):
        for f in files:
            p = os.path.relpath(os.path.join(dirpath, f), work).replace(os.sep, '/')
            if p != '[Content_Types].xml': zf.write(f'{work}/{p}', p)
    zf.close(); shutil.rmtree(work)
    print(json.dumps({'out': a.out, 'slides': len(new_entries), 'pruned': len(removed),
                      'size_mb': round(os.path.getsize(a.out) / 1e6, 1), 'warnings': warn}, ensure_ascii=False))
    return 1 if warn else 0

if __name__ == '__main__':
    sys.exit(main())
