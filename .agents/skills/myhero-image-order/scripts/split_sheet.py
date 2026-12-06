"""白背景に横一列で並んだ絵（三面図など）を、1体ずつの正方形の画像に切り分ける。3D化サービスに入れる用。

使い方: python3 split_sheet.py 三面図.png 出力フォルダ [名前,名前,...（既定 front,side,back）] [大きさ=1024]

- 絵と絵の間の白い列で区切る。3枚とも同じ倍率で縮め、足元の高さをそろえて白い正方形に置く
- 区切れた数と、それぞれの高さ（上下の位置）を出す。高さの差が大きいと、3D化で形が崩れやすい
  （2026-12-06 のルーベルトの三面図は 845／848／843px で差0.6%以内＝良い）
- 背景が白でない絵（緑の背景など）には使えない
"""
import os
import sys

import numpy as np
from PIL import Image


def main(src, outdir, names='front,side,back', size=1024):
    names = names.split(',')
    size = int(size)
    im = Image.open(src).convert('RGB')
    a = np.asarray(im).astype(int)
    fg = np.abs(a - 255).sum(axis=2) > 30
    col = fg.sum(axis=0)
    runs, s, inr = [], 0, False
    for x in range(a.shape[1]):
        if col[x] > 2 and not inr:
            s, inr = x, True
        elif col[x] <= 2 and inr:
            runs.append((s, x))
            inr = False
    if inr:
        runs.append((s, a.shape[1]))
    runs = [r for r in runs if r[1] - r[0] > 40]
    print('見つかった絵の数', len(runs), runs)
    if len(runs) != len(names):
        print('⚠ 名前の数と合わない。絵どうしがくっついていると区切れない')
    boxes = []
    for (x0, x1) in runs[:len(names)]:
        ys = np.where(fg[:, x0:x1].any(axis=1))[0]
        boxes.append((x0, int(ys.min()), x1, int(ys.max())))
    for n, b in zip(names, boxes):
        print(n, '上', b[1], '下', b[3], '高さ', b[3] - b[1])
    hmax = max(b[3] - b[1] for b in boxes)
    k = (size * 0.86) / hmax
    os.makedirs(outdir, exist_ok=True)
    for n, b in zip(names, boxes):
        c = im.crop(b)
        c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
        sq = Image.new('RGB', (size, size), (255, 255, 255))
        sq.paste(c, ((size - c.width) // 2, size - int(size * 0.07) - c.height))
        p = os.path.join(outdir, n + '.png')
        sq.save(p)
        print('保存', p)


if __name__ == '__main__':
    main(*sys.argv[1:])
