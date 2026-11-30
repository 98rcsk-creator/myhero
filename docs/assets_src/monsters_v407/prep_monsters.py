# W2〜W4 のまもの23体（ユーザーが ChatGPT で描き直した絵・2026-11-30）を、ゲームの ENEMY_SPR_W に入れる形にする（★v407）
#   使い方（リポジトリのいちばん上で）: python3 docs/assets_src/monsters_v407/prep_monsters.py 出力.json [確認用.png]
#   元の絵：w2_src.png（背景マゼンタ・3体×2段）／w3_src.png（緑・4体＋3体）／w4a_src.png・w4b_src.png（緑・3体＋2体）。
#           metarun_v2_src.png・yukidarun_v2_src.png＝描き直してもらった1体（メタルンはドラゴンクエストのスライムに似ていたので形を変えた／雪だるまは崩れた前の絵のしっぽが残っていた）
#   切り抜きは ta3d_chars/prep_char.py の keyimg・figures（背景の色そのものからの遠さで抜く）。どのまものにも背景の色は使われていない
#   大きさ：ゲームで出す高さ（ふつう 約59px・大きい敵 約85px。canvas の内部の画素）の約1.2倍＝72px・104px で持つ。256色に減らす（§1-13）
#   雪山（W4）だけ、内側のふち2.5px（画面での太さ）に青みがかった灰色を55%重ねる。明るい雪の背景で、外側2pxと背景の比が 1.01〜1.39 → 全員1.65以上（§1-15・§1-16：外側には足さない）
#   （画面の太さ2px・50% だと、この大きさで入れてから縮めるぶん細くなって、3体が 1.57〜1.64 だった）
import sys, os, io, json, base64
import numpy as np
from PIL import Image, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(D,'..','ta3d_chars')); import prep_char as P
SHEETS=[('w2_src.png',[3,3],[(2,'normal'),(2,'normal'),(2,'normal'),(2,'normal'),(2,'normal'),(2,'giant')]),            # キノリン・モリリン・バンブー・ドングリン・マンドラ・ウッドゴーレム
        ('w3_src.png',[4,3],[(3,'normal'),(3,'normal'),(3,'spiky'),(3,'fast'),(3,'fast'),(3,'giant'),(3,'giant')]),   # クリボーン・メタルン（→v2）・マインドン・ゴロゴロ・ドリラー・カチカチ・ストーン
        ('w4a_src.png',[3,2],[(4,'normal'),(4,'normal'),(4,'normal'),(4,'normal'),(4,'fast')]),                       # ユキダルン（→v2）・モコモコ・ツラランリン・ヒョウガ・ペンペン
        ('w4b_src.png',[3,2],[(4,'fast'),(4,'giant'),(4,'giant'),(4,'shooter'),(4,'fire')])]                          # スノーウルフ・アイスン・シロクマ・フロストン・ブリザード
REDO={('w3_src.png',1):'metarun_v2_src.png',('w4a_src.png',0):'yukidarun_v2_src.png'}
STORE={'normal':72,'fast':72,'spiky':72,'shooter':72,'fire':72,'giant':104}
SHOW={'normal':35*1.34*1.25,'fast':35*1.34*1.25,'spiky':35*1.34*1.25,'shooter':35*1.34*1.25,'fire':36*1.34*1.25,'giant':51*1.34*1.25}   # ゲームで出す高さ（内部の画素）
def cut(fn,rows):
    A=P.keyimg(Image.open(os.path.join(D,fn)),False); return [f for r in P.figures(A,rows,False) for f in r]
def inner_rim(im,w_show,store,show,s0=0.5,col=(58,74,104)):   # 画面で w_show px の内側のふち（シルエットは変えない）
    w=w_show*store/show; a=np.asarray(im).astype(float); m=(a[...,3]>128).astype(np.uint8)*255; band=np.zeros(m.shape); cur=m.copy(); d=0
    while d<w:
        er=np.asarray(Image.fromarray(cur).filter(ImageFilter.MinFilter(3))); edge=(cur>0)&(er==0); band[edge]=s0*max(0.0,1-d/w); cur=er; d+=1
    k=band[...,None]; a[...,:3]=a[...,:3]*(1-k)+np.array(col)*k; return Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA')
def b64png(im):
    q=im.quantize(colors=256,method=Image.Quantize.FASTOCTREE); bio=io.BytesIO(); q.save(bio,'PNG',optimize=True); return base64.b64encode(bio.getvalue()).decode()
out={}; prev=[]
for fn,rows,types in SHEETS:
    figs=cut(fn,rows); assert len(figs)==len(types),(fn,len(figs))
    for i,(w,t) in enumerate(types):
        f=figs[i]
        if (fn,i) in REDO: f=cut(REDO[(fn,i)],[1])[0]
        im=Image.fromarray(f,'RGBA'); H=STORE[t]; im=im.resize((max(1,round(im.width*H/im.height)),H),Image.LANCZOS)
        if w==4: im=inner_rim(im,2.5,H,SHOW[t],0.55)
        out.setdefault(str(w),{}).setdefault(t,[]).append(b64png(im)); prev.append(im)
json.dump(out,open(sys.argv[1],'w')); print('bytes',sum(len(x) for w in out.values() for l in w.values() for x in l))
if len(sys.argv)>2:
    W=sum(p.width+8 for p in prev); S=Image.new('RGBA',(W,112),(40,60,90,255)); x=4
    for p in prev: S.alpha_composite(p,(x,108-p.height)); x+=p.width+8
    S.save(sys.argv[2])
