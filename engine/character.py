"""
Personajes "Gomitas" — stickman propio del canal.

Rasgos del estilo:
  * Cabeza de gomita (superelipse) de COLOR con sombreado cel y contorno grueso.
  * Ojos "binoculares": dos óvalos altos pegados, párpados y cejas gruesas.
  * Brazos y piernas de manguera (curvas bezier), manos-bolita y zapatos redondos.
  * Contorno vivo ("line boil") que tiembla como dibujado a mano.
  * Emotes flotantes sobre la cabeza.

Coordenadas locales: origen en el suelo entre los pies, y hacia abajo (skia).
Altura total aproximada a escala 1: ~600 px.
"""
import math
import skia

INK = 0xFF1C1830          # tinta del contorno / cuerpo
WHITE = 0xFFFFFFFF

PALETTE = {
    "coral":   0xFFFF6B57,
    "menta":   0xFF35D49A,
    "lila":    0xFF9C7BFF,
    "mostaza": 0xFFFFC23A,
    "cielo":   0xFF4FB3FF,
    "rosa":    0xFFFF7EB6,
    "naranja": 0xFFFF9636,
    "gris":    0xFFB9BFCC,
    "verde":   0xFF8BD346,
    # --- paleta de terror (desaturada, enfermiza)
    "hueso":   0xFFD8D2C2,
    "ceniza":  0xFF9EA3A8,
    "musgo":   0xFF8E9B7A,
    "cera":    0xFFE6DDBF,
    "lila_palido": 0xFFA99CB8,
    "azul_frio": 0xFF7F98AC,
    "oxido":   0xFFA8695B,
    "palido":  0xFFC9CFC4,
    "sombra":  0xFF0D0C14,
}


# ---------------------------------------------------------------- utilidades
def argb(c, a=None):
    if a is None:
        return c
    return (int(a * 255) << 24) | (c & 0xFFFFFF)


def shade(c, f):
    """Aclara (f>0) u oscurece (f<0) un color ARGB."""
    a = (c >> 24) & 255
    r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255
    if f >= 0:
        r, g, b = [int(v + (255 - v) * f) for v in (r, g, b)]
    else:
        r, g, b = [int(v * (1 + f)) for v in (r, g, b)]
    return (a << 24) | (r << 16) | (g << 8) | b


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out_back(t, s=1.70158):
    t = max(0.0, min(1.0, t)) - 1
    return t * t * ((s + 1) * t + s) + 1


def rot(x, y, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return x * c - y * s, x * s + y * c


def paint_fill(color, aa=True):
    return skia.Paint(AntiAlias=aa, Color=color, Style=skia.Paint.kFill_Style)


def paint_stroke(color, w, boil=None):
    p = skia.Paint(AntiAlias=True, Color=color, Style=skia.Paint.kStroke_Style,
                   StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                   StrokeJoin=skia.Paint.kRound_Join)
    if boil is not None:
        p.setPathEffect(boil)
    return p


# ---------------------------------------------------------------- poses
BASE_POSE = dict(
    x=0.0, y=0.0,          # desplazamiento extra (px locales)
    lean=0.0,              # inclinación del torso (grados, + hacia delante)
    head_tilt=0.0,
    squash=1.0,            # estiramiento vertical del cuerpo
    # brazos: ángulo del hombro (0 = abajo, + hacia delante) y codo relativo
    ls=-14.0, le=10.0, rs=14.0, re=-10.0,
    # piernas: ángulo de cadera y rodilla relativa
    lh=-6.0, lk=0.0, rh=6.0, rk=0.0,
    lf=0.0, rf=0.0,        # elevación de pies (px)
    look_x=0.25, look_y=0.0,
    lid=0.0,               # 0 abierto, 1 cerrado
    brow=0.0,              # + levantadas, - enojo
    brow_tilt=0.0,         # + preocupado, - enojado
    mouth="smile", mouth_open=0.0,
    eye_scale=1.0,
    fear=0.0,              # 0..1: pupilas pequeñas, temblor, sudor
)


def blend(p, q, w):
    if w <= 0:
        return p
    out = dict(p)
    for k, v in q.items():
        if isinstance(v, (int, float)) and isinstance(p.get(k), (int, float)):
            out[k] = lerp(p[k], v, w)
        elif w >= 0.5:
            out[k] = v
    return out


# Poses estáticas (se mezclan sobre la pose base)
POSES = {
    "neutral": {},
    "point":     dict(rs=118, re=-6, look_x=0.9, brow=0.3, mouth="smile"),
    "point_up":  dict(rs=104, re=40, look_y=-0.8, brow=0.4),
    "shrug":     dict(ls=-52, le=-95, rs=52, re=95, brow=0.7, brow_tilt=0.6, mouth="flat", head_tilt=-6),
    "arms_up":   dict(ls=-106, le=-34, rs=106, re=34, brow=0.8, mouth="grin", lean=-4),
    "think":     dict(rs=40, re=-150, look_x=0.5, look_y=-0.7, brow=0.2, brow_tilt=-0.3, mouth="flat", head_tilt=5),
    "surprise":  dict(ls=-55, le=-20, rs=55, re=20, brow=1.0, mouth="o", mouth_open=0.9, eye_scale=1.18, lean=-6),
    "sad":       dict(ls=-4, le=0, rs=4, re=0, brow=-0.2, brow_tilt=0.9, mouth="frown", lid=0.35, lean=8, head_tilt=8, look_y=0.6),
    "angry":     dict(ls=-30, le=-70, rs=30, re=70, brow=-0.6, brow_tilt=-1.0, mouth="grit", lean=8),
    "smug":      dict(lid=0.45, brow=0.2, brow_tilt=-0.4, mouth="smirk", ls=-35, le=-120, rs=35, re=120),
    "hold":      dict(rs=60, re=-60, look_x=0.6, look_y=0.4),
    "hold_up":   dict(rs=106, re=30, look_x=0.6, look_y=-0.6, brow=0.6, mouth="grin"),
    "scared":    dict(ls=-70, le=-110, rs=70, re=110, brow=0.9, brow_tilt=0.9, mouth="wobble", eye_scale=1.1, lean=-10),
    "wave":      dict(rs=106, re=34, mouth="grin", brow=0.4),
    "facepalm":  dict(rs=20, re=-160, lid=0.8, mouth="flat", head_tilt=10, lean=6),
    "count":     dict(rs=70, re=-50, ls=-60, le=-50, look_x=0.4, look_y=0.3),
    # --- poses de terror
    "terror":    dict(ls=-60, le=-115, rs=60, re=115, brow=0.9, brow_tilt=1.0, mouth="scream", mouth_open=1.0,
                      eye_scale=1.22, fear=1.0, lean=-12, head_tilt=-4),
    "paralizado": dict(ls=-6, le=0, rs=6, re=0, brow=0.8, brow_tilt=0.9, mouth="wobble", eye_scale=1.15, fear=1.0,
                       lean=-3),
    "asomarse":  dict(lean=22, head_tilt=18, ls=-20, le=-60, rs=40, re=-90, look_x=1.0, look_y=0.1, brow=0.5,
                      brow_tilt=0.8, mouth="flat", fear=0.6),
    "cubrirse":  dict(ls=-40, le=-150, rs=40, re=150, lid=0.0, brow=0.6, brow_tilt=1.0, mouth="wobble", fear=1.0,
                      lean=10, head_tilt=6),
    "escuchar":  dict(rs=60, re=-150, look_x=-0.9, look_y=0.0, brow=0.4, brow_tilt=0.7, mouth="flat", fear=0.5,
                      head_tilt=-10),
    "acechar":   dict(lean=18, head_tilt=28, ls=-8, le=8, rs=8, re=-8, look_x=0.0, look_y=0.2, mouth="none",
                      brow=0.0, brow_tilt=0.0),
    "linterna":  dict(rs=88, re=-8, look_x=0.9, look_y=0.0, brow=0.5, brow_tilt=0.7, mouth="flat", fear=0.55,
                      lean=6),
}


# ---------------------------------------------------------------- personaje
class Character:
    def __init__(self, name, color="coral", x=540, y=1500, scale=1.0, facing=1,
                 hat=None, glasses=None, mustache=None, neckwear=None,
                 body_color=INK, shoe_color=None, height=1.0, head_size=1.0,
                 seed=0, style="normal", eyes="normal", silhouette=False, ojeras=None, light="arriba",
                 cast_shadow=None, arms=1.0, fear=None, rim=None, hair=None, legs_color=None, espalda=False, beard=None, garment=None,
                 face_shadow=0.0, skis=None):
        self.name = name
        self.color = PALETTE.get(color, color) if isinstance(color, str) else color
        self.x, self.y, self.scale = x, y, scale
        self.facing = facing      # 1 derecha, -1 izquierda, 0 de frente
        self.hat, self.glasses, self.mustache, self.neckwear = hat, glasses, mustache, neckwear
        self.body_color = body_color
        self.legs_color = legs_color      # pantalón/short distinto a la blusa
        self.hair = hair                  # "largo:#RRGGBB" | "largo" (negro)
        self.garment = garment            # "acsu:RRGGBB" | "uncu:RRGGBB" | "parka:RRGGBB"
        self.beard = beard                # "#RRGGBB" -> barba corta + bigote (sólo personajes adultos que la tengan)
        self.espalda = espalda            # visto de espaldas: sin cara, todo cabello
        self.face_shadow = face_shadow    # 0..1: sombra que tapa ojos y nariz (rostro desconocido)
        self.skis = skis                  # color ARGB de los esquís (None = sin esquís)
        self.shoe_color = shoe_color or shade(self.color, -0.55)
        self.height = height      # alarga piernas/torso
        self.head_size = head_size
        self.seed = seed
        # --- estilo terror
        self.style = style            # "normal" | "terror"
        self.eyes = eyes              # "normal" | "vacios" (cuencas negras) | "brillo" (sólo ojos que brillan)
        self.silhouette = silhouette  # todo negro, sólo los ojos brillan
        self.ojeras = (style == "terror") if ojeras is None else ojeras
        self.light = light            # "arriba" | "abajo" (luz de linterna desde abajo)
        self.cast_shadow = cast_shadow  # dict(skew, sy, alpha, blur, dx)  sombra proyectada en pared/piso
        self.arms = arms              # largo de brazos (criaturas: 1.4)
        # luz de contorno: hace legible el cuerpo sobre fondos oscuros
        self.rim = rim if rim is not None else (argb(0xFFB8C4DA, 0.32) if (style == "terror" or silhouette) else 0)
        self.base_fear = (0.3 if style == "terror" else 0.0) if fear is None else fear
        if silhouette:
            self.color = PALETTE["sombra"]
            self.body_color = PALETTE["sombra"]
            self.shoe_color = PALETTE["sombra"]
            self.legs_color = None
            if eyes == "normal":
                self.eyes = "brillo"
        self.actions = []         # (t0, t1, kind, params)
        self.visible = (-1e9, 1e9)
        self.talk_env = None      # función t -> amplitud 0..1 (lip sync)

    # ---------- API de animación
    def do(self, t0, t1, kind, **params):
        self.actions.append((t0, t1, kind, params))
        return self

    def show(self, t0, t1=1e9):
        self.visible = (t0, t1)
        return self

    # ---------- evaluación de la pose
    def state(self, t):
        pose = dict(BASE_POSE)
        x, y, facing, scale = self.x, self.y, self.facing, self.scale
        emote = None
        prop = None
        ph = self.seed * 1.7
        # respiración / balanceo
        pose["y"] += math.sin(t * 2.4 + ph) * 3
        pose["squash"] = 1 + math.sin(t * 2.4 + ph) * 0.012
        pose["ls"] += math.sin(t * 2.4 + ph + 1) * 3
        pose["rs"] -= math.sin(t * 2.4 + ph + 1) * 3
        if self.style == "terror":
            pose.update(mouth="flat", brow_tilt=0.45, brow=0.25, look_x=0.15)
        pose["fear"] = self.base_fear
        # parpadeo
        bt = (t + self.seed * 0.73) % 3.7
        if bt < 0.12:
            pose["lid"] = max(pose["lid"], 1 - abs(bt - 0.06) / 0.06)

        for (t0, t1, kind, p) in self.actions:
            fade = p.get("fade", 0.18)
            if kind in ("walk", "run", "move", "jump_to", "turn", "scale_to", "caer"):
                # acciones que alteran la posición se mantienen después de terminar
                if t < t0:
                    continue
            elif t < t0 - 1e-6 or t > t1 + fade:
                continue
            u = (t - t0) / max(1e-6, t1 - t0)
            w_in = smooth((t - t0) / fade) if fade > 0 else 1.0
            w_out = smooth((t1 + fade - t) / fade) if fade > 0 else (1.0 if t <= t1 else 0.0)
            w = min(w_in, w_out)

            if kind == "pose":
                q = dict(POSES.get(p.get("name", "neutral"), {}))
                q.update(p.get("extra", {}))
                if p.get("name") == "wave":
                    q["re"] = 34 + math.sin(t * 14) * 22
                pose = blend(pose, q, w)
                if "emote" in p:
                    emote = (p["emote"], t - t0)
                if "prop" in p:
                    prop = p["prop"]
            elif kind == "talk":
                env = self.talk_env(t) if self.talk_env else (0.5 + 0.5 * math.sin(t * 23)) * abs(math.sin(t * 7.3))
                if w > 0.01 and t <= t1:
                    pose["mouth"] = "talk"
                    pose["mouth_open"] = max(pose.get("mouth_open", 0), env * w)
                    g = p.get("gesture", 1.0) * w
                    pose["rs"] += (25 + 20 * math.sin(t * 3.1 + ph)) * g
                    pose["re"] += (-50 + 25 * math.sin(t * 4.3)) * g
                    pose["ls"] += (-8 * math.sin(t * 2.7 + ph)) * g
                    pose["head_tilt"] += 3 * math.sin(t * 2.2) * g
                    pose["brow"] += 0.25 * max(0, math.sin(t * 5.1 + ph)) * g
            elif kind == "look":
                pose = blend(pose, dict(look_x=p.get("x", 0.0), look_y=p.get("y", 0.0)), w)
            elif kind == "emote":
                if t0 <= t <= t1:
                    emote = (p["name"], t - t0)
            elif kind == "prop":
                if t0 <= t <= t1:
                    prop = p["name"]
                    pose = blend(pose, POSES["hold_up" if p.get("up") else "hold"], w)
            elif kind == "shake":
                if t0 <= t <= t1:
                    a = p.get("amp", 6)
                    pose["x"] += math.sin(t * 70) * a
            elif kind == "jump":
                if t0 <= t <= t1:
                    h = p.get("height", 120)
                    pose["y"] -= math.sin(math.pi * u) * h
                    pose["lk"] = pose["rk"] = -35 * math.sin(math.pi * u)
                    pose["lh"] = pose["rh"] = 0
                    pose["lh"] += 20 * math.sin(math.pi * u); pose["rh"] += 25 * math.sin(math.pi * u)
            elif kind in ("walk", "run", "move"):
                start = p["from"] if p.get("from") is not None else x
                y_start = y
                x1 = p["to"]
                uu = min(1.0, u)
                k = uu if kind != "move" else smooth(uu)
                x = lerp(start, x1, k)
                if "y" in p:
                    y = lerp(y_start, p["y"], k)
                if kind != "move":
                    facing = 1 if x1 >= start else -1
                if t <= t1 and kind != "move":
                    speed = 7.5 if kind == "walk" else 13
                    sw = 28 if kind == "walk" else 48
                    c = math.sin(t * speed)
                    pose["lh"] = c * sw
                    pose["rh"] = -c * sw
                    pose["lk"] = -max(0, -math.cos(t * speed)) * (30 if kind == "walk" else 70)
                    pose["rk"] = -max(0, math.cos(t * speed)) * (30 if kind == "walk" else 70)
                    pose["ls"] = -c * sw * 0.9
                    pose["rs"] = c * sw * 0.9
                    pose["le"] = 20 if kind == "walk" else 70
                    pose["re"] = 20 if kind == "walk" else 70
                    pose["y"] -= abs(math.sin(t * speed)) * (8 if kind == "walk" else 22)
                    pose["lean"] = 4 if kind == "walk" else 16
                elif "face" in p:
                    facing = p["face"]
            elif kind == "bailar":
                # baile espasmódico e inquietante: poses que saltan de golpe (brazos rígidos, cabeza caída, giros torpes)
                if t <= t1 + fade:
                    rate = p.get("rate", 4.5)
                    sd = p.get("seed", self.seed) * 7.31
                    k_ = p.get("k", 1.0)
                    step = t * rate
                    i0 = math.floor(step)
                    fr = step - i0
                    snap = min(1.0, fr / 0.28)
                    snap = snap * snap * (3 - 2 * snap)

                    def hsh(i, j):
                        v = math.sin(i * 12.9898 + j * 78.233 + sd) * 43758.5453
                        return v - math.floor(v)

                    def val(j, lo, hi):
                        a_ = lo + (hi - lo) * hsh(i0, j)
                        b_ = lo + (hi - lo) * hsh(i0 + 1, j)
                        return a_ + (b_ - a_) * snap
                    q = dict(ls=val(1, -165, 10) * k_, le=val(2, -25, 20), rs=val(3, -10, 165) * k_, re=val(4, -20, 25),
                             lh=val(5, -38, 22) * k_, rh=val(6, -22, 38) * k_, lk=val(7, -65, 0) * k_,
                             rk=val(8, -65, 0) * k_, lean=val(9, -16, 20) * k_, head_tilt=val(10, -28, 28) * k_,
                             look_x=val(11, -0.3, 0.3), look_y=0.45, brow=0.5, brow_tilt=0.9, eye_scale=1.08)
                    q["y"] = pose["y"] - abs(math.sin(t * rate * math.pi)) * 26 * k_
                    cara = p.get("cara", "agotado")
                    if cara == "agotado":
                        q.update(lid=0.5, mouth="flat", mouth_open=0.3)
                    elif cara == "miedo":
                        q.update(lid=0.0, mouth="wobble", fear=0.7)
                    else:  # "perdida"
                        q.update(lid=0.25, mouth="o", mouth_open=0.35, look_x=0.0, look_y=0.7)
                    pose = blend(pose, q, w)
                    if p.get("giros", True) and t <= t1:
                        g = hsh(math.floor(t * 1.3), 99)
                        facing = (0, 1, 0, -1)[int(g * 4) % 4] if p.get("front", False) is False else facing
            elif kind == "caer":
                # se desploma hacia un lado y queda tendido (rot=±90). xeyes: ojos en X caricaturescos al final
                d_ = p.get("dir", 1)
                uu = min(1.0, max(0.0, u))
                e_ = uu * uu
                pose["rot"] = 88 * d_ * e_
                pose["y"] -= 34 * e_
                pose = blend(pose, dict(ls=-70 * d_, le=30, rs=70 * d_, re=-30, lh=-12, rh=12, lk=-10, rk=-6,
                                        head_tilt=10 * d_, mouth="o", mouth_open=0.3, lid=0.0, look_y=0.0), min(1.0, uu * 2))
                if p.get("xeyes", True) and uu >= 1.0:
                    pose["xeyes"] = 1
                elif not p.get("xeyes", True) and uu >= 1.0:
                    pose["lid"] = 1.0
            elif kind == "arrodillar":
                # cae de rodillas, exhausta (sin ojos en X)
                uu = smooth(min(1.0, max(0.0, (t - t0) / p.get("dur", 0.6))))
                pose = blend(pose, dict(lh=60, lk=-120, rh=50, rk=-110, lean=24, head_tilt=14, ls=-20, le=-30, rs=20,
                                        re=30, lid=0.6, mouth="frown", brow_tilt=1.0, look_y=0.8), uu)
                pose["y"] += 95 * uu * self.height
            elif kind == "turn":
                facing = p["to"]
            elif kind == "scale_to":
                scale = lerp(scale, p["to"], smooth(min(1.0, u)))
            elif kind == "pop_in":
                if t <= t1:
                    scale *= max(0.0, ease_out_back(u))

        # temblor por miedo
        f = pose.get("fear", 0.0)
        if f > 0.05:
            pose["x"] += (math.sin(t * 57 + ph) + 0.5 * math.sin(t * 91)) * 2.6 * f
            pose["head_tilt"] += math.sin(t * 43 + ph) * 1.5 * f
        # la posición de "walk"/"move" posteriores se encadena: guardamos el último x
        return dict(pose=pose, x=x, y=y, facing=facing, scale=scale, emote=emote, prop=prop)

    # ---------- dibujo
    def draw(self, canvas, t, fps=30, light=None):
        if not (self.visible[0] <= t <= self.visible[1]):
            return
        st = self.state(t)
        P = st["pose"]
        boil_seed = int(t * 8) + self.seed * 31
        boil = skia.DiscretePathEffect.Make(9.0, 1.1, boil_seed)
        facing = st["facing"]
        s = st["scale"]
        if s <= 0.001:
            return
        flip = -1 if facing < 0 else 1
        if self.cast_shadow:
            cs = self.cast_shadow
            canvas.save()
            canvas.translate(st["x"] + cs.get("dx", 0) * s, st["y"] + cs.get("dy", 0) * s)
            m = skia.Matrix()
            m.setSkew(cs.get("skew", -0.5), 0)
            canvas.concat(m)
            canvas.scale(s * flip, s * cs.get("sy", 1.0))
            p = skia.Paint()
            p.setColorFilter(skia.ColorFilters.Blend(cs.get("color", 0xFF000000), skia.BlendMode.kSrcIn))
            b = cs.get("blur", 5)
            p.setImageFilter(skia.ImageFilters.Blur(b, b))
            p.setAlphaf(cs.get("alpha", 0.55))
            canvas.saveLayer(None, p)
            self._draw_body(canvas, P, boil, front=(facing == 0), st=dict(st, emote=None), t=t)
            canvas.restore()
            canvas.restore()
        canvas.save()
        canvas.translate(st["x"], st["y"])
        # sombra de contacto (no se aplasta con la pose)
        sh = paint_fill(0x55000000)
        sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10 * s))
        lift = max(0.0, -P["y"]) / 200.0
        canvas.drawOval(skia.Rect.MakeXYWH(-95 * s * (1 - lift * 0.4), -14 * s, 190 * s * (1 - lift * 0.4), 28 * s), sh)
        if P.get("rot"):
            canvas.translate(0, -30 * s * abs(P["rot"]) / 90)
            canvas.rotate(P["rot"])
        canvas.scale(s * (-1 if facing < 0 else 1), s)
        self._draw_body(canvas, P, boil, front=(facing == 0), st=st, t=t)
        canvas.restore()

    def _draw_body(self, canvas, P, boil, front, st, t):
        H = self.height
        ink = self.body_color
        limb_w = 15
        canvas.translate(P["x"], P["y"])
        sq = P["squash"]
        hip = (0.0, -235 * H * sq)
        torso_len = 165 * H * sq
        nx, ny = rot(0, -torso_len, P["lean"])
        neck = (hip[0] + nx, hip[1] + ny)
        shoulder = (lerp(hip[0], neck[0], 0.9), lerp(hip[1], neck[1], 0.9))

        def limb(root, a1, a2, l1, l2, lean=0):
            ax, ay = rot(0, l1, -(a1 + lean))
            j = (root[0] - ax * 0 + ax, root[1] + ay)
            bx, by = rot(0, l2, -(a1 + a2 + lean))
            e = (j[0] + bx, j[1] + by)
            return j, e

        def hose(p0, j, p1, w=limb_w, col=None):
            path = skia.Path()
            path.moveTo(*p0)
            # control que hace pasar la curva por la articulación
            cx = 2 * j[0] - 0.5 * (p0[0] + p1[0])
            cy = 2 * j[1] - 0.5 * (p0[1] + p1[1])
            path.quadTo(cx, cy, *p1)
            if self.rim:
                canvas.drawPath(path, paint_stroke(self.rim, w + 7, boil))
            canvas.drawPath(path, paint_stroke(col or ink, w, boil))

        # --- cabello largo (detrás del cuerpo)
        if self.hair and not self.espalda:
            canvas.save()
            hx0, hy0 = rot(0, -88 * self.head_size, P["lean"] * 0.6)
            canvas.translate(neck[0] + hx0, neck[1] + hy0)
            canvas.rotate(P["head_tilt"] + P["lean"] * 0.4)
            canvas.scale(self.head_size, self.head_size)
            self._hair(canvas, "back", front, boil, t)
            canvas.restore()

        # --- piernas (rodilla dobla hacia atrás => signo invertido)
        leg1, leg2 = 122 * H, 118 * H
        for side, (a, k, lift) in (("l", (P["lh"], P["lk"], P["lf"])), ("r", (P["rh"], P["rk"], P["rf"]))):
            hx = hip[0] + (-7 if side == "l" else 7)
            j, e = limb((hx, hip[1]), a, k, leg1, leg2)
            e = (e[0], min(e[1] - lift, 0.0 if P["y"] >= -1 else e[1] - lift))
            hose((hx, hip[1]), j, e, col=self.legs_color)
            # zapato
            shoe = skia.Rect.MakeXYWH(e[0] - 16, e[1] - 16, 50, 26)
            canvas.drawRoundRect(shoe, 13, 13, paint_fill(self.shoe_color))
            canvas.drawRoundRect(shoe, 13, 13, paint_stroke(self._ink(), 5))
            if self.skis:
                sc_ = PALETTE["sombra"] if self.silhouette else self.skis
                if front:
                    sk = skia.Rect.MakeXYWH(e[0] - 14, e[1] + 4, 40, 44)
                else:
                    sk = skia.Rect.MakeXYWH(e[0] - 150, e[1] + 8, 330, 16)
                canvas.drawRoundRect(sk, 8, 8, paint_fill(sc_))
                canvas.drawRoundRect(sk, 8, 8, paint_stroke(self._ink(), 4))
                if not front:      # punta curvada hacia arriba
                    tip = skia.Path(); tip.moveTo(e[0] + 176, e[1] + 14); tip.quadTo(e[0] + 206, e[1] + 12, e[0] + 212, e[1] - 12)
                    canvas.drawPath(tip, paint_stroke(self._ink(), 8))

        # --- torso
        tp = skia.Path()
        tp.moveTo(*hip)
        mid = ((hip[0] + neck[0]) / 2 - 6 * math.cos(math.radians(P["lean"])), (hip[1] + neck[1]) / 2)
        tp.quadTo(mid[0], mid[1], *neck)
        if self.rim:
            canvas.drawPath(tp, paint_stroke(self.rim, limb_w + 10, boil))
        canvas.drawPath(tp, paint_stroke(ink, limb_w + 3, boil))
        if self.garment:
            self._garment(canvas, hip, neck, boil)

        # --- brazo trasero (izquierdo) detrás del cuerpo
        arm1, arm2 = 92 * H * self.arms, 88 * H * self.arms
        jl, hl = limb(shoulder, P["ls"], P["le"], arm1, arm2, P["lean"] * -1)
        hose(shoulder, jl, hl)
        self._hand(canvas, hl)

        # --- corbata / pañuelo
        if self.neckwear:
            self._neckwear(canvas, neck, P["lean"])

        # --- cabeza
        canvas.save()
        hx, hy = rot(0, -88 * self.head_size, P["lean"] * 0.6)
        canvas.translate(neck[0] + hx, neck[1] + hy)
        canvas.rotate(P["head_tilt"] + P["lean"] * 0.4)
        canvas.scale(self.head_size, self.head_size)
        self._head(canvas, P, boil, front, t)
        if self.hair:
            self._hair(canvas, "espalda" if self.espalda else "front", front, boil, t)
        canvas.restore()

        # --- brazo delantero (derecho)
        jr, hr = limb(shoulder, P["rs"], P["re"], arm1, arm2, P["lean"] * -1)
        hose(shoulder, jr, hr)
        if st["prop"]:
            from props import draw_held_prop
            ang = math.degrees(math.atan2(hr[1] - jr[1], hr[0] - jr[0]))
            draw_held_prop(canvas, st["prop"], hr, ang, t)
        self._hand(canvas, hr)

        # --- emote
        if st["emote"]:
            self._emote(canvas, st["emote"], neck, P)

    def _garment(self, canvas, hip, neck, boil):
        """Ropa sobre el torso: acsu (vestido andino con lliclla y tupu), uncu (túnica), parka (chamarra)."""
        kind, _, col = self.garment.partition(":")
        col, _, col2 = col.partition("/")          # "vestido:RRGGBB/RRGGBB" -> color del delantal
        c = (int(col, 16) | 0xFF000000) if col else 0xFF8E2A22
        c2 = (int(col2, 16) | 0xFF000000) if col2 else None
        if self.silhouette:
            c = PALETTE["sombra"]
        nx, ny = neck
        hx, hy = hip
        ink = self._ink()
        ORO, OSC, CREMA = 0xFFE5A92C, 0xFF1A0F0C, 0xFFE9D9B5

        def band(y, x0, x1, h=18):
            canvas.drawRect(skia.Rect.MakeLTRB(x0, y, x1, y + h), paint_fill(OSC))
            k = 0
            x = x0 + 4
            while x < x1 - 14:
                canvas.drawRect(skia.Rect.MakeXYWH(x, y + 4, 10, h - 8), paint_fill(ORO if k % 2 else CREMA))
                x += 16
                k += 1
        if kind == "acsu":
            low = hy + 150 * self.height
            p = skia.Path()
            p.moveTo(nx - 40, ny + 4)
            p.cubicTo(nx - 62, ny + 60, hx - 76, low - 60, hx - 82, low)
            p.lineTo(hx + 82, low)
            p.cubicTo(hx + 76, low - 60, nx + 62, ny + 60, nx + 40, ny + 4)
            p.close()
            canvas.drawPath(p, paint_fill(c))
            canvas.save(); canvas.clipPath(p, doAntiAlias=True)
            band(hy - 14, hx - 120, hx + 120)
            band(low - 30, hx - 120, hx + 120, 16)
            canvas.restore()
            canvas.drawPath(p, paint_stroke(ink, 6, boil))
            # lliclla (manta sobre los hombros) y tupu (alfiler) dorado
            q = skia.Path()
            q.moveTo(nx - 56, ny + 8); q.quadTo(nx, ny - 6, nx + 56, ny + 8); q.lineTo(nx + 46, ny + 70)
            q.quadTo(nx, ny + 92, nx - 46, ny + 70); q.close()
            canvas.drawPath(q, paint_fill(shade(c, -0.35)))
            canvas.save(); canvas.clipPath(q, doAntiAlias=True)
            for k in range(3):
                canvas.drawLine(nx - 70, ny + 34 + k * 14, nx + 70, ny + 34 + k * 14, paint_stroke(ORO if k % 2 else CREMA, 4))
            canvas.restore()
            canvas.drawPath(q, paint_stroke(ink, 5, boil))
            canvas.drawCircle(nx, ny + 58, 11, paint_fill(ORO)); canvas.drawCircle(nx, ny + 58, 11, paint_stroke(ink, 4))
        elif kind == "uncu":
            low = hy + 80 * self.height
            p = skia.Path()
            p.moveTo(nx - 60, ny + 6); p.lineTo(nx + 60, ny + 6); p.lineTo(hx + 66, low); p.lineTo(hx - 66, low); p.close()
            canvas.drawPath(p, paint_fill(c))
            canvas.save(); canvas.clipPath(p, doAntiAlias=True)
            band(hy - 40, hx - 120, hx + 120, 22)
            v = skia.Path(); v.moveTo(nx - 26, ny + 6); v.lineTo(nx, ny + 46); v.lineTo(nx + 26, ny + 6); v.close()
            canvas.drawPath(v, paint_fill(OSC))
            for k in range(-2, 3):
                canvas.drawRect(skia.Rect.MakeXYWH(hx + k * 26 - 9, low - 26, 18, 18), paint_fill(ORO if k % 2 else CREMA))
            canvas.restore()
            canvas.drawPath(p, paint_stroke(ink, 6, boil))
        elif kind == "abrigo":
            # abrigo largo de los años 70: solapas anchas, cinturón y botones; cubre hasta las rodillas
            low = hy + 150 * self.height
            p = skia.Path()
            p.moveTo(nx - 56, ny + 2); p.cubicTo(nx - 74, ny + 70, hx - 80, low - 90, hx - 84, low)
            p.lineTo(hx + 84, low); p.cubicTo(hx + 80, low - 90, nx + 74, ny + 70, nx + 56, ny + 2); p.close()
            canvas.drawPath(p, paint_fill(c))
            canvas.save(); canvas.clipPath(p, doAntiAlias=True)
            canvas.drawRect(skia.Rect.MakeLTRB(hx - 120, hy - 26, hx + 120, hy - 4), paint_fill(shade(c, -0.35)))
            canvas.drawRect(skia.Rect.MakeXYWH(hx - 16, hy - 30, 32, 30), paint_stroke(shade(c, 0.35), 4))
            canvas.drawLine(nx + 6, ny + 40, hx + 6, low, paint_stroke(shade(c, -0.3), 4))
            for k in range(3):
                canvas.drawCircle(nx + 26, ny + 70 + k * 46, 7, paint_fill(shade(c, -0.45)))
            canvas.restore()
            canvas.drawPath(p, paint_stroke(ink, 6, boil))
            lp = skia.Path()
            for sg in (-1, 1):
                lp.moveTo(nx + sg * 8, ny + 2); lp.lineTo(nx + sg * 50, ny + 4); lp.lineTo(nx + sg * 40, ny + 40)
                lp.lineTo(nx + sg * 54, ny + 52); lp.lineTo(nx + sg * 10, ny + 110); lp.close()
            canvas.drawPath(lp, paint_fill(shade(c, -0.2)))
            canvas.drawPath(lp, paint_stroke(ink, 4, boil))
        elif kind in ("vestido", "tunica", "camisola"):
            # ropa medieval: vestido largo de campesina (con delantal opcional), túnica larga oscura (médicos,
            # concejales) o camisola corta con cinturón (campesinos)
            low = hy + {"vestido": 205, "tunica": 215, "camisola": 70}[kind] * self.height
            wl = {"vestido": 96, "tunica": 92, "camisola": 74}[kind]
            p = skia.Path()
            p.moveTo(nx - 50, ny + 2); p.cubicTo(nx - 66, ny + 70, hx - wl + 10, low - 90, hx - wl, low)
            p.quadTo(hx, low + 14, hx + wl, low); p.cubicTo(hx + wl - 10, low - 90, nx + 66, ny + 70, nx + 50, ny + 2)
            p.close()
            canvas.drawPath(p, paint_fill(c))
            canvas.save(); canvas.clipPath(p, doAntiAlias=True)
            for k in range(-2, 3):                      # pliegues
                canvas.drawLine(hx + k * 30, hy + 10, hx + k * 40, low, paint_stroke(shade(c, -0.22), 4))
            if kind in ("camisola", "tunica"):
                canvas.drawRect(skia.Rect.MakeLTRB(hx - 120, hy - 28, hx + 120, hy - 10), paint_fill(shade(c, -0.45)))
            if kind == "vestido":
                v_ = skia.Path(); v_.moveTo(nx - 30, ny + 2); v_.quadTo(nx, ny + 40, nx + 30, ny + 2)
                canvas.drawPath(v_, paint_fill(shade(c, -0.3)))
            canvas.restore()
            canvas.drawPath(p, paint_stroke(ink, 6, boil))
            if c2 is not None and not self.silhouette:   # delantal
                ap = skia.Path(); ap.moveTo(hx - 58, hy - 40); ap.lineTo(hx + 58, hy - 40)
                ap.lineTo(hx + 70, low - 30); ap.quadTo(hx, low - 18, hx - 70, low - 30); ap.close()
                canvas.drawPath(ap, paint_fill(c2)); canvas.drawPath(ap, paint_stroke(ink, 5, boil))
                canvas.drawLine(hx - 64, hy - 40, hx + 64, hy - 40, paint_stroke(shade(c2, -0.25), 8))
        elif kind in ("kimono", "kesa", "haori"):
            # Japón: kimono largo con cuello cruzado y obi; kesa = túnica de monje con manto ocre en diagonal;
            # haori = kimono oscuro de hombre con chaqueta corta encima
            low = hy + (205 if kind != "haori" else 210) * self.height
            wl = 84
            p = skia.Path()
            p.moveTo(nx - 52, ny + 2); p.cubicTo(nx - 64, ny + 70, hx - wl + 8, low - 90, hx - wl, low)
            p.lineTo(hx + wl, low); p.cubicTo(hx + wl - 8, low - 90, nx + 64, ny + 70, nx + 52, ny + 2); p.close()
            canvas.drawPath(p, paint_fill(c))
            canvas.save(); canvas.clipPath(p, doAntiAlias=True)
            canvas.drawLine(nx - 20, ny + 40, hx + 40, low, paint_stroke(shade(c, -0.3), 5))      # traslape
            for k in (-1, 1):
                canvas.drawLine(hx + k * 44, hy + 20, hx + k * 54, low, paint_stroke(shade(c, -0.2), 4))
            if kind == "kimono" and c2 is not None:     # obi
                canvas.drawRect(skia.Rect.MakeLTRB(hx - 120, hy - 70, hx + 120, hy - 6), paint_fill(c2))
                canvas.drawLine(hx - 120, hy - 70, hx + 120, hy - 70, paint_stroke(ink, 5))
                canvas.drawLine(hx - 120, hy - 6, hx + 120, hy - 6, paint_stroke(ink, 5))
                canvas.drawLine(hx - 120, hy - 38, hx + 120, hy - 38, paint_stroke(shade(c2, -0.3), 4))
            if kind == "haori":
                hk = c2 if c2 is not None else shade(c, -0.35)
                hp = skia.Path(); hp.moveTo(nx - 56, ny); hp.lineTo(nx - 8, ny); hp.lineTo(hx - 10, hy + 70)
                hp.lineTo(hx - 92, hy + 70); hp.close()
                hp.moveTo(nx + 56, ny); hp.lineTo(nx + 8, ny); hp.lineTo(hx + 10, hy + 70); hp.lineTo(hx + 92, hy + 70); hp.close()
                canvas.drawPath(hp, paint_fill(hk)); canvas.drawPath(hp, paint_stroke(ink, 5))
                canvas.drawCircle(hx - 4, hy - 30, 6, paint_fill(0xFFE9D9B5)); canvas.drawCircle(hx + 12, hy - 30, 6, paint_fill(0xFFE9D9B5))
            if kind == "kesa":
                kc = c2 if c2 is not None else 0xFFB8862E
                kp = skia.Path(); kp.moveTo(nx + 40, ny - 4); kp.lineTo(nx + 70, ny + 30); kp.lineTo(hx - 10, hy + 120)
                kp.lineTo(hx - 120, hy + 120); kp.lineTo(hx - 120, hy - 10); kp.close()
                canvas.drawPath(kp, paint_fill(kc))
                for k in range(1, 4):
                    canvas.drawLine(hx - 120, hy - 10 + k * 32, nx + 40 + k * 4, ny + k * 40, paint_stroke(shade(kc, -0.3), 4))
                canvas.drawPath(kp, paint_stroke(ink, 5))
            canvas.restore()
            canvas.drawPath(p, paint_stroke(ink, 6, boil))
            # cuello cruzado (izquierda sobre derecha) con el cuello blanco interior
            cp = skia.Path(); cp.moveTo(nx - 34, ny + 2); cp.lineTo(nx + 10, ny + 66); cp.moveTo(nx + 34, ny + 2); cp.lineTo(nx - 6, ny + 52)
            canvas.drawPath(cp, paint_stroke(0xFFEDE6D6, 14)); canvas.drawPath(cp, paint_stroke(ink, 4))
        elif kind == "gakuran":
            # uniforme escolar japonés (1918): chaqueta negra de cuello alto con botones dorados
            low = hy + 30
            p = skia.Path()
            p.moveTo(nx - 56, ny + 2); p.cubicTo(nx - 72, ny + 60, hx - 70, low - 40, hx - 64, low)
            p.lineTo(hx + 64, low); p.cubicTo(hx + 70, low - 40, nx + 72, ny + 60, nx + 56, ny + 2); p.close()
            canvas.drawPath(p, paint_fill(c)); canvas.drawPath(p, paint_stroke(ink, 6, boil))
            canvas.drawRect(skia.Rect.MakeXYWH(nx - 34, ny - 6, 68, 22), paint_fill(c)); canvas.drawRect(skia.Rect.MakeXYWH(nx - 34, ny - 6, 68, 22), paint_stroke(ink, 4))
            canvas.drawLine(nx, ny + 14, hx, low, paint_stroke(shade(c, 0.25), 3))
            for k in range(5):
                yy = ny + 30 + (low - ny - 40) * k / 4
                canvas.drawCircle(lerp(nx, hx, k / 4) + 10, yy, 7, paint_fill(0xFFE5A92C)); canvas.drawCircle(lerp(nx, hx, k / 4) + 10, yy, 7, paint_stroke(ink, 3))
        elif kind == "parka":
            low = hy + 18
            p = skia.Path()
            p.moveTo(nx - 58, ny + 2); p.cubicTo(nx - 76, ny + 60, hx - 74, low - 40, hx - 66, low)
            p.lineTo(hx + 66, low); p.cubicTo(hx + 74, low - 40, nx + 76, ny + 60, nx + 58, ny + 2); p.close()
            canvas.drawPath(p, paint_fill(c))
            canvas.save(); canvas.clipPath(p, doAntiAlias=True)
            for k in range(1, 5):
                y = ny + (hy - ny) * k / 5
                canvas.drawLine(hx - 90, y, hx + 90, y + 6, paint_stroke(shade(c, -0.25), 4))
            canvas.drawLine(nx, ny + 4, hx, low, paint_stroke(shade(c, -0.4), 5))
            canvas.restore()
            canvas.drawPath(p, paint_stroke(ink, 6, boil))

    def _hair(self, canvas, layer, front, boil, t):
        """Cabello largo y lacio. layer: back (detrás del cuerpo), front (flequillo y mechones), espalda."""
        kind, _, col = (self.hair + ":").partition(":")
        col = int(col.strip("#:") or "16131A", 16) | 0xFF000000 if col.strip(":") else 0xFF16131A
        if self.silhouette:
            col = PALETTE["sombra"]
        hl = argb(shade(col, 0.6), 0.35)
        sway = math.sin(t * 1.3 + self.seed) * 4
        off = 0 if front else -26            # de perfil el cabello cae hacia la nuca
        if kind in ("corto", "moño", "corto_h"):
            self._hair_jp(canvas, layer, kind, col, hl, front, boil, sway, off)
            return
        if layer in ("back", "espalda"):
            L = 185 if layer == "back" else 200
            p = skia.Path()
            p.moveTo(-118 + off, -20)
            p.cubicTo(-130 + off, -120, 130 + off, -120, 118 + off, -20)
            p.cubicTo(126 + off, 80, 120 + off + sway, 170, 104 + off + sway, L)
            # puntas desiguales
            n = 7
            for i in range(n + 1):
                x = 104 + off + sway - (208 * i / n)
                y = L + (14 if i % 2 else -6)
                p.lineTo(x, y)
            p.cubicTo(-122 + off + sway, 170, -128 + off, 80, -118 + off, -20)
            p.close()
            if self.rim:
                canvas.drawPath(p, paint_stroke(self.rim, 14, boil))
            canvas.drawPath(p, paint_fill(col))
            canvas.drawPath(p, paint_stroke(self._ink(), 7, boil))
            if layer == "espalda":
                # brillo y mechones vistos desde atrás
                for k in (-60, -18, 26, 66):
                    q = skia.Path()
                    q.moveTo(k * 0.6 + off, -88)
                    q.quadTo(k * 1.05 + off, 60, k + off + sway, L - 30)
                    canvas.drawPath(q, paint_stroke(argb(shade(col, -0.4), 0.8), 4))
                canvas.drawOval(skia.Rect.MakeXYWH(-70 + off, -92, 90, 30), paint_fill(hl))
            return
        # front: flequillo recto + dos mechones que enmarcan la cara
        p = skia.Path()
        p.moveTo(-112, -6)
        p.cubicTo(-122, -112, 122, -112, 112, -6)
        if front:
            p.lineTo(98, -40)
            for i in range(9):
                x = 98 - 196 * (i + 1) / 9
                p.lineTo(x + 8, -58 + (6 if i % 2 else 0))
                p.lineTo(x, -64 + (8 if i % 2 else 0))
            p.lineTo(-98, -40)
        else:
            p.lineTo(110, -52)
            p.quadTo(30, -70, -40, -40)
            p.lineTo(-104, 10)
        p.close()
        canvas.drawPath(p, paint_fill(col))
        canvas.drawPath(p, paint_stroke(self._ink(), 7, boil))
        canvas.drawOval(skia.Rect.MakeXYWH(-64, -92, 80, 22), paint_fill(hl))
        if front:
            for sgn in (-1, 1):
                q = skia.Path()
                q.moveTo(sgn * 112, -40)
                q.cubicTo(sgn * 126, 30, sgn * (118 + sway), 90, sgn * (100 + sway), 150)
                q.lineTo(sgn * (78 + sway), 146)
                q.cubicTo(sgn * 96, 80, sgn * 98, 20, sgn * 86, -38)
                q.close()
                canvas.drawPath(q, paint_fill(col))
                canvas.drawPath(q, paint_stroke(self._ink(), 6, boil))

    def _hair_jp(self, canvas, layer, kind, col, hl, front, boil, sway, off):
        """corto: melena a la barbilla con flequillo recto (niña). moño: peinado recogido con moño y raya.
        corto_h: pelo corto de hombre."""
        ink = self._ink()
        if layer in ("back", "espalda"):
            if kind == "corto":
                L = 92
                p = skia.Path(); p.moveTo(-120 + off, -10)
                p.cubicTo(-132 + off, -130, 132 + off, -130, 120 + off, -10)
                p.cubicTo(124 + off, 40, 120 + off + sway, 70, 116 + off + sway, L)
                p.lineTo(-116 + off + sway, L)
                p.cubicTo(-120 + off + sway, 70, -124 + off, 40, -120 + off, -10); p.close()
                canvas.drawPath(p, paint_fill(col)); canvas.drawPath(p, paint_stroke(ink, 7, boil))
            elif kind == "moño":
                bx = 0 if front else -40
                canvas.drawCircle(bx, -112, 46, paint_fill(col)); canvas.drawCircle(bx, -112, 46, paint_stroke(ink, 7, boil))
                canvas.drawLine(bx - 70, -140, bx + 64, -96, paint_stroke(0xFFB8893A, 7))     # kanzashi
                canvas.drawCircle(bx + 64, -96, 9, paint_fill(0xFFB8893A)); canvas.drawCircle(bx + 64, -96, 9, paint_stroke(ink, 3))
            if layer == "espalda":
                p = skia.Path(); p.moveTo(-112, 0); p.cubicTo(-124, -118, 124, -118, 112, 0)
                lo = {"corto": 40, "corto_h": 62}.get(kind, 10)          # de espaldas el pelo tapa la nuca
                p.cubicTo(114, lo, -114, lo, -112, 0); p.close()
                canvas.drawPath(p, paint_fill(col)); canvas.drawPath(p, paint_stroke(ink, 7, boil))
            return
        p = skia.Path()
        if kind == "corto":
            p.moveTo(-114, -2); p.cubicTo(-124, -114, 124, -114, 114, -2)
            if front:
                p.lineTo(96, -44); p.lineTo(-96, -44)
            else:
                p.lineTo(110, -50); p.quadTo(30, -64, -40, -38); p.lineTo(-104, 10)
            p.close()
        elif kind == "moño":
            p.moveTo(-112, -4); p.cubicTo(-122, -112, 122, -112, 112, -4)
            if front:
                p.quadTo(70, -78, 6, -82); p.quadTo(-70, -78, -112, -4)
            else:
                p.quadTo(60, -80, -20, -70); p.lineTo(-104, 0)
            p.close()
        else:   # corto_h
            p.moveTo(-108, -24); p.cubicTo(-118, -120, 118, -120, 108, -24)
            if front:
                p.quadTo(60, -70, 10, -66); p.quadTo(-50, -64, -108, -24)
            else:
                p.quadTo(40, -76, -30, -60); p.lineTo(-100, -10)
            p.close()
        canvas.drawPath(p, paint_fill(col)); canvas.drawPath(p, paint_stroke(ink, 7, boil))
        canvas.drawOval(skia.Rect.MakeXYWH(-64, -94, 80, 22), paint_fill(hl))
        if kind == "corto" and front:
            for sgn in (-1, 1):
                q = skia.Path(); q.moveTo(sgn * 114, -30)
                q.cubicTo(sgn * 126, 20, sgn * (120 + sway), 60, sgn * (114 + sway), 92)
                q.lineTo(sgn * (88 + sway), 92); q.cubicTo(sgn * 98, 50, sgn * 98, 10, sgn * 90, -34); q.close()
                canvas.drawPath(q, paint_fill(col)); canvas.drawPath(q, paint_stroke(ink, 6, boil))

    def _ink(self):
        return PALETTE["sombra"] if self.silhouette else INK

    def _hand(self, canvas, p):
        r = 15
        if self.rim:
            canvas.drawCircle(p[0], p[1], r + 4, paint_fill(self.rim))
        canvas.drawCircle(p[0], p[1], r, paint_fill(self.color))
        canvas.drawCircle(p[0], p[1], r, paint_stroke(self._ink(), 5))
        if not self.silhouette:
            canvas.drawCircle(p[0] - 4, p[1] - 5, 4.5, paint_fill(argb(WHITE, 0.55 if self.style != "terror" else 0.25)))

    def _neckwear(self, canvas, neck, lean):
        canvas.save()
        canvas.translate(*neck)
        canvas.rotate(lean)
        kind, col = (self.neckwear + ":rojo").split(":")[:2]
        col = {"rojo": 0xFFE8384F, "azul": 0xFF2F6BFF, "negro": 0xFF222222, "verde": 0xFF22A35A,
               "dorado": 0xFFF2B630}.get(col, 0xFFE8384F)
        if kind == "corbata":
            pth = skia.Path()
            pth.moveTo(0, 6); pth.lineTo(-11, 22); pth.lineTo(-6, 85); pth.lineTo(0, 98)
            pth.lineTo(6, 85); pth.lineTo(11, 22); pth.close()
            canvas.drawPath(pth, paint_fill(col)); canvas.drawPath(pth, paint_stroke(INK, 4))
        elif kind == "moño":
            pth = skia.Path()
            pth.moveTo(0, 14); pth.lineTo(-26, 0); pth.lineTo(-26, 28); pth.close()
            pth.moveTo(0, 14); pth.lineTo(26, 0); pth.lineTo(26, 28); pth.close()
            canvas.drawPath(pth, paint_fill(col)); canvas.drawPath(pth, paint_stroke(INK, 4))
            canvas.drawCircle(0, 14, 7, paint_fill(col)); canvas.drawCircle(0, 14, 7, paint_stroke(INK, 4))
        elif kind == "bufanda":
            r = skia.Rect.MakeXYWH(-34, 0, 68, 22)
            canvas.drawRoundRect(r, 10, 10, paint_fill(col)); canvas.drawRoundRect(r, 10, 10, paint_stroke(INK, 4))
            tail = skia.Rect.MakeXYWH(-30, 14, 18, 52)
            canvas.drawRoundRect(tail, 7, 7, paint_fill(col)); canvas.drawRoundRect(tail, 7, 7, paint_stroke(INK, 4))
        canvas.restore()

    # ---------- cabeza
    @staticmethod
    def head_path(W=104, Hh=94, n=2.7):
        pts = []
        N = 96
        for i in range(N):
            a = 2 * math.pi * i / N
            c, s = math.cos(a), math.sin(a)
            x = W * math.copysign(abs(c) ** (2 / n), c)
            y = Hh * math.copysign(abs(s) ** (2 / n), s)
            if y > 0:   # barbilla un poco más angosta
                x *= 1 - 0.10 * (y / Hh) ** 2
            else:       # coronilla ligeramente más ancha
                x *= 1 + 0.03 * (-y / Hh)
            pts.append((x, y))
        p = skia.Path()
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        p.close()
        return p

    def _head(self, canvas, P, boil, front, t):
        head = self.head_path()
        col = self.color
        if self.rim:
            canvas.drawPath(head, paint_stroke(self.rim, 16, boil))
        # relleno + sombreado cel
        canvas.drawPath(head, paint_fill(col))
        if not self.silhouette:
            canvas.save()
            canvas.clipPath(head, doAntiAlias=True)
            if self.light == "abajo":      # iluminado desde abajo (linterna / fogata)
                canvas.drawOval(skia.Rect.MakeXYWH(-140, -170, 280, 190), paint_fill(shade(col, -0.45)))
                canvas.drawOval(skia.Rect.MakeXYWH(-70, 40, 140, 70), paint_fill(argb(0xFFFFF1C9, 0.35)))
            else:
                canvas.drawOval(skia.Rect.MakeXYWH(-40, 20, 200, 140), paint_fill(shade(col, -0.18 if self.style != "terror" else -0.3)))
                canvas.drawOval(skia.Rect.MakeXYWH(-88, -82, 70, 44), paint_fill(argb(WHITE, 0.45 if self.style != "terror" else 0.22)))
                if self.style != "terror":
                    canvas.drawOval(skia.Rect.MakeXYWH(-80, -36, 18, 18), paint_fill(argb(WHITE, 0.3)))
            canvas.restore()
        canvas.drawPath(head, paint_stroke(self._ink(), 8, boil))
        if self.espalda:                        # de espaldas: nunca rasgos (sin cabello: sólo nuca y sombrero)
            if not self.hair:
                canvas.drawOval(skia.Rect.MakeXYWH(-70, -90, 140, 70), paint_fill(argb(shade(col, -0.5), 0.9)))
            if self.hat:
                from props import draw_hat
                draw_hat(canvas, self.hat, t)
            return

        # sombrero detrás (ala trasera) no necesario; accesorios encima
        fx = 0 if front else 20          # rasgos desplazados hacia donde mira
        es = P["eye_scale"]
        erx, ery = 25 * es, 35 * es
        ey = -12
        eyes = [(fx - erx + 1, ey), (fx + erx - 1, ey)]
        fear = max(0.0, min(1.0, P.get("fear", 0.0)))
        if self.eyes in ("brillo", "ninguno"):
            # sólo dos ojos que brillan en la oscuridad ("ninguno": ojos perdidos en la sombra)
            for (ex, eyy) in (eyes if self.eyes == "brillo" else []):
                g = paint_fill(argb(0xFFFFF6D8, 0.55))
                g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
                canvas.drawOval(skia.Rect.MakeXYWH(ex - 16, eyy - 8, 32, 22), g)
                canvas.drawOval(skia.Rect.MakeXYWH(ex - 13, eyy - 5, 26, 14), paint_fill(0xFFFFFBEA))
            self._mouth(canvas, P, fx, 52) if P["mouth"] in ("scream", "grin_evil") else None
            if self.hat:
                from props import draw_hat
                draw_hat(canvas, self.hat, t)
            return
        # ojeras
        if self.ojeras:
            for (ex, eyy) in eyes:
                op = skia.Path()
                op.moveTo(ex - erx * 0.8, eyy + ery * 0.95)
                op.quadTo(ex, eyy + ery * 1.45, ex + erx * 0.8, eyy + ery * 0.95)
                canvas.drawPath(op, paint_stroke(argb(shade(col, -0.55), 0.55), 7))
        # cejas
        for i, (ex, _) in enumerate(eyes):
            sgn = -1 if i == 0 else 1
            by = ey - ery - 14 - P["brow"] * 14
            tilt = P["brow_tilt"] * 16 * sgn * -1
            bp = skia.Path()
            bp.moveTo(ex - 18, by + tilt * 0.5 * -sgn)
            bp.lineTo(ex + 18, by - tilt * 0.5 * -sgn)
            canvas.drawPath(bp, paint_stroke(INK, 10))
        # ojos
        lid = max(0.0, min(1.0, P["lid"]))
        ps = 1.0 - 0.62 * fear                       # pupilas se encogen con el miedo
        jx = math.sin(t * 61 + self.seed) * 2.2 * fear  # tiemblan
        jy = math.cos(t * 53 + self.seed) * 1.6 * fear
        for (ex, eyy) in eyes:
            r = skia.Rect.MakeXYWH(ex - erx, eyy - ery, 2 * erx, 2 * ery)
            if P.get("xeyes"):
                # ojos en X estilo caricatura (personaje desmayado)
                xp = paint_stroke(INK, 10)
                canvas.drawLine(ex - 17, eyy - 17, ex + 17, eyy + 17, xp)
                canvas.drawLine(ex + 17, eyy - 17, ex - 17, eyy + 17, xp)
                continue
            if self.eyes == "vacios":
                # cuencas negras con un punto de luz
                canvas.drawOval(r, paint_fill(0xFF07060B))
                px = ex + P["look_x"] * erx * 0.3
                py = eyy + P["look_y"] * ery * 0.3 + 6
                g = paint_fill(argb(0xFFFFFFFF, 0.5))
                g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6))
                canvas.drawCircle(px, py, 9, g)
                canvas.drawCircle(px, py, 4.5, paint_fill(0xFFFFFFFF))
                canvas.drawOval(r, paint_stroke(INK, 6))
                continue
            canvas.drawOval(r, paint_fill(WHITE if self.style != "terror" else 0xFFF4F1E8))
            canvas.save()
            canvas.clipRRect(skia.RRect.MakeOval(r), doAntiAlias=True)
            px = ex + P["look_x"] * erx * 0.42 + jx
            py = eyy + P["look_y"] * ery * 0.42 + 4 + jy
            pw, ph_ = 24 * ps, 30 * ps
            canvas.drawOval(skia.Rect.MakeXYWH(px - pw / 2, py - ph_ / 2, pw, ph_), paint_fill(INK))
            if fear < 0.6:
                canvas.drawCircle(px - 4 * ps, py - 7 * ps, 4.5 * ps, paint_fill(WHITE))
            if self.style == "terror":
                # venitas / borde sombreado del ojo
                vg = paint_stroke(argb(0xFF9A3B3B, 0.25 + 0.35 * fear), 2.5)
                canvas.drawLine(ex - erx, eyy + 4, ex - erx * 0.45, eyy + 1, vg)
                canvas.drawLine(ex + erx, eyy + 8, ex + erx * 0.5, eyy + 5, vg)
            if lid > 0:
                lr = skia.Rect.MakeXYWH(ex - erx - 2, eyy - ery - 2, 2 * erx + 4, (2 * ery + 4) * lid)
                canvas.drawRect(lr, paint_fill(shade(col, -0.05)))
                lp = skia.Path(); lp.moveTo(lr.left(), lr.bottom()); lp.lineTo(lr.right(), lr.bottom())
                canvas.drawPath(lp, paint_stroke(INK, 6))
            canvas.restore()
            canvas.drawOval(r, paint_stroke(INK, 6))

        # gafas
        if self.glasses:
            gp = paint_stroke(INK, 5)
            for (ex, eyy) in eyes:
                if self.glasses == "redondas":
                    canvas.drawCircle(ex, eyy + 4, 30, gp)
                elif self.glasses == "oscuras":
                    rr = skia.Rect.MakeXYWH(ex - 30, eyy - 14, 60, 36)
                    canvas.drawRoundRect(rr, 10, 10, paint_fill(0xEE15131F)); canvas.drawRoundRect(rr, 10, 10, gp)
                    canvas.drawLine(ex - 18, eyy - 6, ex - 6, eyy - 6, paint_stroke(argb(WHITE, 0.6), 4))

        # barba (con bigote del mismo color)
        if self.beard and not self.silhouette:
            bc = (int(str(self.beard).strip("#"), 16) | 0xFF000000) if isinstance(self.beard, str) else 0xFF5A4636
            bp = skia.Path()
            bp.moveTo(fx - 100, -4)
            bp.cubicTo(fx - 104, 72, fx - 52, 132, fx, 134)
            bp.cubicTo(fx + 52, 132, fx + 104, 72, fx + 100, -4)
            bp.cubicTo(fx + 84, 34, fx + 58, 70, fx, 76)
            bp.cubicTo(fx - 58, 70, fx - 84, 34, fx - 100, -4)
            bp.close()
            canvas.drawPath(bp, paint_fill(bc))
            canvas.drawPath(bp, paint_stroke(self._ink(), 6, boil))
            for k in (-40, -14, 14, 40):
                canvas.drawLine(fx + k, 92, fx + k * 1.1, 118, paint_stroke(shade(bc, -0.35), 4))
            mp = skia.Path()
            mp.moveTo(fx, 34)
            mp.cubicTo(fx - 22, 24, fx - 50, 34, fx - 52, 50)
            mp.cubicTo(fx - 34, 44, fx - 16, 46, fx, 42)
            mp.cubicTo(fx + 16, 46, fx + 34, 44, fx + 52, 50)
            mp.cubicTo(fx + 50, 34, fx + 22, 24, fx, 34)
            canvas.drawPath(mp, paint_fill(bc))
            canvas.drawPath(mp, paint_stroke(self._ink(), 4, boil))

        # bigote
        my = 46
        if self.mustache:
            mp = skia.Path()
            mp.moveTo(fx, my - 6)
            mp.cubicTo(fx - 20, my - 22, fx - 52, my - 6, fx - 50, my + 6)
            mp.cubicTo(fx - 36, my - 2, fx - 18, my + 4, fx, my - 2)
            mp.cubicTo(fx + 18, my + 4, fx + 36, my - 2, fx + 50, my + 6)
            mp.cubicTo(fx + 52, my - 6, fx + 20, my - 22, fx, my - 6)
            canvas.drawPath(mp, paint_fill(INK))

        # boca
        self._mouth(canvas, P, fx, 62 if (self.mustache or self.beard) else 52)

        # sombra sobre el rostro (nadie sabe cómo era): tapa ojos y nariz
        if self.face_shadow > 0:
            canvas.save()
            canvas.clipPath(head, doAntiAlias=True)
            a = int(255 * min(1.0, self.face_shadow))
            sh = skia.Paint(AntiAlias=True)
            sh.setShader(skia.GradientShader.MakeLinear(
                [(0, -130), (0, 110)], [(a << 24) | 0x05060A, (a << 24) | 0x05060A, (int(a * 0.6) << 24) | 0x05060A,
                                        0x0005060A], [0.0, 0.62, 0.76, 0.92]))
            canvas.drawRect(skia.Rect.MakeLTRB(-160, -200, 160, 160), sh)
            canvas.restore()
            canvas.drawPath(head, paint_stroke(self._ink(), 8, boil))
            if self.glasses:      # sólo el brillo de los lentes asoma en la sombra
                for (ex, eyy) in eyes:
                    canvas.drawCircle(ex, eyy + 4, 30, paint_stroke(0xFF3A4152, 4))
                    gl = skia.Path(); gl.addArc(skia.Rect.MakeXYWH(ex - 22, eyy - 18, 44, 44), 200, 60)
                    canvas.drawPath(gl, paint_stroke(argb(WHITE, 0.75), 4))

        # sombrero
        if self.hat:
            from props import draw_hat
            draw_hat(canvas, self.hat, t)

    def _mouth(self, canvas, P, fx, my):
        m = P["mouth"]
        o = max(0.0, min(1.0, P.get("mouth_open", 0)))
        st = paint_stroke(INK, 6)
        if m == "none":
            return
        if m == "scream":
            h = 40 + 30 * o
            p = skia.Path()
            p.moveTo(fx - 20, my - 8)
            p.cubicTo(fx - 30, my + h * 0.5, fx - 12, my + h, fx, my + h)
            p.cubicTo(fx + 12, my + h, fx + 30, my + h * 0.5, fx + 20, my - 8)
            p.quadTo(fx, my - 16, fx - 20, my - 8)
            canvas.drawPath(p, paint_fill(0xFF14070C))
            canvas.drawPath(p, paint_stroke(INK, 5))
            return
        if m == "grin_evil":
            p = skia.Path(); p.moveTo(fx - 44, my - 14); p.quadTo(fx, my + 34, fx + 44, my - 14); p.quadTo(fx, my + 8, fx - 44, my - 14)
            canvas.drawPath(p, paint_fill(0xFF14070C))
            for k in range(-3, 4):
                tp = skia.Path(); xx = fx + k * 11; yy = my + 6 - abs(k) * 3
                tp.moveTo(xx - 5, yy - 4); tp.lineTo(xx, yy + 9); tp.lineTo(xx + 5, yy - 4)
                canvas.drawPath(tp, paint_fill(0xFFF4F1E8))
            canvas.drawPath(p, paint_stroke(INK, 5))
            return
        if m == "talk" or (m == "o"):
            h = 6 + 26 * o
            w = 26 - 6 * o if m == "talk" else 22
            r = skia.Rect.MakeXYWH(fx - w / 2, my - h / 2, w, h)
            canvas.drawOval(r, paint_fill(0xFF3A1220))
            canvas.save(); canvas.clipRRect(skia.RRect.MakeOval(r), True)
            canvas.drawOval(skia.Rect.MakeXYWH(fx - w / 2, my + h * 0.1, w, h * 0.8), paint_fill(0xFFFF6F7D))
            canvas.restore()
            canvas.drawOval(r, paint_stroke(INK, 5))
        elif m == "smile":
            p = skia.Path(); p.moveTo(fx - 16, my - 4); p.quadTo(fx, my + 12, fx + 16, my - 4)
            canvas.drawPath(p, st)
        elif m == "grin":
            p = skia.Path(); p.moveTo(fx - 26, my - 8); p.lineTo(fx + 26, my - 8); p.quadTo(fx + 22, my + 24, fx, my + 24)
            p.quadTo(fx - 22, my + 24, fx - 26, my - 8); p.close()
            canvas.drawPath(p, paint_fill(0xFF3A1220))
            canvas.save(); canvas.clipPath(p, doAntiAlias=True)
            canvas.drawRect(skia.Rect.MakeXYWH(fx - 30, my - 10, 60, 10), paint_fill(WHITE))
            canvas.restore()
            canvas.drawPath(p, paint_stroke(INK, 5))
        elif m == "frown":
            p = skia.Path(); p.moveTo(fx - 16, my + 6); p.quadTo(fx, my - 10, fx + 16, my + 6)
            canvas.drawPath(p, st)
        elif m == "flat":
            canvas.drawLine(fx - 13, my, fx + 13, my, st)
        elif m == "smirk":
            p = skia.Path(); p.moveTo(fx - 14, my + 2); p.quadTo(fx + 6, my + 6, fx + 18, my - 8)
            canvas.drawPath(p, st)
        elif m == "grit":
            r = skia.Rect.MakeXYWH(fx - 24, my - 9, 48, 20)
            canvas.drawRoundRect(r, 6, 6, paint_fill(WHITE))
            for i in range(1, 4):
                canvas.drawLine(fx - 24 + i * 12, my - 9, fx - 24 + i * 12, my + 11, paint_stroke(INK, 3))
            canvas.drawLine(fx - 24, my + 1, fx + 24, my + 1, paint_stroke(INK, 3))
            canvas.drawRoundRect(r, 6, 6, paint_stroke(INK, 5))
        elif m == "wobble":
            p = skia.Path(); p.moveTo(fx - 22, my)
            for i in range(1, 7):
                p.lineTo(fx - 22 + i * 44 / 6, my + (-6 if i % 2 else 6))
            canvas.drawPath(p, st)

    def _emote(self, canvas, emote, neck, P):
        name, age = emote
        a = min(1.0, age / 0.25)
        sc = ease_out_back(a)
        bob = math.sin(age * 6) * 5
        canvas.save()
        canvas.translate(neck[0] + 95, neck[1] - 230 + bob)
        canvas.scale(sc, sc)
        canvas.rotate(12)
        if name == "!":
            canvas.drawRoundRect(skia.Rect.MakeXYWH(-11, -60, 22, 52), 10, 10, paint_fill(0xFFFF3B3B))
            canvas.drawRoundRect(skia.Rect.MakeXYWH(-11, -60, 22, 52), 10, 10, paint_stroke(INK, 5))
            canvas.drawCircle(0, 12, 11, paint_fill(0xFFFF3B3B)); canvas.drawCircle(0, 12, 11, paint_stroke(INK, 5))
        elif name == "?":
            p = skia.Path(); p.moveTo(-20, -40); p.cubicTo(-20, -72, 26, -72, 24, -42); p.cubicTo(22, -22, 0, -24, 0, 0)
            canvas.drawPath(p, paint_stroke(INK, 22)); canvas.drawPath(p, paint_stroke(0xFFFFC23A, 12))
            canvas.drawCircle(0, 22, 11, paint_fill(0xFFFFC23A)); canvas.drawCircle(0, 22, 11, paint_stroke(INK, 5))
        elif name == "sudor":
            canvas.rotate(-12)
            canvas.translate(-30, 80 + age * 30)
            p = skia.Path(); p.moveTo(0, -26); p.cubicTo(18, 0, 16, 18, 0, 18); p.cubicTo(-16, 18, -18, 0, 0, -26)
            canvas.drawPath(p, paint_fill(0xFF7FD6FF)); canvas.drawPath(p, paint_stroke(INK, 4))
        elif name == "corazon":
            p = skia.Path(); p.moveTo(0, 22); p.cubicTo(-40, -6, -24, -44, 0, -22); p.cubicTo(24, -44, 40, -6, 0, 22)
            canvas.drawPath(p, paint_fill(0xFFFF4F7B)); canvas.drawPath(p, paint_stroke(INK, 5))
        elif name == "$":
            canvas.drawCircle(0, 0, 32, paint_fill(0xFFFFC23A)); canvas.drawCircle(0, 0, 32, paint_stroke(INK, 5))
            f = skia.Font(skia.Typeface("DejaVu Sans", skia.FontStyle.Bold()), 44)
            canvas.drawString("$", -13, 15, f, paint_fill(0xFF7A5200))
        elif name == "enojo":
            for k in range(4):
                canvas.save(); canvas.rotate(k * 90)
                p = skia.Path(); p.moveTo(6, -26); p.quadTo(8, -8, 26, -6)
                canvas.drawPath(p, paint_stroke(0xFFE8263B, 9)); canvas.restore()
        elif name == "idea":
            canvas.drawCircle(0, -8, 26, paint_fill(0xFFFFE45C)); canvas.drawCircle(0, -8, 26, paint_stroke(INK, 5))
            canvas.drawRect(skia.Rect.MakeXYWH(-12, 16, 24, 14), paint_fill(0xFF9AA0B5))
            canvas.drawRect(skia.Rect.MakeXYWH(-12, 16, 24, 14), paint_stroke(INK, 4))
            for k in range(5):
                canvas.save(); canvas.rotate(-80 + k * 40)
                canvas.drawLine(0, -44, 0, -60, paint_stroke(0xFFFFC23A, 6)); canvas.restore()
        elif name == "zzz":
            f = skia.Font(skia.Typeface("DejaVu Sans", skia.FontStyle.Bold()), 34)
            for k in range(3):
                canvas.drawString("z", k * 18, -k * 24 - (age * 10 % 10), f, paint_fill(0xFF6E7BFF))
        elif name == "chispas":
            for k in range(3):
                canvas.save(); canvas.translate((k - 1) * 34, -abs(k - 1) * 18); sk = 0.6 + 0.2 * math.sin(age * 9 + k); canvas.scale(sk, sk)
                p = skia.Path(); p.moveTo(0, -22); p.quadTo(0, 0, 22, 0); p.quadTo(0, 0, 0, 22); p.quadTo(0, 0, -22, 0); p.quadTo(0, 0, 0, -22)
                canvas.drawPath(p, paint_fill(0xFFFFE45C)); canvas.drawPath(p, paint_stroke(INK, 4)); canvas.restore()
        canvas.restore()
