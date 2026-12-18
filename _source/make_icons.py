"""Draw the Cashflow app icons as PNG files, with no image libraries.

The mark is the same one as in the page header: an indigo tile with a white
rising line, drawn in a 32-unit box. Shapes are drawn with signed distances,
which gives smooth, anti-aliased edges.
"""
import math, os, struct, sys, zlib

# The icons are served from the repository root, next to the website's index.html.
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

C0 = (0x63, 0x66, 0xf1)  # top-left of the tile
C1 = (0x43, 0x38, 0xca)  # bottom-right of the tile


def cubic(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return pts


# M7 21.5 c3.2-6.5 6-8.8 9-5 s5.8 1.3 9-5  (same path as the header logo)
LINE = cubic((7, 21.5), (10.2, 15), (13, 12.7), (16, 16.5)) + cubic((16, 16.5), (19, 20.3), (21.8, 17.8), (25, 11.5))[1:]
END = (25, 11.5)


def png(path, w, h, rgba):
    raw = b''.join(b'\x00' + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(data)


def draw(size, radius_units, glyph_scale=1.0, stroke=3.2, dot=2.4):
    """radius_units: corner radius of the tile in 32-unit space (None = full bleed square)."""
    s = size / 32.0
    rgba = bytearray(size * size * 4)
    # tile
    for y in range(size):
        for x in range(size):
            px, py = x + 0.5, y + 0.5
            if radius_units is None:
                a = 1.0
            else:
                r = radius_units * s
                qx = abs(px - size / 2) - (size / 2 - r)
                qy = abs(py - size / 2) - (size / 2 - r)
                d = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r
                a = min(1.0, max(0.0, 0.5 - d))
            t = (px + py) / (2 * size)
            i = (y * size + x) * 4
            rgba[i:i + 4] = bytes((round(C0[0] + (C1[0] - C0[0]) * t), round(C0[1] + (C1[1] - C0[1]) * t), round(C0[2] + (C1[2] - C0[2]) * t), round(255 * a)))
    # glyph coverage: distance to the line (round caps) and to the end dot
    cov = [0.0] * (size * size)
    hw = stroke / 2 * s * glyph_scale
    def to_px(p):
        return (16 + (p[0] - 16) * glyph_scale) * s, (16 + (p[1] - 16) * glyph_scale) * s
    pts = [to_px(p) for p in LINE]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        x0, x1 = int(min(ax, bx) - hw - 2), int(max(ax, bx) + hw + 2)
        y0, y1 = int(min(ay, by) - hw - 2), int(max(ay, by) + hw + 2)
        dx, dy = bx - ax, by - ay
        L = dx * dx + dy * dy or 1e-9
        for y in range(max(0, y0), min(size, y1 + 1)):
            for x in range(max(0, x0), min(size, x1 + 1)):
                px, py = x + 0.5, y + 0.5
                t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
                d = math.hypot(px - ax - t * dx, py - ay - t * dy) - hw
                c = min(1.0, max(0.0, 0.5 - d))
                k = y * size + x
                if c > cov[k]:
                    cov[k] = c
    cx, cy = to_px(END)
    rr = dot * s * glyph_scale
    for y in range(max(0, int(cy - rr - 2)), min(size, int(cy + rr + 3))):
        for x in range(max(0, int(cx - rr - 2)), min(size, int(cx + rr + 3))):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy) - rr
            c = min(1.0, max(0.0, 0.5 - d))
            k = y * size + x
            if c > cov[k]:
                cov[k] = c
    for k, c in enumerate(cov):
        if c <= 0:
            continue
        i = k * 4
        for j in range(3):
            rgba[i + j] = round(rgba[i + j] * (1 - c) + 255 * c)
        rgba[i + 3] = max(rgba[i + 3], round(255 * c))
    return rgba


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [
        ('icon-192.png', 192, 7.5, 1.0),
        ('icon-512.png', 512, 7.5, 1.0),
        ('maskable-192.png', 192, None, 0.86),
        ('maskable-512.png', 512, None, 0.86),
        ('apple-touch-icon.png', 180, None, 0.95),
        ('favicon-32.png', 32, 7.5, 1.05),
    ]
    for name, size, rad, sc in jobs:
        png(os.path.join(OUT, name), size, size, draw(size, rad, sc))
        print('wrote', name)
    with open(os.path.join(OUT, 'favicon.svg'), 'w') as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6366f1"/><stop offset="1" stop-color="#4338ca"/></linearGradient></defs><rect width="32" height="32" rx="7.5" fill="url(#g)"/><path d="M7 21.5c3.2-6.5 6-8.8 9-5s5.8 1.3 9-5" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/><circle cx="25" cy="11.5" r="2.4" fill="#fff"/></svg>\n')
    print('wrote favicon.svg')


if __name__ == '__main__':
    main()
