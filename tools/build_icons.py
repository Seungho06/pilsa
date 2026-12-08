"""앱 아이콘(주사위)을 icons/*.png 로 그린다.  사용: python build_icons.py  (추가 설치 필요 없음)"""
import pathlib, struct, zlib

out = pathlib.Path(__file__).resolve().parent.parent / 'icons'
out.mkdir(exist_ok=True)
RED, CREAM = (213, 57, 31), (255, 248, 236)
PIPS = [(.34, .34), (.66, .34), (.5, .5), (.34, .66), (.66, .66)]

def cover(d):                      # 경계까지의 거리(px) → 칠할 비율
    return max(0.0, min(1.0, .5 - d))

def png(size, name):
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            px, py = x + .5, y + .5
            a = max(cover(((px - cx * size) ** 2 + (py - cy * size) ** 2) ** .5 - .072 * size) for cx, cy in PIPS)
            rows += bytes(round(r + (c - r) * a) for r, c in zip(RED, CREAM))
    chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(rows), 9)) + chunk(b'IEND', b'')
    (out / name).write_bytes(data)

for size, name in ((180, 'apple-touch-icon.png'), (192, 'icon-192.png'), (512, 'icon-512.png')):
    png(size, name)
    print(name)
