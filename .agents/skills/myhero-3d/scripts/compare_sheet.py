"""元の絵（三面図を切り分けたもの）と、3Dモデルの描き出しを、上下に並べた比べる画像を作る。ユーザーに送る用。

使い方:
  python3 compare_sheet.py 出力.png --ref front=正面.png side=横.png back=後ろ.png --render 描き出しのフォルダ [--label 下の段の説明]

- 上の段：元の絵（無い向きは空欄）。下の段：render_turn.py の front / q34 / side / back
- 日本語の文字に使うフォントは、見つかったものを使う（Windows のメイリオ・游ゴシック、Linux の IPA ゴシックなど）
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFont

FONTS = ['C:/Windows/Fonts/meiryo.ttc', 'C:/Windows/Fonts/YuGothM.ttc', 'C:/Windows/Fonts/msgothic.ttc',
         '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf', '/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc']


def font(size):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--ref', nargs='*', default=[])
    ap.add_argument('--render', required=True)
    ap.add_argument('--label', default='上：元の絵　下：3Dモデルの描き出し')
    ap.add_argument('--size', type=int, default=420)
    a = ap.parse_args()
    ref = dict(r.split('=', 1) for r in a.ref)
    S = a.size
    cols = ['front', 'q34', 'side', 'back']
    lab = {'front': '正面', 'q34': '斜め', 'side': '横', 'back': '後ろ'}
    out = Image.new('RGB', (S * 4 + 30, S * 2 + 90), (24, 26, 32))
    dr = ImageDraw.Draw(out)
    f26, f20 = font(26), font(20)
    for i, c in enumerate(cols):
        x = i * (S + 10)
        dr.text((x + 8, 6), lab[c], fill=(255, 230, 120), font=f26)
        if c in ref:
            out.paste(Image.open(ref[c]).convert('RGB').resize((S, S)), (x, 40))
        else:
            dr.text((x + 20, 40 + S // 2), '（元の絵なし）', fill=(160, 160, 160), font=f26)
        p = os.path.join(a.render, c + '.png')
        if os.path.exists(p):
            out.paste(Image.open(p).convert('RGB').resize((S, S)), (x, 50 + S))
    dr.text((8, S * 2 + 58), a.label, fill=(220, 220, 220), font=f20)
    out.save(a.out)
    print('作った', a.out, out.size)


if __name__ == '__main__':
    main()
