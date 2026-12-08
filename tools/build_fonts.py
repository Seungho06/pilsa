"""index.html에 쓰인 글자만 남겨 fonts/*.woff2 를 만든다.  사용: python build_fonts.py <ttf 폴더>
원본은 모두 Google Fonts의 공개 라이선스(OFL/Apache) 서체."""
import sys, pathlib
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib import instancer
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen

root = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1])
page = (root / 'index.html').read_text('utf-8')
latin = ''.join(map(chr, range(0x20, 0x7f))) + ''.join(map(chr, range(0xa0, 0x180))) + '‘’“”–—…'
korean = latin + ''.join(sorted({c for c in page if ord(c) > 0x7f})) + '·−'

JOBS = [  # 결과 이름, 원본, 가변축 고정값
    ('garamond', 'EBGaramond', {'wght': 400}), ('garamond-italic', 'EBGaramond-Italic', {'wght': 400}),
    ('typewriter', 'CourierPrime', None), ('bodoni', 'BodoniModa', {'wght': 420, 'opsz': 28}),
    ('geometric', 'Jost', {'wght': 500}), ('grotesk', 'Archivo', {'wght': 760, 'wdth': 80}),
    ('hand', 'Caveat', {'wght': 500}), ('book', 'Spectral', None), ('poster', 'Gloock', None), ('oldprint', 'IMFell', None),
    ('ko-serif', 'GowunBatang', None), ('ko-sans', 'Pretendard-Medium', None), ('ko-bold', 'Pretendard-Bold', None),
    ('pilsa-print', 'Andika', None)]

def penmanship(f):
    """4선에 꼭 맞도록 Andika를 다듬는다: 대문자·숫자는 윗선까지, g j p q y는 아랫선까지.
    (Andika는 예약된 이름이므로 바꾼 서체는 Pilsa Print로 이름을 바꾼다.)"""
    gs, cmap, glyf, hmtx, u = f.getGlyphSet(), f.getBestCmap(), f['glyf'], f['hmtx'], f['head'].unitsPerEm
    up, down = .781 / .713, .281 / .234
    new = {}
    for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789gjpqy':
        name = cmap[ord(ch)]
        rec = DecomposingRecordingPen(gs); gs[name].draw(rec)
        pen = TTGlyphPen(None)
        if ch in 'gjpqy':
            move = lambda p: None if p is None else (p[0], p[1] * down if p[1] < -.02 * u else p[1])
            for op, args in rec.value: getattr(pen, op)(*[move(a) for a in args])
            adv = hmtx[name][0]
        else:
            rec.replay(TransformPen(pen, (up, 0, 0, up, 0, 0))); adv = round(hmtx[name][0] * up)
        new[name] = (pen.glyph(), adv)
    for name, (g, adv) in new.items():
        g.recalcBounds(glyf); g.coordinates.toInt(); g.recalcBounds(glyf); glyf[name] = g; hmtx[name] = (adv, g.xMin)
    for rec in f['name'].names:
        if rec.nameID in (1, 3, 4, 6, 16): rec.string = 'PilsaPrint' if rec.nameID == 6 else 'Pilsa Print'

for out, name, axes in JOBS:
    f = TTFont(src / f'{name}.ttf')
    if axes: f = instancer.instantiateVariableFont(f, axes)
    if out == 'pilsa-print': penmanship(f)
    o = subset.Options(); o.hinting = False; o.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]; o.layout_features = ['kern', 'liga', 'calt', 'ccmp', 'mark', 'mkmk', 'locl']
    s = subset.Subsetter(o); s.populate(text=korean if out.startswith('ko') else latin); s.subset(f)
    f.flavor = 'woff2'; f.save(root / 'fonts' / f'{out}.woff2')
    print(out, (root / 'fonts' / f'{out}.woff2').stat().st_size // 1024, 'KB')
