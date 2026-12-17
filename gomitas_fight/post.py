#!/usr/bin/env python3
"""Post-produccion 2D: escalado a 1080x1920, estelas, lineas de velocidad,
destellos, 'impact frames' estilo anime, bloom, aberracion cromatica,
viñeta, onomatopeyas y textos (ROUND 1 / FIGHT! / K.O.).

Uso: python3 post.py frames_dir out_dir
"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

SRC, DST = sys.argv[1], sys.argv[2]
os.makedirs(DST, exist_ok=True)
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'assets', 'LuckiestGuy-Regular.ttf')
post = json.load(open(os.path.join(SRC, 'post.json')))
FR = post['frames']
NF = len(FR)
EV = post['events']
fC1, fC2, fC3, fCR, fHAT = EV['f_C1'], EV['f_C2'], EV['f_C3'], EV['f_CRASH'], EV['f_HAT']


def fo(s):
    for fr in FR:
        if fr['s'] >= s - 1e-6:
            return fr['f']
    return NF - 1


def load(f):
    im = Image.open(os.path.join(SRC, '%04d.png' % f)).convert('RGB')
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


def to_px(uv):
    return (uv[0] * W, uv[1] * H)


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ capas
def speed_lines(center, strength, seed, inner=0.33, color=(255, 255, 255)):
    rnd = random.Random(seed)
    lay = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(lay)
    cx, cy = center
    R = math.hypot(W, H)
    n = int(70 * strength) + 10
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = R * rnd.uniform(inner, inner + 0.22)
        w = rnd.uniform(2.0, 9.0)
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa, ca
        p_in = (cx + ca * r0, cy + sa * r0)
        p1 = (cx + ca * R + px * w, cy + sa * R + py * w)
        p2 = (cx + ca * R - px * w, cy + sa * R - py * w)
        d.polygon([p_in, p1, p2], fill=int(rnd.uniform(120, 230) * min(1.0, strength)))
    lay = lay.filter(ImageFilter.GaussianBlur(1.2))
    a = np.asarray(lay).astype(np.float32)[..., None] / 255.0
    return a, np.array(color, np.float32) / 255.0


def bloom(img, amount=0.35, thr=0.72):
    lum = img.max(axis=2, keepdims=True)
    m = np.clip((lum - thr) / (1 - thr), 0, 1)
    b = (img * m * 255).astype(np.uint8)
    small = Image.fromarray(b).resize((W // 4, H // 4), Image.BILINEAR)
    b1 = np.asarray(small.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    b2 = np.asarray(small.filter(ImageFilter.GaussianBlur(22)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    return img + amount * (0.6 * b1 + 0.8 * b2)


def chroma(img, k):
    if k <= 0.0005:
        return img
    out = img.copy()
    for ch, sc in ((0, 1 + 2 * k), (1, 1 + k)):
        pil = Image.fromarray((img[..., ch] * 255).clip(0, 255).astype(np.uint8))
        nw, nh = int(W * sc), int(H * sc)
        pil = pil.resize((nw, nh), Image.BILINEAR)
        l, t = (nw - W) // 2, (nh - H) // 2
        if sc >= 1:
            pil = pil.crop((l, t, l + W, t + H))
        else:
            canvas = Image.new('L', (W, H))
            canvas.paste(pil, (-l, -t))
            pil = canvas
        out[..., ch] = np.asarray(pil).astype(np.float32) / 255
    return out


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rr = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
VIGNETTE = (1 - 0.42 * np.clip(rr - 0.35, 0, 1) ** 1.6)[..., None]


def grade(img):
    lum = img.mean(axis=2, keepdims=True)
    img = lum + (img - lum) * 1.12
    img = (img - 0.5) * 1.06 + 0.5
    return img


def text_layer(txt, size, center, rot=0.0, scale=1.0, fill_top=(255, 236, 80), fill_bot=(255, 120, 10),
               stroke=14, alpha=1.0, shadow=True):
    if scale <= 0.01 or alpha <= 0.01:
        return None
    size = int(size * scale)
    font = ImageFont.truetype(FONT, size)
    pad = stroke * 3 + 20
    bb = font.getbbox(txt, stroke_width=stroke)
    tw, th = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
    mask = Image.new('L', (tw, th), 0)
    ImageDraw.Draw(mask).text((pad - bb[0], pad - bb[1]), txt, font=font, fill=255)
    smask = Image.new('L', (tw, th), 0)
    ImageDraw.Draw(smask).text((pad - bb[0], pad - bb[1]), txt, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
    grad = Image.new('RGB', (tw, th))
    g = np.zeros((th, tw, 3), np.float32)
    tt = np.linspace(0, 1, th)[:, None]
    for c in range(3):
        g[..., c] = fill_top[c] * (1 - tt) + fill_bot[c] * tt
    grad = Image.fromarray(g.astype(np.uint8))
    lay = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
    if shadow:
        sh = smask.filter(ImageFilter.GaussianBlur(4))
        shl = Image.new('RGBA', (tw, th), (40, 0, 30, 0))
        shl.putalpha(sh.point(lambda v: int(v * 0.6)))
        lay.alpha_composite(shl, (8, 10))
    black = Image.new('RGBA', (tw, th), (12, 6, 12, 255))
    black.putalpha(smask)
    lay.alpha_composite(black)
    gl = grad.convert('RGBA')
    gl.putalpha(mask)
    lay.alpha_composite(gl)
    # brillo superior
    hl = Image.new('RGBA', (tw, th), (255, 255, 255, 0))
    hm = mask.copy()
    hmn = np.asarray(hm).astype(np.float32)
    hmn[int(th * 0.52):] = 0
    hl.putalpha(Image.fromarray((hmn * 0.28).astype(np.uint8)))
    lay.alpha_composite(hl)
    if rot:
        lay = lay.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = lay.getchannel('A').point(lambda v: int(v * alpha))
        lay.putalpha(a)
    x = int(center[0] - lay.size[0] / 2)
    y = int(center[1] - lay.size[1] / 2)
    return lay, (x, y)


def pop_scale(age, dur_in=4, overshoot=1.25):
    if age < 0:
        return 0.0
    if age < dur_in:
        t = age / dur_in
        return overshoot * smooth(t) if t < 0.7 else overshoot - (overshoot - 1) * smooth((t - 0.7) / 0.3)
    return 1.0


ONO = [  # (frame, texto, punto, rot, size, colores)
    (fC1, 'POW!', 'hit1', -12, 150, ((255, 255, 255), (255, 200, 40))),
    (fC2, 'BAM!', 'hit2', 10, 170, ((255, 250, 120), (255, 90, 20))),
    (fC3 + 4, 'BOOM!!', 'hit3', -8, 230, ((255, 255, 200), (255, 60, 10))),
    (fCR, 'CRASH!', 'Y_hip', 7, 150, ((255, 230, 160), (200, 90, 30))),
]

prev = []
ONLY = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
for f in range(NF):
    if ONLY is not None and f not in ONLY:
        continue
    fr = FR[f]
    s = fr['s']
    img = load(f)
    # --- estelas (afterimages) en el dash del super golpe (camara fija)
    raw = img
    if fr['shot'] == 'dash' and s >= 139 and len(prev) >= 3:
        img = img * 0.55 + prev[-1] * 0.24 + prev[-2] * 0.13 + prev[-3] * 0.08
    if fr['cut']:
        prev = []
    prev.append(raw)
    prev = prev[-4:]

    # --- lineas de velocidad
    sl = None
    pts = fr['pts']
    if 48 <= s < 56.5 and pts.get('O_hand'):
        sl = (to_px(pts['O_hand']), 0.6, 0.30)
    elif 67 <= s < 74.8 and pts.get('O_head'):
        sl = (to_px(pts['O_head']), 0.55, 0.30)
    elif 112 <= s < 138 and pts.get('O_head'):
        sl = (to_px(pts['O_head']), 0.35 + 0.6 * smooth((s - 112) / 24), 0.30)
    elif 138 <= s < 143 and pts.get('hit3'):
        sl = (to_px(pts['hit3']), 1.0, 0.24)
    elif 143 <= s < 150 and pts.get('hit3'):
        sl = (to_px(pts['hit3']), 1.0 - 0.6 * (s - 143) / 7, 0.26)
    if sl:
        a, col = speed_lines(sl[0], sl[1], f * 7 + 1, inner=sl[2])
        img = img * (1 - a * 0.85) + col * a * 0.85

    # --- efectos de impacto
    flash = 0.0
    ca = 0.0
    inv = 0
    if fC1 <= f < fC1 + 4:
        flash = [0.55, 0.3, 0.15, 0.05][f - fC1]
        ca = 0.012
    if fC2 <= f < fC2 + 5:
        flash = max(flash, [0.45, 0.3, 0.18, 0.08, 0.03][f - fC2])
        ca = 0.014
    if fC3 <= f < fC3 + 12:
        k = f - fC3
        if k in (0, 1):
            inv = k + 1
        flash = max(flash, [0, 0, 0.85, 0.55, 0.35, 0.22, 0.14, 0.09, 0.06, 0.04, 0.02, 0.01][k])
        ca = 0.02 * (1 - k / 12)
    if fCR <= f < fCR + 4:
        flash = max(flash, 0.25 * (1 - (f - fCR) / 4))
        ca = max(ca, 0.01)

    img = bloom(np.clip(img, 0, 1.5), 0.32 + (0.25 if 112 <= s < 143 else 0.0))
    img = grade(img)
    img = chroma(np.clip(img, 0, 1), ca)
    img = img * VIGNETTE
    if flash > 0:
        img = img * (1 - flash) + flash * np.array([1.0, 0.97, 0.9], np.float32)
    if inv:
        lum = img.mean(axis=2, keepdims=True)
        if inv == 1:
            bw = (lum < 0.42).astype(np.float32)          # invertido: siluetas blancas sobre negro
            img = np.repeat(bw, 3, axis=2) * np.array([1.0, 0.98, 0.95]) + (1 - bw) * np.array([0.03, 0.0, 0.03])
        else:
            bw = (lum > 0.45).astype(np.float32)
            img = bw * np.array([1.0, 0.85, 0.2]) + (1 - bw) * np.array([0.6, 0.02, 0.02])
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')

    # --- textos
    layers = []
    for (f0, txt, key, rot, size, cols) in ONO:
        age = f - f0
        if 0 <= age < 13 and pts.get(key):
            cx, cy = to_px(pts[key])
            cx = min(max(cx + 40, 330), W - 330)
            cy = min(max(cy - 260, 260), H - 500)
            sc = pop_scale(age, 3, 1.35) * (1 + 0.02 * age)
            al = 1.0 if age < 9 else 1 - (age - 9) / 4
            jit = (random.Random(f).uniform(-6, 6), random.Random(f + 99).uniform(-6, 6)) if age < 5 else (0, 0)
            layers.append(text_layer(txt, size, (cx + jit[0], cy + jit[1]), rot, sc, cols[0], cols[1], 12, al))
    if 2 <= f < 18:
        age = f - 2
        al = 1.0 if age < 12 else 1 - (age - 12) / 4
        layers.append(text_layer('ROUND 1', 130, (W / 2, H * 0.2), 0, pop_scale(age, 4, 1.2), (255, 255, 255),
                                 (190, 200, 255), 12, al))
    if 18 <= f < 30:
        age = f - 18
        al = 1.0 if age < 9 else 1 - (age - 9) / 3
        jit = random.Random(f).uniform(-8, 8) if age < 4 else 0
        layers.append(text_layer('FIGHT!', 210, (W / 2 + jit, H * 0.2), -4, pop_scale(age, 3, 1.4), (255, 245, 90),
                                 (255, 70, 10), 16, al))
    if f >= fCR + 3:
        age = f - (fCR + 3)
        jit = (random.Random(f).uniform(-7, 7), random.Random(f + 5).uniform(-7, 7)) if age < 6 else (0, 0)
        layers.append(text_layer('K.O.!', 300, (W / 2 + jit[0], H * 0.135 + jit[1]), -6, pop_scale(age, 4, 1.45),
                                 (255, 250, 110), (255, 40, 20), 20, 1.0))
    for L in layers:
        if L:
            out.paste(L[0], L[1], L[0])
    out.convert('RGB').save(os.path.join(DST, '%04d.png' % f))
    if f % 20 == 0:
        print('post', f, flush=True)
print('post listo')
