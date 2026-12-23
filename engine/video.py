"""
Compositor de video vertical 9:16.

Uso típico (en el storyboard de un proyecto):

    from video import Video, Cam
    v = Video("projects/demo", audio="audio.mp3")
    v.cast("rita", color="coral", hat="gorra")
    s = v.shot(0.0, "calle_dia_medio", Cam(zoom=(1.0, 1.08)), transition="cut")
    r = s.actor("rita", mark="centro", facing=1)
    r.do(0.2, 2.0, "talk")
    s.sfx(0.1, "pop")
    v.render("final.mp4")

Los tiempos de .do()/.sfx()/.text() dentro de un plano son RELATIVOS al inicio del plano.
"""
import json
import math
import os
import subprocess
import sys
import time
import multiprocessing as mp

import numpy as np
import skia

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sfx as SFX                            # noqa: E402
import subtitles as SUBS                     # noqa: E402
from character import Character, INK, PALETTE, smooth, ease_out_back, paint_fill, paint_stroke  # noqa: E402
from props import draw_prop                  # noqa: E402

W, H = 1080, 1920
FONT_SUB = os.path.join(HERE, "assets", "fonts", "LilitaOne-Regular.ttf")
FONT_ANTON = os.path.join(HERE, "assets", "fonts", "Anton-Regular.ttf")
CHAR_PX = 590.0     # altura del personaje a escala 1 (px locales)

_TF = {}


def typeface(path=FONT_SUB):
    if path not in _TF:
        _TF[path] = skia.Typeface.MakeFromFile(path)
    return _TF[path]


def ease(kind, u):
    u = max(0.0, min(1.0, u))
    if kind == "linear":
        return u
    if kind == "out":
        return 1 - (1 - u) ** 3
    if kind == "in":
        return u ** 3
    return smooth(smooth(u)) if kind == "inout2" else u * u * (3 - 2 * u)


# ------------------------------------------------------------------ cámara
class Cam:
    """zoom: (inicio, fin) 1.0 = encuadre nominal; >1 acerca, <1 aleja (hasta ~0.85 con overscan)
    center: ((x0,y0),(x1,y1)) normalizado sobre el fondo, o None = centro
    rot: (grados inicio, fin)   shake: [(t0, t1, amplitud_px)]   punch: [(t, cantidad)]"""

    def __init__(self, zoom=(1.0, 1.0), center=None, rot=(0.0, 0.0), ease="inout", shake=None, punch=None,
                 follow=None):
        self.zoom = zoom if isinstance(zoom, (tuple, list)) else (zoom, zoom)
        if center is None:
            center = ((0.5, 0.5), (0.5, 0.5))
        elif isinstance(center[0], (int, float)):
            center = (tuple(center), tuple(center))
        self.center = center
        self.rot = rot if isinstance(rot, (tuple, list)) else (rot, rot)
        self.ease = ease
        self.shake = shake or []
        self.punch = punch or []
        self.follow = follow

    def at(self, u, t):
        e = ease(self.ease, u)
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * e
        cx = self.center[0][0] + (self.center[1][0] - self.center[0][0]) * e
        cy = self.center[0][1] + (self.center[1][1] - self.center[0][1]) * e
        r = self.rot[0] + (self.rot[1] - self.rot[0]) * e
        sx = sy = 0.0
        for (a, b, amp) in self.shake:
            if a <= t <= b:
                k = amp * (1 - (t - a) / max(1e-3, b - a)) ** 0.5
                sx += math.sin(t * 61.3) * k + math.sin(t * 37.1) * k * 0.5
                sy += math.cos(t * 53.7) * k
        for (pt, amt) in self.punch:
            if pt <= t <= pt + 0.45:
                z *= 1 + amt * math.exp(-(t - pt) * 9) * min(1, (t - pt) / 0.04)
        return z, cx, cy, r, sx, sy


# ------------------------------------------------------------------ plano
class Actor:
    def __init__(self, ch, size=1.0, mark=None):
        self.ch = ch
        self.size = size
        self.mark = mark


class Shot:
    def __init__(self, video, start, bg, cam, transition, grade, tint, ambient, fx=None, raw=False):
        self.v = video
        self.raw = raw          # metraje real: sin grade, sin fx, sin viñeta
        self.alt_bg = None      # (nombre_fondo_alterno, fn(tl) -> bool): p.ej. neón que parpadea
        self.start = start
        self.end = None
        self.bg = bg
        self.cam = cam or Cam()
        self.transition = transition
        self.grade = grade
        self.tint = tint
        self.ambient = ambient
        # efectos de terror: dark (0..1), linterna ((x,y,r) o fn(t)->(x,y,r)), flicker (0..1), grain (0..1),
        # vignette (0..1), red (0..1 tinte rojo)
        self.fx = fx or {}
        self.actors = []
        self.overlays = []      # (t0, t1, fn(canvas, t_local, u), space)
        self.events = []        # (t_local, sfx, vol)
        self._marks = None

    # --- utilidades de coordenadas
    @property
    def info(self):
        if self._marks is None:
            if isinstance(self.bg, ClipBG):
                self._marks = {"w": W, "h": H, "overscan": 1.0, "marks": {}}
            elif self.bg and isinstance(self.bg, str):
                p = self.v.bg_path(self.bg) + ".json"
                self._marks = json.load(open(p)) if os.path.exists(p) else {"w": W, "h": H, "overscan": 1.0, "marks": {}}
            else:
                self._marks = {"w": W, "h": H, "overscan": 1.0, "marks": {}}
        return self._marks

    def mark(self, name):
        return self.info["marks"][name]

    def pt(self, x, y):
        """Convierte coordenadas normalizadas (0..1) del fondo a píxeles del fondo."""
        return x * self.info["w"], y * self.info["h"]

    @property
    def dur(self):
        return self.end - self.start

    # --- contenido
    def actor(self, name, mark=None, x=None, y=None, size=1.0, facing=1, **kw):
        """Coloca a un personaje del reparto. mark: nombre de marca 3D; o x,y normalizados + size (escala)."""
        base = dict(self.v.cast_defs[name])
        base.update(kw)
        seed = base.pop("seed", hash(name) % 97)
        if mark is not None:
            m = self.mark(mark)
            px, py, sc = m["x"], m["y"], m["h"] / CHAR_PX * size
        else:
            px, py = self.pt(x if x is not None else 0.5, y if y is not None else 0.8)
            sc = size * self.info["h"] / H
        ch = Character(name, x=px, y=py, scale=sc, facing=facing, seed=seed, **base)
        ch.talk_env = lambda tl, s=self: self.v.voice_env(s.start + tl)
        self.actors.append(Actor(ch, size, mark))
        return ch

    def walk_to(self, ch, mark, t0, t1, kind="walk"):
        """Camina a una marca 3D (ajusta escala según profundidad)."""
        m = self.mark(mark)
        ch.do(t0, t1, kind, to=m["x"], y=m["y"])
        ch.do(t0, t1, "scale_to", to=m["h"] / CHAR_PX)
        return ch

    def sfx(self, t, name, vol=1.0):
        self.events.append((t, name, vol))
        return self

    def overlay(self, t0, t1, fn, space="screen"):
        self.overlays.append((t0, t1, fn, space))
        return self

    def text(self, t0, t1, txt, x=0.5, y=0.2, size=96, color=0xFFFFFFFF, stroke=INK, anim="pop", rot=0,
             box=None, space="screen", font=None, sfx="pop", colors=None, align="center", maxw=None,
             stroke_w=0.16, fade_in=0.15, fade_out=0.15):
        """colors: {"PALABRA": color} colorea palabras sueltas. anim: pop | slam | glitch | fade | type | none.
        maxw: ancho máximo (fracción de W) — reduce el tamaño si no cabe."""
        tf = typeface(font) if font else typeface()
        if colors or align != "center" or anim in ("slam", "glitch") or maxw:
            return self._rich_text(t0, t1, txt, x, y, size, color, stroke, anim, rot, box, space, tf, sfx,
                                   colors or {}, align, maxw, stroke_w, fade_in, fade_out)

        def fn(c, t, u, txt=txt):
            a = t - t0
            sc = ease_out_back(min(1, a / 0.25)) if anim == "pop" else 1.0
            alpha = min(1.0, a / max(1e-3, fade_in), (t1 - t) / max(1e-3, fade_out))
            if anim == "type":
                txt = txt[: max(0, int(len(txt) * min(1, a / max(0.3, (t1 - t0) * 0.5))))]
            f = skia.Font(tf, size)
            wdt = f.measureText(txt)
            px, py = (x * W, y * H) if space == "screen" else self.pt(x, y)
            c.save()
            c.translate(px, py)
            c.rotate(rot + (math.sin(a * 3) * 1.5 if anim == "pop" else 0))
            c.scale(sc, sc)
            if box:
                r = skia.Rect.MakeXYWH(-wdt / 2 - 30, -size * 0.95, wdt + 60, size * 1.3)
                c.drawRoundRect(r, 22, 22, paint_fill((int(255 * alpha) << 24) | (box & 0xFFFFFF)))
                c.drawRoundRect(r, 22, 22, paint_stroke((int(255 * alpha) << 24) | (INK & 0xFFFFFF), 8))
            blob = skia.TextBlob.MakeFromString(txt, f)
            if stroke is not None:
                c.drawTextBlob(blob, -wdt / 2, size * 0.32, paint_stroke((int(255 * alpha) << 24) | (stroke & 0xFFFFFF), size * 0.16))
            c.drawTextBlob(blob, -wdt / 2, size * 0.32, paint_fill((int(255 * alpha) << 24) | (color & 0xFFFFFF)))
            c.restore()
        if sfx:
            self.sfx(t0, sfx, 0.6)
        return self.overlay(t0, t1, fn, space)

    def _rich_text(self, t0, t1, txt, x, y, size, color, stroke, anim, rot, box, space, tf, sfx, colors, align,
                   maxw, stroke_w, fade_in, fade_out):
        import re as _re

        def fn(c, t, u):
            a = t - t0
            alpha = max(0.0, min(1.0, a / max(1e-3, fade_in) if fade_in else 1.0, (t1 - t) / max(1e-3, fade_out)))
            sc = 1.0
            jx = jy = 0.0
            if anim == "pop":
                sc = ease_out_back(min(1, a / 0.25))
            elif anim == "slam":
                k = min(1.0, a / 0.12)
                sc = 1.0 + (1 - ease("out", k)) * 0.7
                if a < 0.3:
                    jx, jy = math.sin(a * 90) * 10 * (1 - a / 0.3), math.cos(a * 77) * 8 * (1 - a / 0.3)
            elif anim == "glitch":
                r = np.random.default_rng(int(t * 30) + 11)
                if r.random() < 0.35:
                    jx, jy = (r.random() - 0.5) * 26, (r.random() - 0.5) * 10
            f = skia.Font(tf, size)
            words = txt.split(" ")
            widths = [f.measureText(w_ + " ") for w_ in words]
            tot = sum(widths) - f.measureText(" ")
            if maxw and tot > maxw * W:
                f = skia.Font(tf, size * maxw * W / tot)
                widths = [f.measureText(w_ + " ") for w_ in words]
                tot = sum(widths) - f.measureText(" ")
            fs = f.getSize()
            px, py = (x * W, y * H) if space == "screen" else self.pt(x, y)
            c.save()
            c.translate(px + jx, py + jy)
            c.rotate(rot)
            c.scale(sc, sc)
            x0 = -tot / 2 if align == "center" else (0 if align == "left" else -tot)
            if box:
                r_ = skia.Rect.MakeXYWH(x0 - fs * 0.25, -fs * 0.85, tot + fs * 0.5, fs * 1.15)
                c.drawRect(r_, paint_fill((int(255 * alpha * ((box >> 24) & 255) / 255) << 24) | (box & 0xFFFFFF)))
            A = int(255 * alpha) << 24
            if anim == "glitch":
                for off, col in ((-5, 0xFF0040), (5, 0x00E5FF)):
                    xx = x0
                    for w_, ww in zip(words, widths):
                        c.drawString(w_, xx + off, fs * 0.32, f, paint_fill((int(140 * alpha) << 24) | col))
                        xx += ww
            xx = x0
            for w_, ww in zip(words, widths):
                key = _re.sub(r"[^\wÁÉÍÓÚÑÜáéíóúñü¿?¡!-]", "", w_)
                col = colors.get(key, colors.get(key.strip("¿?¡!.,"), color))
                if stroke is not None:
                    sp = paint_stroke(A | (stroke & 0xFFFFFF), fs * stroke_w)
                    sp.setStrokeJoin(skia.Paint.kRound_Join)
                    c.drawString(w_, xx, fs * 0.32, f, sp)
                c.drawString(w_, xx, fs * 0.32, f, paint_fill(A | (col & 0xFFFFFF)))
                xx += ww
            c.restore()
        if sfx:
            self.sfx(t0, sfx, 0.6)
        return self.overlay(t0, t1, fn, space)

    def prop(self, t0, t1, name, x=0.5, y=0.5, scale=1.0, anim="pop", space="world", rot=0, sfx="pop"):
        """Objeto 2D grande (bolsa de dinero, pepita, etc.). x,y normalizados del fondo (world) o pantalla."""
        def fn(c, t, u):
            a = t - t0
            px, py = (x * W, y * H) if space == "screen" else self.pt(x, y)
            sc = scale * (self.info["h"] / H if space == "world" else 1)
            if anim == "pop":
                sc *= ease_out_back(min(1, a / 0.3))
            elif anim == "drop":
                k = min(1, a / 0.4)
                py -= (1 - ease("in", k)) * 900
            elif anim == "float":
                py += math.sin(a * 2.5) * 12
            c.save()
            c.translate(px, py)
            c.rotate(rot + (math.sin(a * 2) * 4 if anim == "float" else 0))
            draw_prop(c, name, t, scale=sc)
            c.restore()
        if sfx:
            self.sfx(t0, sfx, 0.5)
        return self.overlay(t0, t1, fn, space)

    def particles(self, t0, t1, kind="sparkle", n=40, space="screen", area=(0, 0, 1, 1), seed=3):
        """kind: sparkle, money, confetti, dust, rain, coins, smoke"""
        rnd = np.random.default_rng(seed)
        P = rnd.random((n, 6))

        def fn(c, t, u):
            a = t - t0
            ax, ay, aw, ah = area
            for i in range(n):
                px0, py0, sp, ph, sz, rr = P[i]
                if kind in ("money", "confetti", "coins", "rain"):
                    fall = (a * (300 + 500 * sp) * (3 if kind == "rain" else 1) + py0 * H) % (H * ah + 200) - 100
                    x = (ax + px0 * aw) * W + math.sin(a * 2 + ph * 6) * 40
                    y = ay * H + fall
                elif kind == "smoke":
                    x = (ax + px0 * aw) * W + math.sin(a + ph * 6) * 30
                    y = (ay + ah) * H - ((a * (60 + 80 * sp) + py0 * 300) % (ah * H))
                else:
                    x = (ax + px0 * aw) * W
                    y = (ay + py0 * ah) * H - a * 20 * sp
                c.save()
                c.translate(x, y)
                c.rotate(a * 200 * (rr - 0.5) + ph * 360)
                if kind == "money":
                    r = skia.Rect.MakeXYWH(-36, -18, 72, 36)
                    c.drawRoundRect(r, 4, 4, paint_fill(0xFF7BC96F))
                    c.drawRoundRect(r, 4, 4, paint_stroke(0xFF2F5E28, 4))
                    c.drawCircle(0, 0, 9, paint_stroke(0xFF2F5E28, 3))
                elif kind == "coins":
                    c.scale(1, 0.4 + 0.6 * abs(math.sin(a * 6 + ph * 5)))
                    c.drawCircle(0, 0, 22, paint_fill(0xFFFFC23A))
                    c.drawCircle(0, 0, 22, paint_stroke(INK, 4))
                elif kind == "confetti":
                    col = [0xFFFF6B57, 0xFF35D49A, 0xFF9C7BFF, 0xFFFFC23A, 0xFF4FB3FF][i % 5]
                    c.drawRect(skia.Rect.MakeXYWH(-8, -14, 16, 28), paint_fill(col))
                elif kind == "rain":
                    c.rotate(-(a * 200 * (rr - 0.5) + ph * 360) + 10)
                    c.drawLine(0, 0, 0, 50, paint_stroke(0x99BFD9FF, 3))
                elif kind == "smoke":
                    al = int(110 * (1 - ((a * 0.4 + py0) % 1)))
                    p = paint_fill((al << 24) | 0xC8C8C8)
                    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 20))
                    c.drawCircle(0, 0, 50 + 60 * sz, p)
                elif kind == "dust":
                    p = paint_fill(0x66FFF3D6)
                    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2))
                    c.drawCircle(0, 0, 2 + 3 * sz, p)
                else:  # sparkle
                    k = 0.5 + 0.5 * math.sin(a * 8 + ph * 12)
                    c.scale(0.3 + 0.9 * k * sz, 0.3 + 0.9 * k * sz)
                    pth = skia.Path()
                    pth.moveTo(0, -24); pth.quadTo(0, 0, 24, 0); pth.quadTo(0, 0, 0, 24); pth.quadTo(0, 0, -24, 0)
                    pth.quadTo(0, 0, 0, -24)
                    c.drawPath(pth, paint_fill(0xEEFFF1A6))
                c.restore()
        return self.overlay(t0, t1, fn, space)

    def draw(self, t0, t1, fn, space="world"):
        """Dibujo libre: fn(canvas, t_local, u)."""
        return self.overlay(t0, t1, fn, space)


# ------------------------------------------------------------------ metraje real
class ClipBG:
    """Fondo de video real pre-compuesto a 1080x1920 (cuadros JPG en <proyecto>/.clips/<key>/)."""

    def __init__(self, folder, n, freeze=False, offset=0):
        self.folder, self.n, self.freeze, self.offset = folder, n, freeze, offset
        self._cache = (None, None)

    def frame(self, i):
        i = self.n - 1 if self.freeze else max(0, min(self.n - 1, i + self.offset))
        if self._cache[0] != i:
            self._cache = (i, skia.Image.open(os.path.join(self.folder, f"f{i + 1:04d}.jpg")))
        return self._cache[1]


# ------------------------------------------------------------------ video
_CURRENT = None


def _worker(args):
    """Se ejecuta en procesos hijos (fork): hereda el video en memoria."""
    return _CURRENT._render_range(args)


class Video:
    def __init__(self, project_dir, audio=None, duration=None, fps=30, lang=None, subtitles=True,
                 bg_dir="bg", sub_style=None, tail=0.0):
        self.dir = os.path.abspath(project_dir)
        self.fps = fps
        self.audio = os.path.join(self.dir, audio) if audio else None
        self.cast_defs = {}
        self.shots = []
        self.subtitles = subtitles
        self.bg_dir = os.path.join(self.dir, bg_dir)
        self.sub_style = dict(size=66, y=0.75, color=0xFFFFFFFF, highlight=None, max_words=3, max_chars=18,
                              font=None, x=0.5, maxw=0.86, upper=False, stroke=0.2, shadow=True)
        self.sub_style.update(sub_style or {})
        self.global_events = []
        self.default_fx = None
        self.music_beds = []
        if self.audio:
            self.duration = SFX.duration(self.audio) + tail
            self.voice = SFX.load_audio(self.audio)
            self.env = SFX.envelope(self.voice, fps)
            if subtitles:
                self.words = SUBS.transcribe(self.audio, lang)["words"]
            else:
                self.words = []
        else:
            self.duration = duration
            self.voice = np.zeros(int(SFX.SR * duration))
            self.env = np.zeros(int(duration * fps) + 1)
            self.words = []
        self._imgs = {}

    # --- audio / texto
    def voice_env(self, t):
        i = int(t * self.fps)
        return float(self.env[i]) if 0 <= i < len(self.env) else 0.0

    def at(self, phrase, after=0.0):
        """Segundo en que se dice una frase (para sincronizar planos con la narración)."""
        return SUBS.find(self.words, phrase, after)

    def cast(self, name, **kw):
        self.cast_defs[name] = kw

    def bg_path(self, name):
        return os.path.join(self.bg_dir, name)

    def shot(self, start, bg=None, cam=None, transition="cut", grade=None, tint=None, ambient=None, fx=None, raw=False):
        s = Shot(self, start, bg, cam, transition, grade or {}, tint, ambient,
                 (fx if fx is not None else ({} if raw else self.default_fx)), raw=raw)
        self.shots.append(s)
        return s

    def music(self, t0, t1, name, vol=1.0):
        """Cama musical que se agacha bajo la voz (ver SFX.mix duck)."""
        self.music_beds.append((t0, t1, name, vol))

    def clip(self, src, t0, t1, key="clip", inset=0.86, contrast=1.15, pos=(0.04, 0.035), blur=40):
        """Prepara un tramo de video real: escalado a 9:16 sobre fondo desenfocado y un poco más de contraste.
        Devuelve (ClipBG normal, ClipBG congelado en el último cuadro)."""
        src = src if os.path.isabs(src) else os.path.join(self.dir, src)
        folder = os.path.join(self.dir, ".clips", key)
        stamp = os.path.join(folder, "params.json")
        params = dict(src=src, t0=t0, t1=t1, inset=inset, contrast=contrast, pos=pos, blur=blur, fps=self.fps)
        if not (os.path.exists(stamp) and json.load(open(stamp)) == params):
            os.makedirs(folder, exist_ok=True)
            for f in os.listdir(folder):
                os.remove(os.path.join(folder, f))
            iw, ih = int(W * inset) // 2 * 2, int(H * inset) // 2 * 2
            ox, oy = int(W * pos[0]), int(H * pos[1])
            fc = (f"[0:v]fps={self.fps},split[a][b];"
                  f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur={blur}:2,"
                  f"eq=brightness=-0.12:saturation=0.7[bg];"
                  f"[b]scale={iw}:{ih}:force_original_aspect_ratio=decrease,eq=contrast={contrast}[fg];"
                  f"[bg][fg]overlay=x={ox}+({iw}-overlay_w)/2:y={oy}+({ih}-overlay_h)/2")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(t1 - t0), "-i", src,
                            "-filter_complex", fc, "-q:v", "2", os.path.join(folder, "f%04d.jpg")], check=True)
            json.dump(params, open(stamp, "w"))
        n = len([f for f in os.listdir(folder) if f.endswith(".jpg")])
        return ClipBG(folder, n), ClipBG(folder, n, freeze=True)

    def write_srt(self, path):
        """Exporta los subtítulos (mismos grupos que se ven en el video) a .srt."""
        self._finalize()

        def ts(x):
            ms = int(round(x * 1000))
            return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
        path = path if os.path.isabs(path) else os.path.join(self.dir, path)
        with open(path, "w", encoding="utf-8") as f:
            for i, ch in enumerate(self.sub_chunks, 1):
                f.write(f"{i}\n{ts(ch['start'])} --> {ts(ch['end'])}\n{ch['text']}\n\n")
        return path

    def sfx(self, t, name, vol=1.0):
        self.global_events.append((t, name, vol))

    # --- preparación
    def _finalize(self):
        self.shots.sort(key=lambda s: s.start)
        self.shots[0].start = 0.0
        for a, b in zip(self.shots, self.shots[1:]):
            a.end = b.start
        self.shots[-1].end = self.duration
        self.sub_chunks = SUBS.chunks(self.words, self.sub_style["max_words"], self.sub_style["max_chars"]) \
            if self.subtitles else []

    def _img(self, name):
        if name not in self._imgs:
            p = self.bg_path(name) + ".png"
            self._imgs[name] = skia.Image.open(p) if os.path.exists(p) else None
            fg = self.bg_path(name) + "_fg.png"
            self._imgs[name + "#fg"] = skia.Image.open(fg) if os.path.exists(fg) else None
        return self._imgs[name], self._imgs[name + "#fg"]

    # --- dibujo de un cuadro
    def _grade_filter(self, g):
        sat = g.get("sat", 1.2)
        con = g.get("contrast", 1.06)
        bri = g.get("bright", 0.0)
        warm = g.get("warm", 0.02)
        lr, lg, lb = 0.2126, 0.7152, 0.0722
        s = sat
        m = np.array([
            [lr * (1 - s) + s, lg * (1 - s), lb * (1 - s)],
            [lr * (1 - s), lg * (1 - s) + s, lb * (1 - s)],
            [lr * (1 - s), lg * (1 - s), lb * (1 - s) + s]])
        m = m * con
        off = (0.5 - 0.5 * con) + bri
        rows = []
        for i, w in enumerate((1 + warm, 1.0, 1 - warm)):
            rows += [*(m[i] * w), 0, off]
        rows += [0, 0, 0, 1, 0]
        return skia.ColorFilters.Matrix(rows)

    def _draw_shot(self, c, s, tl, extra_dx=0.0, extra_zoom=1.0):
        info = s.info
        bw, bh, ov = info["w"], info["h"], info.get("overscan", 1.0)
        z, cx, cy, r, sx, sy = s.cam.at(tl / max(1e-3, s.dur), tl)
        z *= extra_zoom
        k = W / (bw / ov / z)
        c.save()
        c.translate(W / 2 + sx + extra_dx, H / 2 + sy)
        c.rotate(r)
        c.scale(k, k)
        c.translate(-cx * bw, -cy * bh)
        img, fg = (self._img(s.bg) if isinstance(s.bg, str) else (None, None))
        if isinstance(s.bg, ClipBG):
            img = s.bg.frame(int(round(tl * self.fps)))
        elif s.alt_bg and s.alt_bg[1](tl):
            img = self._img(s.alt_bg[0])[0] or img
        gp = skia.Paint(AntiAlias=True)
        if not s.raw:
            gp.setColorFilter(self._grade_filter(s.grade))
        if img is not None:
            c.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), gp)
        elif isinstance(s.bg, (int,)) or s.bg is None:
            col = s.bg if isinstance(s.bg, int) else 0xFF2A2638
            c.drawRect(skia.Rect.MakeXYWH(-bw, -bh, 3 * bw, 3 * bh), paint_fill(col))
        elif callable(s.bg):
            s.bg(c, tl)
        # overlays en espacio "world" detrás de personajes (layer='back')
        for (t0, t1, fn, space) in s.overlays:
            if space == "world_back" and t0 <= tl <= t1:
                fn(c, tl, (tl - t0) / max(1e-3, t1 - t0))
        # personajes por profundidad
        tint = s.tint
        for a in sorted(s.actors, key=lambda a: a.ch.state(tl)["y"]):
            if tint:
                lp = skia.Paint()
                lp.setColorFilter(skia.ColorFilters.Lerp(tint[1], skia.ColorFilters.Matrix(
                    [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0]),
                    skia.ColorFilters.Blend(tint[0], skia.BlendMode.kModulate)))
                c.saveLayer(None, lp)
                a.ch.draw(c, tl)
                c.restore()
            else:
                a.ch.draw(c, tl)
        for (t0, t1, fn, space) in s.overlays:
            if space == "world" and t0 <= tl <= t1:
                fn(c, tl, (tl - t0) / max(1e-3, t1 - t0))
        if fg is not None:
            c.drawImage(fg, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), gp)
        c.restore()
        for (t0, t1, fn, space) in s.overlays:
            if space == "screen" and t0 <= tl <= t1:
                fn(c, tl, (tl - t0) / max(1e-3, t1 - t0))

    def _shot_index(self, t):
        for i, s in enumerate(self.shots):
            if s.start <= t < s.end:
                return i
        return len(self.shots) - 1

    def render_frame(self, t, surface):
        c = surface.getCanvas()
        c.clear(0xFF000000)
        i = self._shot_index(t)
        s = self.shots[i]
        tl = t - s.start
        TW = 0.13   # medio-tiempo de transición
        nxt = self.shots[i + 1] if i + 1 < len(self.shots) else None
        blur = 0.0
        dx, zz = 0.0, 1.0
        flash = 0.0
        fade = 0.0
        # salida hacia el siguiente plano
        if nxt is not None and s.end - t < TW:
            u = 1 - (s.end - t) / TW
            if nxt.transition == "whip":
                dx, blur = -ease("in", u) * W * 0.9, 40 * u
            elif nxt.transition == "zoom":
                zz, blur = 1 + 0.35 * ease("in", u), 8 * u
            elif nxt.transition == "fade":
                fade = u
        # entrada de este plano
        if i > 0 and tl < TW:
            u = 1 - tl / TW
            if s.transition == "whip":
                dx, blur = ease("in", u) * W * 0.9, 40 * u
            elif s.transition == "zoom":
                zz, blur = 1 - 0.25 * ease("in", u), 8 * u
            elif s.transition == "flash":
                flash = u
            elif s.transition == "fade":
                fade = u
        if s.transition == "flash" and i > 0 and tl < 0.3:
            flash = 1 - tl / 0.3
        # REGLA "CERO PANTALLAS NEGRAS": si el plano se desplaza (whip) o se encoge (zoom), el hueco que deja se
        # rellena con el plano vecino (el que sale o el que entra), nunca con el fondo negro del lienzo.
        under = None
        if abs(dx) > 0.5 or zz < 0.999:
            entrando = i > 0 and tl < TW
            nb = self.shots[i - 1] if entrando else nxt
            if nb is not None:
                ntl = min(max(0.0, t - nb.start), max(0.0, nb.end - nb.start - 1.0 / self.fps))
                ndx = (dx - W if dx > 0 else dx + W) if abs(dx) > 0.5 else 0.0
                under = (nb, ntl, ndx)
        if under is not None:
            nb, ntl, ndx = under
            tmpu = skia.Surface(W, H)
            tmpu.getCanvas().clear(0xFF000000)
            self._draw_shot(tmpu.getCanvas(), nb, ntl, ndx, 1.0)
            pu = skia.Paint()
            if blur > 0.5:
                pu.setImageFilter(skia.ImageFilters.Blur(blur, 0.1 if dx else blur))
            c.drawImage(tmpu.makeImageSnapshot(), 0, 0, skia.SamplingOptions(), pu)
        if blur > 0.5:
            tmp = skia.Surface(W, H)
            tmp.getCanvas().clear(0x00000000)
            self._draw_shot(tmp.getCanvas(), s, tl, dx, zz)
            p = skia.Paint()
            p.setImageFilter(skia.ImageFilters.Blur(blur if (s.transition == "whip" or (nxt and nxt.transition == "whip")) else blur, 0.1 if dx else blur))
            c.drawImage(tmp.makeImageSnapshot(), 0, 0, skia.SamplingOptions(), p)
        else:
            self._draw_shot(c, s, tl, dx, zz)
        self._apply_fx(c, s, tl, t)
        for (t0, t1, fn, space) in s.overlays:          # textos por encima de la oscuridad/linterna
            if space == "top" and t0 <= tl <= t1:
                fn(c, tl, (tl - t0) / max(1e-3, t1 - t0))
        # viñeta
        if not s.raw:
            c.drawRect(skia.Rect.MakeWH(W, H), self._vignette)
        # glitch: transición de entrada/salida y efecto del plano
        gk = 0.0
        gfx = s.fx.get("glitch") if s.fx else None
        if gfx is not None:
            gk = gfx(tl) if callable(gfx) else gfx
        if s.transition == "glitch" and i > 0 and tl < 0.3:
            gk = max(gk, 1 - tl / 0.3)
        if nxt is not None and nxt.transition == "glitch" and s.end - t < 0.12:
            gk = max(gk, 1 - (s.end - t) / 0.12)
        if gk > 0.02:
            self._glitch(surface, gk, int(t * self.fps))
        wp = s.fx.get("warp") if s.fx else None
        if wp:
            self._warp(surface, wp(tl) if callable(wp) else wp, t)
        if flash > 0:
            c.drawRect(skia.Rect.MakeWH(W, H), paint_fill((int(255 * min(1, flash) * 0.9) << 24) | 0xFFFFFF))
        if fade > 0:
            # REGLA "CERO PANTALLAS NEGRAS": "fade" es un fundido cruzado entre las dos escenas (nunca pasa por negro).
            nb = (self.shots[i - 1] if i > 0 and tl < TW else nxt)
            if nb is not None:
                ntl = min(max(0.0, t - nb.start), max(0.0, nb.end - nb.start - 1.0 / self.fps))
                tmp = skia.Surface(W, H)
                tc = tmp.getCanvas()
                tc.clear(0xFF000000)
                self._draw_shot(tc, nb, ntl, 0.0, 1.0)
                self._apply_fx(tc, nb, ntl, t)
                if not nb.raw:
                    tc.drawRect(skia.Rect.MakeWH(W, H), self._vignette)
                p = skia.Paint()
                p.setAlphaf(0.5 * min(1.0, fade))
                c.drawImage(tmp.makeImageSnapshot(), 0, 0, skia.SamplingOptions(), p)
        self._draw_subs(c, t)

    def _glitch(self, surface, k, seed):
        """Glitch fuerte: separación RGB, franjas desplazadas, bloques y líneas."""
        r = np.random.default_rng(seed * 31 + 7)
        img = surface.makeImageSnapshot()
        c = surface.getCanvas()
        c.save()
        c.clear(0xFF000000)
        d = 6 + 30 * k
        only = lambda m: skia.ColorFilters.Matrix(m)
        pr = skia.Paint(); pr.setColorFilter(only([1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0]))
        pgb = skia.Paint(); pgb.setColorFilter(only([0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0]))
        pgb.setBlendMode(skia.BlendMode.kPlus)
        c.drawImage(img, -d, 0, skia.SamplingOptions(), pr)
        c.drawImage(img, d * 0.6, 0, skia.SamplingOptions(), pgb)
        snap = surface.makeImageSnapshot()
        for _ in range(int(4 + 14 * k)):
            y0 = r.integers(0, H)
            hh = int(r.integers(8, 40 + int(160 * k)))
            dx = (r.random() - 0.5) * 260 * k
            src = skia.Rect.MakeXYWH(0, y0, W, hh)
            dst = skia.Rect.MakeXYWH(dx, y0, W, hh)
            c.drawImageRect(snap, src, dst, skia.SamplingOptions())
        for _ in range(int(2 + 8 * k)):
            col = [0xFF00FF66, 0xFFFF1744, 0xFFFFFFFF, 0xFF101010][r.integers(0, 4)]
            p = paint_fill(col)
            p.setAlphaf(float(0.25 + 0.5 * r.random()) * k)
            c.drawRect(skia.Rect.MakeXYWH(r.integers(0, W), r.integers(0, H), r.integers(30, 400), r.integers(4, 30)), p)
        lp = paint_fill(0x22000000)
        for yy in range(0, H, 6):
            c.drawRect(skia.Rect.MakeXYWH(0, yy, W, 2), lp)
        c.restore()

    def _warp(self, surface, amp, t):
        """Distorsión ondulante (pasillo 'que no vemos'): franjas horizontales desplazadas con senos."""
        img = surface.makeImageSnapshot()
        c = surface.getCanvas()
        c.save()
        c.clear(0xFF000000)
        band = 8
        for y0 in range(0, H, band):
            dx = math.sin(y0 * 0.011 + t * 3.1) * amp + math.sin(y0 * 0.037 - t * 5.3) * amp * 0.35
            c.drawImageRect(img, skia.Rect.MakeXYWH(0, y0, W, band), skia.Rect.MakeXYWH(dx, y0, W, band),
                            skia.SamplingOptions(skia.FilterMode.kLinear))
        c.restore()

    def _snow(self, c, t, amount, wind=1.0):
        """Nieve que cae con viento (continúa entre cortes: usa el tiempo absoluto). 3 capas de profundidad."""
        if not hasattr(self, "_snowP"):
            self._snowP = np.random.default_rng(77).random((600, 5))
        n = int(600 * min(1.0, amount))
        for i in range(n):
            px0, py0, z, ph, sz = self._snowP[i]
            depth = 0.25 + 0.75 * z                     # 1 = cerca (grande, rápida, borrosa)
            vy = 70 + 230 * depth
            vx = wind * (110 + 260 * depth)
            y = (py0 * (H + 200) + t * vy) % (H + 200) - 100
            x = (px0 * (W + 600) + t * vx + math.sin(t * (1.1 + ph) + ph * 6) * 28 * depth) % (W + 600) - 300
            r = (1.0 + 2.6 * sz) * (0.5 + 1.2 * depth)
            p = paint_fill((int(255 * (0.35 + 0.5 * depth)) << 24) | 0xEEF4FF)
            if depth > 0.75:
                p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.2))
            c.drawCircle(x, y, r, p)

    def _fog(self, c, t, amount, col=0xB8C4D2, speed=1.0):
        """Niebla noruega: dos capas de nubes suaves que se deslizan (tiempo absoluto)."""
        if not hasattr(self, "_fogI"):
            from PIL import Image as _PI, ImageFilter as _PF
            r = np.random.default_rng(31)
            imgs = []
            for k in range(2):
                small = (r.random((10 + 6 * k, 6 + 3 * k)) * 255).astype(np.uint8)
                small = np.tile(small, (1, 3))           # periódica en x: se puede deslizar sin costura
                im = _PI.fromarray(small).resize((3 * W, H + 300), _PI.BICUBIC).filter(_PF.GaussianBlur(60))
                im = im.crop((W, 0, 2 * W, H + 300))
                a = np.asarray(im).astype(np.float32) / 255
                a = np.clip((a - 0.3) * 2.0, 0, 1) ** 1.3
                a = (a * 255).astype(np.uint8)
                rgba = np.dstack([np.full_like(a, (col >> 16) & 255), np.full_like(a, (col >> 8) & 255),
                                  np.full_like(a, col & 255), a])
                imgs.append(skia.Image.fromarray(np.ascontiguousarray(rgba)))
            self._fogI = imgs
        for k, img in enumerate(self._fogI):
            p = skia.Paint()
            p.setAlphaf(min(1.0, amount * (0.75 if k else 0.55)))
            dx = (t * (22 + 18 * k) * speed) % W
            for ox in (-dx, W - dx):
                c.drawImage(img, ox, -150 + math.sin(t * 0.25 + k * 2) * 60, skia.SamplingOptions(), p)

    def _rain(self, c, t, amount):
        if not hasattr(self, "_rainP"):
            self._rainP = np.random.default_rng(91).random((500, 3))
        n = int(500 * min(1.0, amount))
        for i in range(n):
            px0, py0, z = self._rainP[i]
            depth = 0.3 + 0.7 * z
            y = (py0 * (H + 300) + t * (1600 + 1400 * depth)) % (H + 300) - 150
            x = (px0 * (W + 200) + t * 160) % (W + 200) - 100
            L = 30 + 50 * depth
            c.drawLine(x, y, x + L * 0.12, y + L, paint_stroke((int(255 * (0.18 + 0.32 * depth)) << 24) | 0xCAD6E6,
                                                             1.2 + 1.6 * depth))

    def _apply_fx(self, c, s, tl, t):
        fx = s.fx
        if not fx:
            return
        rnd = np.random.default_rng(int(t * self.fps) * 7919 + 13)
        dark = fx.get("dark", 0.0)
        lin = fx.get("linterna")
        if lin is not None:
            lx, ly, lr = lin(tl) if callable(lin) else lin
            jitter = fx.get("linterna_temblor", 6)
            lx = lx * W + math.sin(tl * 9.1) * jitter + math.sin(tl * 23.7) * jitter * 0.4
            ly = ly * H + math.cos(tl * 7.3) * jitter
            a = int(255 * max(dark, 0.88))
            p = skia.Paint()
            p.setShader(skia.GradientShader.MakeRadial((lx, ly), lr * W,
                        [0x00000000, (int(a * 0.35) << 24), (a << 24)], [0.0, 0.62, 1.0]))
            c.drawRect(skia.Rect.MakeWH(W, H), p)
            # círculo cálido de la linterna
            g = skia.Paint()
            g.setShader(skia.GradientShader.MakeRadial((lx, ly), lr * W * 0.7, [0x22FFE9B0, 0x00FFE9B0], [0.0, 1.0]))
            g.setBlendMode(skia.BlendMode.kScreen)
            c.drawRect(skia.Rect.MakeWH(W, H), g)
        elif dark > 0:
            c.drawRect(skia.Rect.MakeWH(W, H), paint_fill(int(255 * dark) << 24))
        fl = fx.get("flicker", 0.0)
        if fl > 0:
            r = rnd.random()
            k = (0.75 if r > 0.93 else (0.25 * rnd.random())) * fl
            if r > 0.985:
                k = 0.95 * fl          # apagón momentáneo
            c.drawRect(skia.Rect.MakeWH(W, H), paint_fill(int(255 * min(1, k)) << 24))
        red = fx.get("red", 0.0)
        if red > 0:
            p = paint_fill((int(255 * red) << 24) | 0x8A0F14)
            p.setBlendMode(skia.BlendMode.kMultiply)
            c.drawRect(skia.Rect.MakeWH(W, H), p)
        fg = fx.get("fog", 0.0)
        if fg:
            self._fog(c, t, fg(tl) if callable(fg) else fg, fx.get("fog_col", 0xB8C4D2), fx.get("fog_speed", 1.0))
        rn = fx.get("rain", 0.0)
        if rn:
            self._rain(c, t, rn)
        sn = fx.get("snow", 0.0)
        if sn:
            self._snow(c, t, sn(tl) if callable(sn) else sn, fx.get("wind", 1.0))
        vg = fx.get("vignette", 0.0)
        if vg > 0:
            p = skia.Paint()
            p.setShader(skia.GradientShader.MakeRadial((W / 2, H * 0.48), H * 0.62,
                        [0x00000000, (int(255 * vg) << 24)], [0.35, 1.0]))
            c.drawRect(skia.Rect.MakeWH(W, H), p)
        gr = fx.get("grain", 0.0)
        if gr > 0:
            if not hasattr(self, "_grain"):
                g = np.random.default_rng(5).integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
                rgba = np.dstack([g, g, g, np.full_like(g, 255)])
                self._grain = skia.Image.fromarray(rgba)
            p = skia.Paint()
            p.setAlphaf(gr)
            p.setBlendMode(skia.BlendMode.kOverlay)
            ox, oy = rnd.integers(0, 200), rnd.integers(0, 200)
            c.save()
            c.translate(-ox, -oy)
            c.scale(2.2, 2.2)
            c.drawImage(self._grain, 0, 0, skia.SamplingOptions(), p)
            c.restore()

    def _draw_subs(self, c, t):
        st = self.sub_style
        for ch in self.sub_chunks:
            if ch["start"] <= t < ch["end"]:
                a = t - ch["start"]
                sc = 0.88 + 0.12 * ease_out_back(min(1, a / 0.14))
                if st.get("kw_pop"):               # rebote sólo en las palabras clave (kw_pop = tamaño extra en el pico)
                    import re as _re
                    _k = [_re.sub(r"[^\wáéíóúñü]", "", w["w"].lower()) for w in ch["words"]]
                    if any(k in (st.get("keywords") or {}) for k in _k) or any(self._phrase_hl(st).get(round(w["start"], 3)) for w in ch["words"]):
                        sc = 0.7 + 0.3 * min(1, a / 0.07) + st["kw_pop"] * math.exp(-a * 7) * math.sin(min(a, 0.45) * 7)
                tf = typeface(st["font"]) if st.get("font") else typeface()
                f = skia.Font(tf, st["size"])
                txt = ch["text"].upper() if st.get("upper") else ch["text"]
                wdt = f.measureText(txt)
                mw = st.get("maxw", 0.86)
                if wdt > W * mw:
                    f = skia.Font(tf, st["size"] * W * mw / wdt)
                    wdt = f.measureText(txt)
                c.save()
                c.translate(W * st.get("x", 0.5), st["y"] * H)
                c.scale(sc, sc)
                x0 = -wdt / 2
                blob = skia.TextBlob.MakeFromString(txt, f)
                if st.get("shadow", True):
                    sh = paint_fill(0x88000000)
                    sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8))
                    c.drawTextBlob(blob, x0 + 3, 7, sh)
                spk = paint_stroke(0xFF000000 if st.get("font") else INK, f.getSize() * st.get("stroke", 0.2))
                spk.setStrokeJoin(skia.Paint.kRound_Join)
                c.drawTextBlob(blob, x0, 0, spk)
                kw = st.get("keywords") or {}
                if st["highlight"] or kw or st.get("phrases"):
                    # palabra activa resaltada y/o palabras clave en color
                    import re as _re
                    xx = x0
                    for wd in ch["words"]:
                        wtxt = (wd["w"].upper() if st.get("upper") else wd["w"]) + " "
                        key = _re.sub(r"[^\wáéíóúñü]", "", wd["w"].lower())
                        col = st["color"]
                        ph = self._phrase_hl(st).get(round(wd["start"], 3))
                        if ph:
                            col = ph
                        elif key in kw:
                            col = kw[key]
                        elif st["highlight"] and wd["start"] <= t < max(wd["end"], wd["start"] + 0.1):
                            col = st["highlight"]
                        c.drawString(wtxt, xx, 0, f, paint_fill(col))
                        xx += f.measureText(wtxt)
                else:
                    c.drawTextBlob(blob, x0, 0, paint_fill(st["color"]))
                c.restore()
                break

    def _phrase_hl(self, st):
        """phrases: [("500 años", color), ...] -> {inicio_de_palabra: color} para cada aparición de la frase."""
        if getattr(self, "_phl", None) is None:
            import re as _re
            norm = [_re.sub(r"[^\wáéíóúñü]", "", w["w"].lower()) for w in self.words]
            self._phl = {}
            for phrase, col in st.get("phrases") or []:
                toks = [_re.sub(r"[^\wáéíóúñü]", "", x) for x in phrase.lower().split()]
                for i in range(len(norm) - len(toks) + 1):
                    if norm[i:i + len(toks)] == toks:
                        for k in range(len(toks)):
                            self._phl[round(self.words[i + k]["start"], 3)] = col
        return self._phl

    # --- render
    def _render_range(self, args):
        f0, f1, path = args
        self._imgs = {}
        vg = skia.Paint()
        vg.setShader(skia.GradientShader.MakeRadial(
            (W / 2, H * 0.48), H * 0.72, [0x00000000, 0x00000000, 0x77000000], [0.0, 0.55, 1.0]))
        self._vignette = vg
        surf = skia.Surface(W, H)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
                               "-s", f"{W}x{H}", "-r", str(self.fps), "-i", "-", "-c:v", "libx264",
                               "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path],
                              stdin=subprocess.PIPE)
        for f in range(f0, f1):
            self.render_frame(f / self.fps, surf)
            arr = surf.toarray(colorType=skia.kRGBA_8888_ColorType)
            ff.stdin.write(arr.tobytes())
        ff.stdin.close()
        ff.wait()
        return path

    def _auto_sfx(self):
        ev = []
        for s in self.shots[1:]:
            if s.transition == "whip":
                ev.append((s.start - 0.2, "whoosh", 0.7))
            elif s.transition == "zoom":
                ev.append((s.start - 0.1, "swish", 0.6))
            elif s.transition == "flash":
                ev.append((s.start, "impact", 0.6))
        for s in self.shots:
            for (t, n, vol) in s.events:
                ev.append((s.start + t, n, vol))
        return ev + self.global_events

    def render(self, out="final.mp4", workers=4, preview_sec=None, start_sec=0.0, frames=None):
        self._finalize()
        tmpd = os.path.join(self.dir, ".tmp")
        os.makedirs(tmpd, exist_ok=True)
        end = self.duration if preview_sec is None else min(self.duration, start_sec + preview_sec)
        f_start = int(start_sec * self.fps)
        f_end = int(math.ceil(end * self.fps))
        n = f_end - f_start
        t0 = time.time()
        chunk = math.ceil(n / workers)
        jobs = [(f_start + i * chunk, min(f_end, f_start + (i + 1) * chunk), os.path.join(tmpd, f"seg{i:02d}.mp4"))
                for i in range(workers) if f_start + i * chunk < f_end]
        global _CURRENT
        _CURRENT = self
        ctx = mp.get_context("fork")
        with ctx.Pool(len(jobs)) as pool:
            parts = pool.map(_worker, jobs)
        lst = os.path.join(tmpd, "list.txt")
        with open(lst, "w") as f:
            for p in parts:
                f.write(f"file '{p}'\n")
        silent = os.path.join(tmpd, "video.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent],
                       check=True)
        # audio: voz + efectos + ambiente
        amb = [(s.start, s.end, s.ambient) for s in self.shots if s.ambient]
        mixed = SFX.mix(self.voice, self._auto_sfx(), self.duration, amb, music=self.music_beds,
                        **getattr(self, "mix_opts", {}))
        a0, a1 = int(start_sec * SFX.SR), int(end * SFX.SR)
        wav = os.path.join(tmpd, "mix.wav")
        SFX.write_wav(wav, mixed[a0:a1])
        out_path = out if os.path.isabs(out) else os.path.join(self.dir, out)
        # normalización de volumen a -14 LUFS (estándar de TikTok / Reels / Shorts)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", wav, "-c:v", "copy",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac",
                        "-b:a", "192k", "-t", f"{end - start_sec:.3f}", "-movflags", "+faststart", out_path],
                       check=True)
        print(f"[video] {out_path}  {n} cuadros en {time.time() - t0:.1f}s")
        # REGLA "CERO PANTALLAS NEGRAS": revisión cuadro a cuadro con ffmpeg y corrección automática.
        # self.negro_permitido = [(t0, t1), ...] sólo para negros que pide el guion (p. ej. el corte final).
        import negros
        perm = [(a - start_sec, b - start_sec) for (a, b) in getattr(self, "negro_permitido", [])]
        negros.main(out_path, perm, fix=True)
        return out_path

    def still(self, t, path):
        """Exporta un cuadro PNG (para revisar)."""
        self._finalize()
        vg = skia.Paint()
        vg.setShader(skia.GradientShader.MakeRadial(
            (W / 2, H * 0.48), H * 0.72, [0x00000000, 0x00000000, 0x77000000], [0.0, 0.55, 1.0]))
        self._vignette = vg
        surf = skia.Surface(W, H)
        self.render_frame(t, surf)
        surf.makeImageSnapshot().save(path, skia.kPNG)
        return path
