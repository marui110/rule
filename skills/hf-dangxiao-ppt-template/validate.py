#!/usr/bin/env python3
"""hf-dangxiao-ppt-template validate.py — 质量门禁 (v2)
用法: python validate.py deck.pptx [--template assets/template.pptx] [--manifest manifest.json] [--report r.md]
检查: 版式白名单 / 版式(chrome)部件哈希 / 新写内容溢出 / 页眉页脚侵入 / 字号下限 / 对比度 /
     字体栈 / 视频与图片登记 / 悬空动画. 模板继承件(同名同几何)按模板基线豁免, 仅 title_band 恒查.
失败策略: 违规→改 plan 重新生成, 禁止在产物上修补; chrome 哈希不符→从干净 template.pptx 重做.
"""
import sys, os, re, json, zipfile, hashlib, argparse
from lxml import etree

NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
def qn(t):
    x, y = t.split(':'); return '{%s}%s' % (NS[x], y)
ALLOWED = {'slideLayout1', 'slideLayout14', 'slideLayout15', 'slideLayout22', 'slideLayout24', 'slideLayout25'}
TITLE = (363322, 157087, 10747722, 469265)
HDR_Y, PN_X, PN_Y = 840709, 10900000, 6314400
STACK = {'微软雅黑', 'Arial', '+mj-ea', '+mn-ea', '+mj-lt', '+mn-lt', 'Times New Roman', 'Arial Bold'}
CJK = re.compile(r'[⺀-鿿＀-￯]')
SCHEME_LUM = {'tx1': '#000000', 'bg1': '#FFFFFF', 'accent1': '#4874CB', 'tx2': '#44546A', 'dk2': '#44546A'}

def lum(h):
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
def contrast(a, b):
    l1, l2 = sorted((lum(a), lum(b)), reverse=True); return (l1 + 0.05) / (l2 + 0.05)
def wsum(t): return sum(1.0 if CJK.match(c) else 0.55 for c in t)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('deck')
    ap.add_argument('--template', default=None); ap.add_argument('--manifest', default=None)
    ap.add_argument('--report', default=None)
    a = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    tpl = a.template or os.path.join(here, 'assets/template.pptx')
    man = json.load(open(a.manifest or os.path.join(here, 'manifest.json')))
    V, W = [], []
    zo, zt = zipfile.ZipFile(a.deck), zipfile.ZipFile(tpl)
    def h(zf, nm):
        try: return hashlib.sha256(zf.read(nm)).hexdigest()[:16]
        except KeyError: return None
    # 模板继承件基线: (name, qx, qy)
    inh = set()
    for nm in zt.namelist():
        if re.fullmatch(r'ppt/slides/slide\d+\.xml', nm):
            r2 = etree.fromstring(zt.read(nm))
            for sp in r2.findall(qn('p:cSld') + '/' + qn('p:spTree')):
                pass
            for sp in r2.iter(qn('p:sp')):
                nv = sp.find('.//' + qn('p:cNvPr')); xf = sp.find('.//' + qn('a:xfrm'))
                if nv is None or xf is None: continue
                o = xf.find(qn('a:off'))
                if o is None: continue
                inh.add((nv.get('name', ''), int(o.get('x')) // 50000, int(o.get('y')) // 50000))
    pres = etree.fromstring(zo.read('ppt/presentation.xml'))
    prels = etree.fromstring(zo.read('ppt/_rels/presentation.xml.rels'))
    rid2t = {r.get('Id'): r.get('Target') for r in prels}
    slides = ['ppt/' + rid2t[s.get(qn('r:id'))].replace('../', '') for s in pres.find(qn('p:sldIdLst'))]
    # 版式白名单 + chrome 哈希
    used_lays = []
    for t in slides:
        rp = t.replace('slides/', 'slides/_rels/') + '.rels'
        if rp not in zo.namelist(): V.append(f'{t}: 缺 rels'); continue
        srels = etree.fromstring(zo.read(rp))
        lay = next((r.get('Target').split('/')[-1].replace('.xml', '') for r in srels if 'slideLayout' in r.get('Target', '')), None)
        used_lays.append((t, lay))
        if lay is None: V.append(f'{t}: 无版式引用'); continue
        if lay not in ALLOWED: V.append(f'{t}: 版式 {lay} 不在白名单')
        if h(zo, f'ppt/slideLayouts/{lay}.xml') != h(zt, f'ppt/slideLayouts/{lay}.xml'):
            V.append(f'{t}: 版式 {lay} 被改动 → chrome 破坏, 从干净 template.pptx 重做')
    tpl_media = {n for n in zt.namelist() if n.startswith('ppt/media/')}
    for idx, (t, lay) in enumerate(used_lays, 1):
        root = etree.fromstring(zo.read(t))
        tree = root.find(qn('p:cSld') + '/' + qn('p:spTree'))
        title_seen = False
        for s in tree:
            if not (s.tag in (qn('p:sp'), qn('p:pic'))): continue
            nv = s.find('.//' + qn('p:cNvPr')); name = nv.get('name', '?') if nv is not None else '?'
            xf = s.find('.//' + qn('a:xfrm'))
            o = xf.find(qn('a:off')) if xf is not None else None
            e = xf.find(qn('a:ext')) if xf is not None else None
            g = (int(o.get('x')), int(o.get('y')), int(e.get('cx')), int(e.get('cy'))) if o is not None and e is not None else None
            near_title = g is not None and abs(g[0]-TITLE[0]) < 90000 and abs(g[1]-TITLE[1]) < 130000
            if near_title: title_seen = True
            inherited = g is not None and (name, g[0] // 50000, g[1] // 50000) in inh
            tx = s.find(qn('p:txBody'))
            runs = []
            if tx is not None:
                for r in tx.iter(qn('a:r')):
                    t2 = r.find(qn('a:t'))
                    if t2 is not None and t2.text: runs.append((r.find(qn('a:rPr')), t2.text))
            if near_title and runs:
                all_txt = ''.join(x for _, x in runs)
                if len(all_txt) > 34: V.append(f'slide#{idx} title_band >34字 ({len(all_txt)})')
                if all_txt.endswith(('。', '；', '.')): V.append(f'slide#{idx} title_band 以句号结尾')
            if s.tag == qn('p:pic'):
                blip = s.find('.//' + qn('a:blip'))
                if blip is not None and blip.get(qn('r:embed')):
                    rr = {x.get('Id'): x.get('Target') for x in etree.fromstring(zo.read(t.replace('slides/', 'slides/_rels/') + '.rels'))}
                    tgt = 'ppt/' + rr[blip.get(qn('r:embed'))].replace('../', '')
                    if tgt not in tpl_media: V.append(f'slide#{idx}: 图片 {tgt} 未登记于 assets/index.json')
                if s.find('.//' + qn('a:videoFile')) is not None:
                    rr = {x.get('Id'): x.get('Target') for x in etree.fromstring(zo.read(t.replace('slides/', 'slides/_rels/') + '.rels'))}
                    vf = s.find('.//' + qn('a:videoFile'))
                    tgt = 'ppt/' + rr[vf.get(qn('r:link'))].replace('../', '')
                    if tgt not in tpl_media or not tgt.endswith('.mp4'):
                        V.append(f'slide#{idx}: 视频 {tgt} 非模板登记资产')
            if inherited or not runs or g is None: continue
            # —— 新写内容: 侵入 / 溢出 / 字号 / 对比 / 字体 ——
            if g[1] < HDR_Y and not near_title:
                V.append(f'slide#{idx} {name}: 文字侵入页眉区 y={g[1]}')
            if g[0] > PN_X and g[1] > PN_Y:
                V.append(f'slide#{idx} {name}: 文字侵入页码区')
            if g[0] + g[2] > 12192000 + 20000 or g[1] + g[3] > 6858000 + 20000:
                V.append(f'slide#{idx} {name}: 越出画布')
            bg = '#FFFFFF'
            fill = s.find(qn('p:spPr') + '/' + qn('a:solidFill') + '/' + qn('a:srgbClr'))
            if fill is not None: bg = '#' + fill.get('val')
            lines_h = 0
            for rPr, txt in runs:
                sz = int(rPr.get('sz')) / 100 if rPr is not None and rPr.get('sz') else 14
                if sz < 12: V.append(f'slide#{idx} {name}: {sz}pt < 12pt 下限')
                if rPr is not None:
                    sf = rPr.find(qn('a:solidFill'))
                    clr = None
                    if sf is not None:
                        c1 = sf.find(qn('a:srgbClr')); c2 = sf.find(qn('a:schemeClr'))
                        if c1 is not None: clr = '#' + c1.get('val')
                        elif c2 is not None: clr = SCHEME_LUM.get(c2.get('val'))
                    if clr and clr != '#FFFFFF' or (clr == '#FFFFFF' and bg != '#FFFFFF'):
                        if clr:
                            cb = contrast(clr, bg)
                            if (sz < 18 and cb < 4.5) or cb < 3.0:
                                V.append(f'slide#{idx} {name}: 对比度 {clr}@{bg}={cb:.1f}:1 不合规')
                    for lat in rPr.find(qn('a:latin')), rPr.find(qn('a:ea')):
                        tfn = lat.get('typeface') if lat is not None else None
                        if tfn and tfn not in STACK: W.append(f'slide#{idx} {name}: 字体 {tfn} 不在栈内→按回退链替换')
                cpl = max(1, int(g[2] / (sz * 12700)))
                lines_h += max(1, -(-int(wsum(txt)) // cpl)) * sz * 12700 * 1.35
            if lines_h > g[3] * 1.2:
                V.append(f'slide#{idx} {name}: 需高 {lines_h/12700:.0f}ptEMU>容器 {g[3]/12700:.0f} → 拆页/精简, 禁止缩字号')
        if lay in ('slideLayout15', 'slideLayout24', 'slideLayout25') and not title_seen:
            W.append(f'slide#{idx}: 内容版式页缺 title_band(若为架构图整页可豁免, 需人工确认)')
        tm = root.find(qn('p:timing'))
        if tm is not None:
            ids = {x.get('id') for x in root.iter(qn('p:cNvPr'))}
            bad = [x.get('spid') for x in tm.iter(qn('p:spTgt')) if x.get('spid') and x.get('spid') not in ids]
            if bad: V.append(f'slide#{idx}: timing 悬空 spid={bad[:3]} → 删除该页 <p:timing>')
    rep = [f'# 校验报告 — {os.path.basename(a.deck)}', '',
           f'- 模板指纹: {man.get("template_sha256", "?")[:16]}… · 页数 {len(slides)} · 版式 {[l for _, l in used_lays]}',
           f'- VIOLATIONS ({len(V)}):'] + [f'  - ❌ {v}' for v in V] + \
           [f'- WARNINGS ({len(W)}):'] + [f'  - ⚠️ {w}' for w in W[:15]] + \
           ['- 通过条件: VIOLATIONS=0 且 owner 在 PowerPoint 原生打开→另存→重开无修复提示(需人工确认)']
    out = '\n'.join(rep)
    if a.report:
        os.makedirs(os.path.dirname(a.report), exist_ok=True)
        open(a.report, 'w').write(out)
    print(out[:3000])
    return 1 if V else 0

if __name__ == '__main__':
    sys.exit(main())
