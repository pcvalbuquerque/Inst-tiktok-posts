"""Gerador de carrossel Porto Labs (1080x1350), estilo escuro com laranja/vermelho.
uso: python3 carrossel.py spec.json pasta_saida prefixo"""
import json, sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = 1080, 1350
BG = (11, 11, 13)
ORANGE = (255, 122, 38)
RED = (255, 42, 66)
WHITE = (245, 245, 244)
GRAY = (176, 170, 164)
DIM = (120, 114, 108)
F = '/usr/share/fonts/opentype/inter/'
def font(name, size): return ImageFont.truetype(F + name, size)
BLACK = 'InterDisplay-Black.otf'; XB = 'InterDisplay-ExtraBold.otf'; BOLD = 'Inter-Bold.otf'
MED = 'Inter-Medium.otf'; REG = 'Inter-Regular.otf'; SEMI = 'Inter-SemiBold.otf'
TAG = ''
HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = Image.open(os.path.join(HERE, 'logo.png')).convert('RGBA')


def background(seed, glow_xy=(0.8, 0.25), glow2_xy=(0.1, 0.9)):
    rnd = random.Random(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img = np.zeros((H, W, 3), np.float32) + np.array(BG, np.float32)
    def glow(cx, cy, r, col, k):
        d = np.sqrt(((xx - cx) / r) ** 2 + ((yy - cy) / r) ** 2)
        a = np.clip(1 - d, 0, 1) ** 2.2 * k
        return a[..., None] * (np.array(col, np.float32) - img)
    img += glow(glow_xy[0] * W, glow_xy[1] * H, 1000, (70, 30, 12), 0.55)
    img += glow(glow2_xy[0] * W, glow2_xy[1] * H, 800, (40, 16, 18), 0.35)
    # dotted grid
    out = Image.fromarray(np.clip(img, 0, 255).astype('uint8'))
    d = ImageDraw.Draw(out)
    for y in range(40, H, 54):
        for x in range(40, W, 54):
            d.point((x, y), fill=(34, 31, 29))
    # grain
    n = (np.random.default_rng(seed).normal(0, 3, (H, W, 1))).astype(np.float32)
    arr = np.clip(np.asarray(out).astype(np.float32) + n, 0, 255).astype('uint8')
    return Image.fromarray(arr)


def wrap(draw, text, fnt, maxw):
    lines = []
    for para in text.split('\n'):
        words, cur = para.split(), ''
        for w in words:
            t = (cur + ' ' + w).strip()
            if draw.textlength(t, font=fnt) <= maxw: cur = t
            else:
                if cur: lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def fit_font(draw, text, name, size, maxw, maxlines, minsize=40):
    while size > minsize:
        f = font(name, size)
        if len(wrap(draw, text, f, maxw)) <= maxlines and all(draw.textlength(w, font=f) <= maxw for w in text.split()):
            return f
        size -= 4
    return font(name, minsize)


def logo(img, x=64, y=58, w=230):
    l = LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
    img.paste(l, (x, y), l)


def counter(img, i, n):
    d = ImageDraw.Draw(img); f = font(BOLD, 26); t = f'{i} / {n}'
    tw = d.textlength(t, font=f)
    d.rounded_rectangle((W - 64 - tw - 32, 56, W - 64, 100), 10, fill=None, outline=(90, 84, 80), width=2)
    d.text((W - 64 - tw - 16, 64), t, font=f, fill=GRAY)


def bar(d, x, y, w=64): d.rounded_rectangle((x, y, x + w, y + 6), 3, fill=ORANGE)


def ghost(img, text, xy, size, color=(255, 255, 255), alpha=14):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    while size > 120 and d.textlength(text, font=font(BLACK, size)) > W + 200: size -= 10
    d.text(xy, text, font=font(BLACK, size), fill=(0, 0, 0, 0), stroke_width=3, stroke_fill=color + (alpha,))
    img.paste(lay, (0, 0), lay)


def dots(img, i, n):
    d = ImageDraw.Draw(img); gap = 26; x0 = W / 2 - (n - 1) * gap / 2
    for k in range(n):
        x = x0 + k * gap; r = 7 if k == i - 1 else 5
        d.ellipse((x - r, H - 72 - r, x + r, H - 72 + r), fill=ORANGE if k == i - 1 else (70, 64, 60))


TOP, BOT = 170, 1230


def cover(s, n, seed):
    img = background(seed, (0.85, 0.15), (0.05, 0.75)); d = ImageDraw.Draw(img)
    logo(img)
    x, maxw = 72, W - 144
    white, orange = s['title'], s['accent']
    fs = font(REG, 42)
    size = 132
    while True:
        f = font(XB, size); lh = int(size * 1.1)
        lw, lo = wrap(d, white, f, maxw), wrap(d, orange, f, maxw)
        sub = wrap(d, s.get('sub', ''), fs, maxw)
        h = 50 + (len(lw) + len(lo)) * lh + 40 + len(sub) * 58
        if h <= 900 or size <= 70: break
        size -= 4
    y = TOP + (BOT - TOP - h) * 0.55
    bar(d, x, y, 120); y += 50
    for t in lw: d.text((x, y), t, font=f, fill=WHITE); y += lh
    for t in lo: d.text((x, y), t, font=f, fill=ORANGE); y += lh
    y += 40
    for t in sub: d.text((x, y), t, font=fs, fill=(220, 214, 208)); y += 58
    fa = font(SEMI, 30)
    d.text((W - 72 - d.textlength('ARRASTE  →', font=fa), H - 96), 'ARRASTE  →', font=fa, fill=WHITE)
    return img


def layout_content(d, s, k, maxw):
    stat = s.get('stat', '')
    fstat = fit_font(d, stat, XB, int(s.get('statsize', 230) * 1.12 * k), maxw, 1, 90) if stat else None
    ft = fit_font(d, s['title'], BOLD, int(72 * k), maxw, 3, 44)
    fb = font(REG, int(44 * k))
    sl = wrap(d, stat, fstat, maxw) if stat else []
    tl = wrap(d, s['title'], ft, maxw)
    bl = wrap(d, s.get('body', ''), fb, maxw) if s.get('body') else []
    sh = int(fstat.size * 1.02) if stat else 0
    tlh, blh = int(ft.size * 1.16), int(fb.size * 1.45)
    gap = int(fstat.size * 0.16) + 30 if stat else 0
    h = (74 if TAG else 0) + len(sl) * sh + gap + 46 + len(tl) * tlh + (34 + len(bl) * blh if bl else 0)
    return fstat, ft, fb, sl, tl, bl, sh, tlh, blh, gap, h


def content(s, i, n, seed):
    gx = [(0.9, 0.2), (0.15, 0.2), (0.8, 0.55), (0.2, 0.45)][i % 4]
    img = background(seed, gx, (1 - gx[0], 0.95)); d = ImageDraw.Draw(img)
    logo(img); counter(img, i, n); dots(img, i, n)
    x, maxw = 72, W - 144
    k = 1.15
    while True:
        L = layout_content(d, s, k, maxw)
        if L[-1] <= 960 or k <= 0.75: break
        k -= 0.03
    fstat, ft, fb, sl, tl, bl, sh, tlh, blh, gap, h = L
    y = TOP + (BOT - TOP - h) * 0.5
    if TAG:
        ftag = font(SEMI, 27); tw = d.textlength(TAG, font=ftag)
        d.rounded_rectangle((x, y, x + tw + 40, y + 52), 26, fill=(40, 24, 16), outline=(120, 60, 24), width=2)
        d.text((x + 20, y + 10), TAG, font=ftag, fill=(255, 170, 110)); y += 74
    for t in sl: d.text((x - 4, y), t, font=fstat, fill=ORANGE); y += sh
    y += gap; bar(d, x, y); y += 46
    for t in tl: d.text((x, y), t, font=ft, fill=WHITE); y += tlh
    if bl:
        y += 34
        for t in bl: d.text((x, y), t, font=fb, fill=GRAY); y += blh
    return img


def final(s, n, seed):
    img = background(seed, (0.5, 0.35), (0.5, 1.1)); d = ImageDraw.Draw(img)
    maxw = W - 160
    f = font(BOLD, 80); fc = font(REG, 42); ff = font(REG, 26)
    lw, lo = wrap(d, s['title'], f, maxw), wrap(d, s['accent'], f, maxw)
    cl = wrap(d, s['cta'], fc, maxw)
    w = 640; l = LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
    h = l.height + 110 + (len(lw) + len(lo)) * 96 + 50 + 70 + len(cl) * 60
    y = TOP + (BOT - 60 - TOP - h) * 0.5
    img.paste(l, ((W - w) // 2, int(y)), l); y += l.height + 110
    for t, c in [(t, WHITE) for t in lw] + [(t, ORANGE) for t in lo]:
        d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=c); y += 96
    y += 50; d.rounded_rectangle((W / 2 - 36, y, W / 2 + 36, y + 7), 3, fill=ORANGE); y += 70
    for t in cl:
        d.text(((W - d.textlength(t, font=fc)) / 2, y), t, font=fc, fill=(225, 220, 214)); y += 60
    lines = wrap(d, s.get('fonte', ''), ff, maxw)
    yy = H - 64 - len(lines) * 34
    for t in lines:
        d.text(((W - d.textlength(t, font=ff)) / 2, yy), t, font=ff, fill=DIM); yy += 34
    return img


def build(spec, outdir, prefix):
    global TAG; TAG = spec.get('tag', '').upper()
    os.makedirs(outdir, exist_ok=True)
    slides = spec['slides']; n = len(slides); paths = []
    for i, s in enumerate(slides, 1):
        seed = hash((prefix, i)) & 0xffff
        if i == 1: img = cover(s, n, seed)
        elif i == n: img = final(s, n, seed)
        else: img = content(s, i, n, seed)
        p = os.path.join(outdir, f'{prefix}_{i:02d}.jpg'); img.convert('RGB').save(p, quality=92); paths.append(p)
    return paths


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    for p in build(spec, sys.argv[2], sys.argv[3]): print(p)
