"""
Agua animada en 2D (skia) para dibujar sobre los fondos 3D: chorro, regadera, gotas, ondas, remolino.
Todas las funciones dibujan en coordenadas del lienzo actual (usar con Shot.draw(..., space="world")
y las marcas del fondo: s.mark("grifo")["x"/"y"]).

slow < 1  => cámara lenta.
"""
import math

import numpy as np
import skia

TURBIA = 0xFF29301A        # verde-café oscuro
TURBIA_CLARA = 0xFF5D6B3A


def _p(color, a=1.0):
    p = skia.Paint(AntiAlias=True)
    p.setColor(((int(255 * max(0, min(1, a))) << 24) | (color & 0xFFFFFF)))
    return p


def stream(c, x0, y0, length, width, t, slow=1.0, color=TURBIA, hi=TURBIA_CLARA, alpha=0.92, seed=0):
    """Chorro que cae de (x0, y0) hacia abajo."""
    tt = t * slow
    N = 40
    left, right = [], []
    for i in range(N + 1):
        u = i / N
        y = y0 + u * length
        w = width * (1 - 0.25 * u) * (1 + 0.12 * math.sin(u * 23 - tt * 14 + seed))
        cx = x0 + math.sin(u * 9 - tt * 6 + seed) * width * 0.12 * u
        left.append((cx - w / 2, y))
        right.append((cx + w / 2, y))
    path = skia.Path()
    path.moveTo(*left[0])
    for q in left[1:]:
        path.lineTo(*q)
    for q in reversed(right):
        path.lineTo(*q)
    path.close()
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear(
        [(x0 - width / 2, 0), (x0 + width / 2, 0)],
        [(int(255 * alpha) << 24) | (color & 0xFFFFFF), (int(255 * alpha) << 24) | (hi & 0xFFFFFF),
         (int(255 * alpha) << 24) | (color & 0xFFFFFF)], [0.0, 0.35, 1.0]))
    c.drawPath(path, p)
    # brillos que bajan por el chorro
    rnd = np.random.default_rng(seed + 7)
    for k in range(10):
        ph = rnd.random()
        u = (ph + tt * (0.9 + 0.5 * rnd.random())) % 1.0
        y = y0 + u * length
        cx = x0 + math.sin(u * 9 - tt * 6 + seed) * width * 0.12 * u + (rnd.random() - 0.5) * width * 0.4
        g = _p(0xFFD8E6B8, 0.22 + 0.2 * rnd.random())
        g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2))
        c.drawOval(skia.Rect.MakeXYWH(cx - width * 0.06, y, width * 0.12, length * 0.06), g)
    # gotas que se desprenden abajo
    for k in range(6):
        ph = rnd.random()
        u = (ph + tt * 1.5) % 1.0
        dx = (rnd.random() - 0.5) * width * 2.2 * u
        y = y0 + length * (0.85 + 0.3 * u)
        r = width * (0.09 + 0.06 * rnd.random()) * (1 - u * 0.5)
        c.drawCircle(x0 + dx, y, r, _p(color, alpha * (1 - u)))


def splash(c, x, y, t, size, slow=1.0, color=TURBIA, seed=1):
    """Salpicadura/espuma donde pega el chorro."""
    tt = t * slow
    rnd = np.random.default_rng(seed)
    for k in range(14):
        ph = rnd.random()
        u = (ph + tt * 1.8) % 1.0
        ang = math.radians(-90 + (rnd.random() - 0.5) * 150)
        d = size * u * (0.6 + 0.6 * rnd.random())
        px = x + math.cos(ang) * d
        py = y + math.sin(ang) * d * 0.6 + (u ** 2) * size * 0.8
        c.drawCircle(px, py, size * 0.05 * (1 - u) + 1, _p(color, 0.8 * (1 - u)))
    ripples(c, x, y, tt, size * 1.3, size * 0.35, period=0.6, n=3, color=0xFF8F9A6E)


def shower(c, x0, y0, spread, length, t, n=46, slow=1.0, color=0xFF6E7650, seed=2, width=3.0):
    """Regadera: hilos de agua que salen de la cabeza en abanico."""
    tt = t * slow
    rnd = np.random.default_rng(seed)
    for k in range(n):
        a = math.radians((rnd.random() - 0.5) * spread)
        L = length * (0.7 + 0.3 * rnd.random())
        ex, ey = x0 + math.sin(a) * L, y0 + math.cos(a) * L
        # tramos que viajan (gotas alargadas)
        for j in range(4):
            u = (rnd.random() + tt * (1.6 + rnd.random())) % 1.0
            sx, sy = x0 + (ex - x0) * u, y0 + (ey - y0) * u
            dl = 0.07 + 0.05 * rnd.random()
            u2 = min(1.0, u + dl)
            tx, ty = x0 + (ex - x0) * u2, y0 + (ey - y0) * u2
            p = _p(color, 0.85 * (1 - u * 0.3))
            p.setStyle(skia.Paint.kStroke_Style)
            p.setStrokeWidth(width * (0.7 + 0.8 * u))
            p.setStrokeCap(skia.Paint.kRound_Cap)
            c.drawLine(sx, sy, tx, ty, p)


def drip(c, x, y, t, period=1.2, fall=300, size=10, slow=1.0, color=TURBIA, phase=0.0):
    """Gota que se forma y cae periódicamente."""
    u = ((t * slow + phase) % period) / period
    if u < 0.55:                       # se forma
        k = u / 0.55
        c.drawOval(skia.Rect.MakeXYWH(x - size * 0.6 * k, y, size * 1.2 * k, size * 1.6 * k), _p(color, 0.95))
    else:                              # cae
        k = (u - 0.55) / 0.45
        yy = y + size + (k ** 2) * fall
        c.drawOval(skia.Rect.MakeXYWH(x - size * 0.55, yy, size * 1.1, size * 1.7), _p(color, 0.95))
        hl = _p(0xFFDDE8C0, 0.5)
        c.drawCircle(x - size * 0.2, yy + size * 0.5, size * 0.18, hl)


def ripples(c, x, y, t, rx, ry, period=1.4, n=3, color=0xFF9AA67A, width=3.0):
    """Ondas concéntricas en una superficie de agua (vista en perspectiva: elipses)."""
    for k in range(n):
        u = ((t / period) + k / n) % 1.0
        p = _p(color, 0.55 * (1 - u))
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(width * (1 - u * 0.5))
        c.drawOval(skia.Rect.MakeXYWH(x - rx * u, y - ry * u, 2 * rx * u, 2 * ry * u), p)


def swirl(c, x, y, r, t, color=0xFF0E1208, hi=0xFF6F7B50, ry=0.55):
    """Remolino oscuro hacia el desagüe."""
    c.save()
    c.translate(x, y)
    c.scale(1, ry)
    g = skia.Paint(AntiAlias=True)
    g.setShader(skia.GradientShader.MakeRadial((0, 0), r, [0xF0050604, 0x80141A0C, 0x00000000], [0.0, 0.45, 1.0]))
    c.drawCircle(0, 0, r, g)
    for k in range(5):
        p = _p(hi, 0.35)
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(3)
        path = skia.Path()
        a0 = t * 2.6 + k * (2 * math.pi / 5)
        for i in range(40):
            u = i / 39
            a = a0 + u * 4.2
            rr = r * (1 - u) * 0.95
            px, py = math.cos(a) * rr, math.sin(a) * rr
            path.moveTo(px, py) if i == 0 else path.lineTo(px, py)
        c.drawPath(path, p)
    c.restore()


def murk(c, rect, t, color=TURBIA, alpha=0.5, seed=4):
    """Nubes de turbidez que se mueven dentro de un área (vaso, tina)."""
    x, y, w, h = rect
    rnd = np.random.default_rng(seed)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    for k in range(9):
        cx = x + w * ((rnd.random() + t * 0.05 * (rnd.random() - 0.5)) % 1)
        cy = y + h * ((rnd.random() + t * 0.03) % 1)
        p = _p(color if k % 3 else 0xFF4A3B22, alpha * (0.5 + 0.5 * rnd.random()))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, w * 0.12))
        c.drawCircle(cx, cy, w * (0.15 + 0.15 * rnd.random()), p)
    c.restore()


def sediment(c, rect, t, n=40, color=0xFF3B2F18, seed=5):
    """Partículas de sedimento flotando lentamente (agua sucia)."""
    x, y, w, h = rect
    rnd = np.random.default_rng(seed)
    for k in range(n):
        px0, py0, sp, ph, sz = rnd.random(5)
        px = x + w * px0 + math.sin(t * (0.6 + sp) + ph * 6) * w * 0.03
        py = y + h * ((py0 - t * 0.02 * (sp - 0.3)) % 1.0)
        p = _p(color if k % 4 else 0xFF6A5A33, 0.5 + 0.4 * sz)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.5))
        c.drawCircle(px, py, 2 + 5 * sz, p)


def rain_glass(c, rect, t, n=70, seed=11, color=0xFFB8C8E0):
    """Lluvia sobre un vidrio: gotas fijas + gotas que resbalan con estela."""
    x, y, w, h = rect
    rnd = np.random.default_rng(seed)
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    for k in range(n):
        px, py, sz, sp, ph = rnd.random(5)
        r = 2 + 5 * sz
        if sp < 0.35:                       # resbala
            yy = y + h * ((py + t * (0.08 + 0.25 * sp)) % 1.1) - h * 0.05
            xx = x + w * px + math.sin(t * 2 + ph * 6) * 2
            tr = _p(color, 0.18)
            tr.setStyle(skia.Paint.kStroke_Style)
            tr.setStrokeWidth(r * 0.8)
            c.drawLine(xx, yy - h * 0.12, xx, yy, tr)
        else:
            yy, xx = y + h * py, x + w * px
        g = _p(color, 0.35 + 0.3 * sz)
        c.drawOval(skia.Rect.MakeXYWH(xx - r, yy - r * 1.2, 2 * r, 2.4 * r), g)
        c.drawCircle(xx - r * 0.3, yy - r * 0.4, r * 0.35, _p(0xFFFFFFFF, 0.5))
    c.restore()
