import random, sys
from PIL import Image, ImageOps

OUT = sys.argv[1]
S = 64
HORIZON = 30


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Canvas:
    def __init__(self, bg=None):
        self.im = Image.new('RGBA', (S, S), bg or (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x, y, c):
        if 0 <= x < S and 0 <= y < S:
            self.px[x, y] = hexc(c) + (255,) if isinstance(c, str) else c

    def r(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.p(xx, yy, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, rad, c):
        for y in range(cy - rad, cy + rad + 1):
            for x in range(cx - rad, cx + rad + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rad * rad + rad // 2:
                    self.p(x, y, c)


VARIANTS = [
    dict(name='Dayshift', slug='dayshift', flip=False, tower=22, flare=True, celestial='sun', sun_x=48, stars=False,
         sky=['#3f86d6', '#5a9ee0', '#7db8ec', '#a5d0f4', '#cfe6f9'], sea=['#2f7fc4', '#2268ae', '#1a548f'], wave='#5aa4e6',
         cloud='#f4f9ff', clouds=[(6, 8, 14), (38, 14, 16)], sun='#ffe9a0',
         leg='#e2561d', leg_hi='#f4813a', leg_sh='#a73c12', deck='#4a2e22', deck_hi='#6a4636', block='#d3dbe3', roof='#3b4651', win='#27425f',
         ta='#d9382c', tb='#f4f7fa', rail='#6a7480', lamp='#ffe66b', pad='#2f8a3e', crane='#f1f4f7'),
    dict(name='Sundown', slug='sundown', flip=True, tower=19, flare=True, celestial='sun', sun_x=30, stars=False,
         sky=['#2d2466', '#6a2f7a', '#c4476a', '#ee7a50', '#ffb765'], sea=['#5a3a7e', '#3d2f6e', '#2a2358'], wave='#e8805e',
         cloud='#f08a6a', clouds=[(4, 10, 16), (42, 6, 14), (28, 18, 12)], sun='#ffe39a',
         leg='#f0b232', leg_hi='#ffd866', leg_sh='#b0780f', deck='#2b1b33', deck_hi='#4a3350', block='#e6c9b8', roof='#3a2542', win='#ffd15e',
         ta='#cf3a4d', tb='#fbe9d8', rail='#6d4a69', lamp='#ffe66b', pad='#3b8a5c', crane='#fbe9d8'),
    dict(name='Nightwatch', slug='nightwatch', flip=False, tower=24, flare=True, celestial='moon', sun_x=14, stars=True,
         sky=['#070b24', '#0c1436', '#121e4a', '#1a2b5e', '#243b73'], sea=['#143266', '#102a56', '#0b2046'], wave='#2e5c9e',
         cloud='#2c3f78', clouds=[(36, 12, 18)], sun='#f4f1c8',
         leg='#1fb5a8', leg_hi='#58e6d6', leg_sh='#107068', deck='#0e1a2c', deck_hi='#1f3350', block='#7c92aa', roof='#1b2638', win='#ffe27a',
         ta='#e0534a', tb='#dfe9f3', rail='#4a5d74', lamp='#ffe66b', pad='#1f6b46', crane='#aebdcc'),
    dict(name='Squall', slug='squall', flip=True, tower=21, flare=False, celestial='none', sun_x=0, stars=False,
         sky=['#3e4b5a', '#566676', '#6f8191', '#8a9dab', '#a6b5c0'], sea=['#3b5d73', '#2d4b60', '#223c4e'], wave='#6f98b0',
         cloud='#2f3a46', clouds=[(2, 6, 22), (30, 4, 24), (14, 15, 20), (44, 16, 16)], sun='#fff',
         leg='#c8302c', leg_hi='#ec5f52', leg_sh='#85201e', deck='#26303a', deck_hi='#3f4d5a', block='#c4ced6', roof='#2b3640', win='#ffd15e',
         ta='#e0a21c', tb='#eef1f4', rail='#5a6772', lamp='#ffe66b', pad='#3a7d52', crane='#e8edf1'),
    dict(name='Glacier', slug='glacier', flip=False, tower=20, flare=False, celestial='sun', sun_x=18, stars=False,
         sky=['#8cc7e6', '#a9d7ee', '#c4e5f4', '#dcf0f8', '#eef8fc'], sea=['#4a9ac4', '#3a85b0', '#2d6f98'], wave='#8cd0ee',
         cloud='#ffffff', clouds=[(30, 9, 18), (4, 16, 12)], sun='#fff6c8',
         leg='#47c6ea', leg_hi='#9bebfa', leg_sh='#227d9e', deck='#1d3552', deck_hi='#34567c', block='#f1f6fa', roof='#35516e', win='#3a6a9a',
         ta='#2f6fcf', tb='#ffffff', rail='#6c8aa6', lamp='#ffe66b', pad='#2e8a7a', crane='#ffffff'),
    dict(name='Gilded', slug='gilded', flip=True, tower=24, flare=True, celestial='moon', sun_x=44, stars=True,
         sky=['#14082a', '#241048', '#3a1b66', '#5a2a82', '#7d3c96'], sea=['#2a1a56', '#20144a', '#170e3a'], wave='#6a45a8',
         cloud='#4c2c78', clouds=[(6, 14, 16)], sun='#ffe9ad',
         leg='#ffcf3a', leg_hi='#fff08a', leg_sh='#b88512', deck='#0d0818', deck_hi='#2a1d44', block='#e8d9a8', roof='#2a1d44', win='#ff9fd0',
         ta='#ffcf3a', tb='#fff7e0', rail='#8a6fb0', lamp='#fff08a', pad='#2e8a6a', crane='#fff3c0'),
]


def background(v, f):
    c = Canvas((0, 0, 0, 255))
    sky = v['sky']
    n = len(sky)
    band = HORIZON / n
    for y in range(HORIZON):
        i = min(int(y / band), n - 1)
        for x in range(S):
            col = sky[i]
            edge = (y + 1) / band
            if i + 1 < n and abs(y - (i + 1) * band + 1) < 1 and (x + y) % 2 == 0:
                col = sky[i + 1]
            c.p(x, y, col)
    rnd = random.Random(v['slug'])
    if v['stars']:
        for _ in range(16):
            x, y = rnd.randrange(2, 62), rnd.randrange(1, 20)
            if (x + y + f) % 5 != 0:
                c.p(x, y, '#ffffff')
    cel = v['celestial']
    sx = v['sun_x']
    if cel == 'sun':
        c.disc(sx, 24, 5, v['sun'])
    elif cel == 'moon':
        c.disc(sx, 12, 5, v['sun'])
        c.disc(sx + 3, 10, 4, v['sky'][2])
    for (x, y, w) in v['clouds']:
        c.r(x, y, w, 2, v['cloud'])
        c.r(x + 3, y - 1, max(w - 7, 2), 1, v['cloud'])
        c.r(x + 1, y + 2, max(w - 4, 2), 1, v['cloud'])
    sea = v['sea']
    for y in range(HORIZON, S):
        i = min((y - HORIZON) * len(sea) // (S - HORIZON), len(sea) - 1)
        c.r(0, y, S, 1, sea[i])
    c.r(0, HORIZON, S, 1, v['sky'][-1])
    for y in range(HORIZON + 2, S, 3):
        dirn = 1 if (y // 3) % 2 else -1
        for x in range(S):
            if ((x + y * 7 + f * 2 * dirn) % 18) < 3:
                c.p(x, y, v['wave'])
    if cel != 'none':
        cx = sx
        for y in range(HORIZON + 1, 50):
            w = max(7 - (y - HORIZON) // 3, 1)
            if (y + f) % 2 == 0:
                c.r(cx - w // 2, y, w, 1, v['sun'])
    return c


def platform(v, f):
    c = Canvas()
    leg, hi, sh = v['leg'], v['leg_hi'], v['leg_sh']
    for lx in (14, 24, 36, 46):
        c.r(lx, 40, 4, 16, leg)
        c.r(lx, 40, 1, 16, hi)
        c.r(lx + 3, 40, 1, 16, sh)
        c.r(lx, 46, 4, 1, sh)
        c.r(lx, 51, 4, 1, sh)
    for (a, b) in ((18, 24), (40, 46)):
        c.line(a, 42, b - 1, 51, sh)
        c.line(b - 1, 42, a, 51, sh)
    c.r(12, 55, 42, 3, sh)
    c.r(12, 55, 42, 1, hi)
    # deck
    c.r(10, 36, 46, 4, v['deck'])
    c.r(10, 36, 46, 1, v['deck_hi'])
    c.r(10, 40, 46, 1, '#000000')
    for x in range(13, 55, 6):
        c.p(x, 38, v['lamp'])
    # helipad
    c.line(5, 36, 10, 39, v['deck'])
    c.r(3, 33, 15, 2, v['rail'])
    c.r(5, 35, 1, 1, v['rail'])
    c.r(15, 35, 1, 1, v['rail'])
    c.r(5, 30, 11, 3, v['pad'])
    for (x, y) in ((8, 30), (8, 31), (8, 32), (9, 31), (10, 30), (10, 31), (10, 32)):
        c.p(x, y, v['lamp'])
    # crane
    c.r(18, 31, 5, 5, v['rail'])
    c.r(19, 32, 2, 1, v['win'])
    c.line(21, 31, 11, 16, v['crane'])
    c.line(22, 31, 12, 16, v['crane'])
    c.line(11, 17, 11, 24, v['rail'])
    c.r(10, 24, 3, 1, v['lamp'])
    # tower
    top = 36 - v['tower']
    cx = 29
    for y in range(top, 36):
        hw = 2 + round(3 * (y - top) / v['tower'])
        band = ((36 - y) // 3) % 2
        col = v['ta'] if band == 0 else v['tb']
        c.r(cx - hw, y, hw * 2, 1, col)
        c.p(cx - hw, y, v['rail'])
        c.p(cx + hw - 1, y, v['rail'])
        if (y - top) % 6 == 3:
            c.line(cx - hw, y, cx + hw - 1, y - 3, v['rail'])
    mid = top + 8
    hw = 2 + round(3 * 8 / v['tower'])
    c.r(cx - hw - 1, mid, hw * 2 + 2, 1, v['rail'])
    c.r(cx - 3, top - 3, 6, 3, v['lamp'])
    c.r(cx - 1, top - 6, 2, 3, v['ta'])
    c.p(cx, top - 8, v['rail'])
    c.p(cx, top - 7, v['rail'])
    # accommodation
    c.r(36, 27, 16, 9, v['block'])
    c.r(36, 26, 16, 1, v['roof'])
    c.r(39, 23, 6, 3, v['block'])
    c.r(39, 22, 6, 1, v['roof'])
    for x in range(38, 51, 2):
        c.p(x, 29, v['win'])
        c.p(x, 32, v['win'])
    c.r(36, 35, 16, 1, v['rail'])
    c.line(47, 22, 47, 18, v['rail'])
    # flare
    if v['flare']:
        c.r(54, 18, 1, 18, v['rail'])
        c.p(54, 17, '#f08a1c')
        c.p(54, 16, '#ffe66b')
        if f % 2:
            c.p(53, 17, '#f08a1c')
            c.p(54, 15, '#f08a1c')
        else:
            c.p(55, 17, '#f08a1c')
    # foam
    for lx in (14, 24, 36, 46):
        for dx in range(-1, 6):
            if (dx + f + lx) % 2 == 0:
                c.p(lx + dx, 56, '#ffffff')
        if f % 2 == 0:
            c.p(lx - 1, 58, '#ffffff')
            c.p(lx + 4, 58, '#ffffff')
        else:
            c.p(lx, 58, '#ffffff')
            c.p(lx + 3, 58, '#ffffff')
    for x in range(12, 54, 3):
        if (x + f) % 2 == 0:
            c.p(x, 57, '#ffffff')
    return c.im


def frame(v, f):
    bg = background(v, f).im
    pl = platform(v, f)
    if v['flip']:
        pl = ImageOps.mirror(pl)
    bg.alpha_composite(pl)
    return bg.convert('RGB')


for v in VARIANTS:
    frames = [frame(v, f).resize((384, 384), Image.NEAREST) for f in range(4)]
    frames[0].save(f"{OUT}/{v['slug']}.gif", save_all=True, append_images=frames[1:], duration=320, loop=0, optimize=False)
print('ok')
