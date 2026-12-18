#!/usr/bin/env python3
"""Post-produccion 2D generica, guiada por la lista 'fx' de post.json.

Cada episodio (ep02_montana.py, ...) escribe en post.json:
  frames: [{f, s, shot, cut, pts:{nombre: [u, v]}}]   (u, v en 0..1, v hacia abajo)
  fx:     lista de efectos:
    title      f0, f1, txt, size, y, rot, cols, pop     textos grandes (READY? / FIGHT! / K.O.!)
    flash      f, vals                                  destello blanco (un valor por frame)
    chroma     f, k, dur                                aberracion cromatica que decae
    invert     f, mode                                  'impact frame' anime (1 b/n, 2 rojo/amarillo, 3 azul/verde)
    speed      f0, f1, pt, strength, inner, ramp        lineas de velocidad hacia un punto
    afterimage f0, f1                                   estela de frames anteriores
    bloom      f0, f1, amt                              bloom extra
    ono        f, txt, pt, rot, size, cols              onomatopeyas (POW!, BOOM!)
    black      f0, f1, a0, a1, fade_from                pantalla negra (corte a negro / fundido)
    letterbox  f0, f1, h, fade                          franjas de cine arriba y abajo
    namecard   f0, f1, txt, sub, col, side, y           nombre del personaje estilo anime
    vs         f0, f1, left, right, colL, colR          pantalla de VS

Uso: python3 post_fx.py frames_dir out_dir [lista,de,frames | a-b]
"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, DST = sys.argv[1], sys.argv[2]
os.makedirs(DST, exist_ok=True)
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'assets', 'LuckiestGuy-Regular.ttf')
post = json.load(open(os.path.join(SRC, 'post.json')))
FR = post['frames']
NF = len(FR)
FX = post.get('fx', [])


def of(kind):
    return [e for e in FX if e['type'] == kind]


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
    # adaptativo: si gran parte del cuadro ya es muy brillante, menos bloom (evita que todo quede blanco)
    amount = amount / (1 + 14 * float(m.mean()))
    b = (np.clip(img * m, 0, 1) * 255).astype(np.uint8)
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
        pil = pil.crop((l, t, l + W, t + H))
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
    hl = Image.new('RGBA', (tw, th), (255, 255, 255, 0))
    hmn = np.asarray(mask).astype(np.float32)
    hmn[int(th * 0.52):] = 0
    hl.putalpha(Image.fromarray((hmn * 0.28).astype(np.uint8)))
    lay.alpha_composite(hl)
    if rot:
        lay = lay.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        lay.putalpha(lay.getchannel('A').point(lambda v: int(v * alpha)))
    x = int(center[0] - lay.size[0] / 2)
    y = int(center[1] - lay.size[1] / 2)
    return lay, (x, y)


def pop_scale(age, dur_in=4, overshoot=1.25):
    if age < 0:
        return 0.0
    if age < dur_in:
        t = age / dur_in
        return overshoot * smooth(t / 0.7) if t < 0.7 else overshoot - (overshoot - 1) * smooth((t - 0.7) / 0.3)
    return 1.0


def impact(img, mode):
    lum = img.mean(axis=2, keepdims=True)
    if mode == 1:      # siluetas blancas sobre negro
        bw = (lum < 0.42).astype(np.float32)
        return bw * np.array([1.0, 0.98, 0.95]) + (1 - bw) * np.array([0.03, 0.0, 0.03])
    if mode == 2:      # amarillo sobre rojo
        bw = (lum > 0.45).astype(np.float32)
        return bw * np.array([1.0, 0.85, 0.2]) + (1 - bw) * np.array([0.6, 0.02, 0.02])
    # mode 3: choque de poderes, mitad azul / mitad verde
    bw = (lum > 0.45).astype(np.float32)
    side = np.clip((xx[..., None] - W / 2) / 60 + 0.5, 0, 1)
    dark = (1 - side) * np.array([0.02, 0.1, 0.55]) + side * np.array([0.08, 0.45, 0.02])
    return bw * np.array([1.0, 1.0, 0.96]) + (1 - bw) * dark


def ono_pos(pt):
    cx, cy = to_px(pt)
    cx = min(max(cx + 40, 330), W - 330)
    cy = min(max(cy - 260, 260), H - 500)
    return cx, cy


TITLES, FLASH, CHROMA, INVERT = of('title'), of('flash'), of('chroma'), of('invert')
SPEED, AFTER, BLOOM, ONO = of('speed'), of('afterimage'), of('bloom'), of('ono')
BLACKS, LBOX, NAMES, VSS = of('black'), of('letterbox'), of('namecard'), of('vs')


def nc(L):
    # capa que puede salir del cuadro (animaciones de entrada)
    return (L[0], L[1], True) if L else None


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def black_alpha(f):
    a = 0.0
    for e in BLACKS:
        if e['f0'] <= f <= e['f1']:
            ff = e.get('fade_from', e['f0'])
            if f < ff:
                a = max(a, e.get('a0', 1.0))
            else:
                t = (f - ff) / max(1, e['f1'] + 1 - ff)
                a = max(a, e.get('a0', 1.0) + (e.get('a1', 0.0) - e.get('a0', 1.0)) * t)
    return a


def letterbox(out, f):
    for e in LBOX:
        if e['f0'] <= f < e['f1']:
            fd = e.get('fade', 8)
            k = min(1.0, (f - e['f0'] + 1) / fd, (e['f1'] - f) / fd)
            h = int(H * e['h'] * smooth(k))
            if h > 0:
                d = ImageDraw.Draw(out)
                d.rectangle((0, 0, W, h), fill=(0, 0, 0, 255))
                d.rectangle((0, H - h, W, H), fill=(0, 0, 0, 255))


def namecard(out, f, e):
    age, left = f - e['f0'], e['f1'] - f
    k_in = ease_out(age / 7)
    k_out = ease_out(left / 6)
    sgn = -1 if e.get('side', 'left') == 'left' else 1
    dx = sgn * W * 1.1 * (1 - k_in) - sgn * W * 1.1 * (1 - k_out)
    yc = H * e.get('y', 0.74)
    col = tuple(e['col'])
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sk = 90
    hh = 120
    poly = [(-200 + dx, yc - hh + sk / 2), (W + 200 + dx, yc - hh - sk / 2), (W + 200 + dx, yc + hh - sk / 2),
            (-200 + dx, yc + hh + sk / 2)]
    d.polygon(poly, fill=col + (215,))
    d.line([(-200 + dx, yc + hh + sk / 2 + 14), (W + 200 + dx, yc + hh - sk / 2 + 14)], fill=(255, 255, 255, 230), width=8)
    d.line([(-200 + dx * 1.3, yc - hh + sk / 2 - 14), (W + 200 + dx * 1.3, yc - hh - sk / 2 - 14)], fill=(255, 255, 255, 160), width=4)
    out.alpha_composite(lay)
    xt = W * (0.36 if sgn < 0 else 0.64) + dx * 0.7
    L = text_layer(e['txt'], 190, (xt, yc - 22), -5, 1.0, (255, 255, 255), tuple(min(255, c + 140) for c in col), 14)
    L2 = text_layer(e.get('sub', ''), 50, (xt + 40 * -sgn * 0, yc + 98), -5, 1.0, (255, 255, 255), (230, 230, 230), 8,
                    shadow=False) if e.get('sub') else None
    return [nc(L), nc(L2)]


def vs_screen(out, f, e):
    age, left = f - e['f0'], e['f1'] - f
    k = ease_out(age / 6)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sh = (1 - k) * W
    tilt = 260
    d.polygon([(-sh, 0), (W / 2 + tilt / 2 - sh, 0), (W / 2 - tilt / 2 - sh, H), (-sh, H)], fill=tuple(e['colL']) + (110,))
    d.polygon([(W / 2 + tilt / 2 + sh, 0), (W + sh, 0), (W + sh, H), (W / 2 - tilt / 2 + sh, H)], fill=tuple(e['colR']) + (110,))
    d.line([(W / 2 + tilt / 2, 0), (W / 2 - tilt / 2, H)], fill=(255, 255, 255, int(255 * k)), width=18)
    out.alpha_composite(lay)
    ls = []
    jit = random.Random(f).uniform(-10, 10) if age < 6 else 0
    ls.append(text_layer('VS', 360, (W / 2 + jit, H * 0.47), -8, pop_scale(age - 3, 4, 1.5), (255, 250, 150), (255, 60, 20), 20))
    ls.append(text_layer(e['left'], 150, (W * 0.3 - (1 - k) * W, H * 0.2), -6, 1.0, (255, 255, 255),
                         tuple(min(255, c + 140) for c in e['colL']), 14))
    ls.append(text_layer(e['right'], 150, (W * 0.7 + (1 - k) * W, H * 0.8), -6, 1.0, (255, 255, 255),
                         tuple(min(255, c + 140) for c in e['colR']), 14))
    return [nc(x) for x in ls]


ONLY = None
if len(sys.argv) > 3:
    if '-' in sys.argv[3] and ',' not in sys.argv[3]:
        a_, b_ = sys.argv[3].split('-')
        ONLY = list(range(int(a_), int(b_) + 1))
    else:
        ONLY = [int(x) for x in sys.argv[3].split(',')]
ONLY = set(ONLY) if ONLY is not None else None
prev = []
ono_anchor = {}
for f in range(NF):
    fr = FR[f]
    pts = fr['pts']
    if ONLY is not None and f not in ONLY:
        # la estela necesita los frames anteriores aunque no se exporten
        if any(e['f0'] <= f + 4 <= e['f1'] + 4 for e in AFTER) and os.path.exists(os.path.join(SRC, '%04d.png' % f)):
            if fr['cut']:
                prev = []
            prev = (prev + [load(f)])[-4:]
        continue
    ba = black_alpha(f)
    if ba >= 0.999 or not os.path.exists(os.path.join(SRC, '%04d.png' % f)):
        Image.new('RGB', (W, H), (0, 0, 0)).save(os.path.join(DST, '%04d.png' % f))
        prev = []
        continue
    img = load(f)
    raw = img
    if fr['cut']:
        prev = []
    # --- estelas
    if any(e['f0'] <= f <= e['f1'] for e in AFTER) and len(prev) >= 3:
        img = img * 0.55 + prev[-1] * 0.24 + prev[-2] * 0.13 + prev[-3] * 0.08
    prev = (prev + [raw])[-4:]

    # --- lineas de velocidad
    for e in SPEED:
        if e['f0'] <= f < e['f1'] and pts.get(e['pt']):
            st = e['strength']
            if e.get('ramp'):
                st = 0.3 + (st - 0.3) * smooth((f - e['f0']) / max(1, e['f1'] - e['f0']))
            a, col = speed_lines(to_px(pts[e['pt']]), st, f * 7 + 1, inner=e.get('inner', 0.3))
            img = img * (1 - a * 0.85) + col * a * 0.85
            break

    flash = 0.0
    for e in FLASH:
        k = f - e['f']
        if 0 <= k < len(e['vals']):
            flash = max(flash, e['vals'][k])
    ca = 0.0
    for e in CHROMA:
        k = f - e['f']
        if 0 <= k < e['dur']:
            ca = max(ca, e['k'] * (1 - k / e['dur']))
    inv = 0
    for e in INVERT:
        if e['f'] == f:
            inv = e['mode']
    extra = sum(e['amt'] for e in BLOOM if e['f0'] <= f < e['f1'])

    img = bloom(np.clip(img, 0, 1.5), 0.32 + extra)
    img = grade(img)
    img = chroma(np.clip(img, 0, 1), ca)
    img = img * VIGNETTE
    if flash > 0:
        img = img * (1 - flash) + flash * np.array([1.0, 0.97, 0.9], np.float32)
    if inv:
        img = impact(img, inv)
    if ba > 0:
        img = img * (1 - ba)
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    letterbox(out, f)

    # --- textos
    layers = []
    for e in NAMES:
        if e['f0'] <= f < e['f1']:
            layers += namecard(out, f, e)
    for e in VSS:
        if e['f0'] <= f < e['f1']:
            layers += vs_screen(out, f, e)
    for i, e in enumerate(ONO):
        age = f - e['f']
        if 0 <= age < 13:
            # el texto se queda donde aparecio (no sigue a la camara)
            if i not in ono_anchor:
                p = pts.get(e['pt'])
                ono_anchor[i] = ono_pos(p) if p else (W / 2, H * 0.35)
            cx, cy = ono_anchor[i]
            sc = pop_scale(age, 3, 1.35) * (1 + 0.02 * age)
            al = 1.0 if age < 9 else 1 - (age - 9) / 4
            jit = (random.Random(f).uniform(-6, 6), random.Random(f + 99).uniform(-6, 6)) if age < 5 else (0, 0)
            layers.append(text_layer(e['txt'], e['size'], (cx + jit[0], cy + jit[1]), e['rot'], sc,
                                     tuple(e['cols'][0]), tuple(e['cols'][1]), 12, al))
    for e in TITLES:
        if e['f0'] <= f < e['f1']:
            age = f - e['f0']
            left = e['f1'] - f
            last = e['f1'] >= NF
            al = 1.0 if (last or left > 3) else left / 4
            jit = (random.Random(f).uniform(-7, 7), random.Random(f + 5).uniform(-7, 7)) if age < 5 else (0, 0)
            layers.append(text_layer(e['txt'], e['size'], (W / 2 + jit[0], H * e['y'] + jit[1]), e['rot'],
                                     pop_scale(age, 4, e.get('pop', 1.3)), tuple(e['cols'][0]), tuple(e['cols'][1]),
                                     16 if e['size'] > 180 else 12, al))
    for L in layers:
        if L:
            lw, lh = L[0].size
            x, y = L[1]
            if len(L) < 3:     # que no se salga del cuadro
                x = min(max(x, 10), max(10, W - 10 - lw))
                y = min(max(y, 10), max(10, H - 10 - lh))
            out.paste(L[0], (x, y), L[0])
    out.convert('RGB').save(os.path.join(DST, '%04d.png' % f))
    if f % 20 == 0:
        print('post', f, flush=True)
print('post listo')
