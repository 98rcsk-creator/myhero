"""GLB（3Dモデル）の中身を調べる。Blender なしで動く（Python だけ）。

使い方: python3 .agents/skills/myhero-3d/scripts/glbinfo.py モデル.glb

出すもの: 頂点と三角形の数・大きさの範囲・材質・色の画像（テクスチャ）の有無と解像度・UV の有無・骨（skin）・アニメーション。
3D化サービスの書き出しを受け取ったら、まずこれで「色の画像が入っているか」を確かめる
（2026-12-06 の Meshy 無料枠の GLB は、形だけで色の画像も UV も入っていなかった）。
"""
import json
import struct
import sys


def main(path):
    b = open(path, 'rb').read()
    magic, ver, length = struct.unpack('<4sII', b[:12])
    if magic != b'glTF':
        sys.exit('GLB ではない: ' + path)
    off, chunks = 12, []
    while off < len(b):
        cl, ct = struct.unpack('<I4s', b[off:off + 8])
        chunks.append((ct, b[off + 8:off + 8 + cl]))
        off += 8 + cl
    js = json.loads(chunks[0][1])
    binc = chunks[1][1] if len(chunks) > 1 else b''
    print('ファイル', len(b), 'バイト／作ったソフト', js.get('asset', {}).get('generator'))
    for k in ['meshes', 'materials', 'textures', 'images', 'skins', 'animations', 'nodes']:
        print(' ', k, len(js.get(k, [])))
    acc = js.get('accessors', [])
    tri_total = 0
    uv_any = False
    for mi, m in enumerate(js.get('meshes', [])):
        for pr in m['primitives']:
            a = pr['attributes']
            v = acc[a['POSITION']]['count']
            t = acc[pr['indices']]['count'] // 3 if 'indices' in pr else v // 3
            tri_total += t
            uv = any(k.startswith('TEXCOORD') for k in a)
            uv_any = uv_any or uv
            print('  mesh', mi, m.get('name'), '頂点', v, '三角形', t, 'UV', 'あり' if uv else 'なし',
                  '範囲', acc[a['POSITION']].get('min'), '〜', acc[a['POSITION']].get('max'))
    print('  三角形の合計', tri_total)
    for i, mt in enumerate(js.get('materials', [])):
        print('  material', i, mt.get('name'), json.dumps(mt.get('pbrMetallicRoughness', {}), ensure_ascii=False)[:200])
    bv = js.get('bufferViews', [])
    for i, im in enumerate(js.get('images', [])):
        if 'bufferView' not in im:
            print('  image', i, '外部ファイル', im.get('uri'))
            continue
        v = bv[im['bufferView']]
        data = binc[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        w = h = None
        if data[:8] == b'\x89PNG\r\n\x1a\n':
            w, h = struct.unpack('>II', data[16:24])
        elif data[:2] == b'\xff\xd8':
            j = 2
            while j + 9 < len(data) and data[j] == 0xFF:
                mk = data[j + 1]
                ln = struct.unpack('>H', data[j + 2:j + 4])[0]
                if mk in (0xC0, 0xC1, 0xC2):
                    h, w = struct.unpack('>HH', data[j + 5:j + 9])
                    break
                j += 2 + ln
        print('  image', i, im.get('mimeType'), len(data), 'バイト', w, 'x', h)
    if not js.get('images') or not uv_any:
        print('⚠ 色の画像か UV が無い。顔（目・眉）は色の画像で描かれていることが多いので、色つきで書き出し直す')


if __name__ == '__main__':
    main(sys.argv[1])
