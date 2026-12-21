#!/usr/bin/env python3
"""img-view.py — 给智能体看的缩图器：等比压缩＋可选拼图，省图片 token。

一张 2000px 截图进上下文 ≈1.5K token；压到 1200px 约省一半，多张拼一张更省。

用法:
  img-view.py a.png b.jpg                 # 各自缩到 ≤1200px，打印副本路径
  img-view.py *.png --grid 3 --label      # 拼成一张联络表（带文件名），一次看完
  img-view.py a.png --max 800             # 自定义长边
输出目录 /tmp/imgview/（不改动原图）。
"""
import argparse, glob, os, sys

PY = '/Users/rui/.orca/tools/ppt-venv/bin/python'
if not os.path.exists(PY):
    PY = sys.executable


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('imgs', nargs='+')
    ap.add_argument('--max', type=int, default=1200, dest='mx')
    ap.add_argument('--grid', type=int, default=0, help='每行列数，>1 时输出拼图')
    ap.add_argument('--label', action='store_true')
    ap.add_argument('--out', default='/tmp/imgview')
    a = ap.parse_args()
    files = []
    for g in a.imgs:
        files += sorted(glob.glob(g)) if any(c in g for c in '*?[') else [g]
    files = [f for f in files if os.path.isfile(f)]
    if not files:
        print('无有效图片'); return 2
    os.makedirs(a.out, exist_ok=True)
    from PIL import Image, ImageDraw
    tiles, metas = [], []
    for f in files:
        im = Image.open(f).convert('RGB')
        w, h = im.size
        if max(w, h) > a.mx:
            sc = a.mx / max(w, h)
            im = im.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.LANCZOS)
        tiles.append((os.path.basename(f), im)); metas.append((w, h))
    if a.grid > 1 or len(tiles) > 1:
        cols = max(1, a.grid or min(3, len(tiles)))
        rows = (len(tiles) + cols - 1) // cols
        cw = max(t[1].width for t in tiles) + 12
        ch = max(t[1].height for t in tiles) + 26
        sheet = Image.new('RGB', (cols * cw, rows * ch), 'white')
        d = ImageDraw.Draw(sheet)
        for i, (nm, im) in enumerate(tiles):
            x, y = (i % cols) * cw, (i // cols) * ch
            if a.label or True:
                d.text((x + 6, y + 5), nm[:70], fill='black')
            sheet.paste(im, (x + 6, y + 22))
        out = os.path.join(a.out, 'sheet-%d.png' % len(tiles))
        sheet.save(out)
        before = sum(os.path.getsize(f) for f in files)
        print(f"拼图 {out}（{sheet.width}x{sheet.height}，{len(tiles)} 张，原图合计 {before//1024}KB）")
        print(out)
        return 0
    for (nm, im), (ow, oh) in zip(tiles, metas):
        out = os.path.join(a.out, nm)
        im.save(out)
        print(f"{nm}: {ow}x{oh} → {im.width}x{im.height}  {os.path.getsize(out)//1024}KB  → {out}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
