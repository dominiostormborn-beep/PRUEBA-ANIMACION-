"""Compone la prueba 3D: cuadros de three.js + grano + viñeta + título + capa de SFX -> MP4.

uso: python3 projects/pruebas3d/sf1969/componer.py <dir_cuadros> <salida.mp4>
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "engine"))
import sfx as SFX  # noqa: E402

W, H, FPS, DUR = 1080, 1920, 30, 10.0
src, out = sys.argv[1], sys.argv[2]
FONT = os.path.join(ROOT, "engine", "assets", "fonts", "Anton-Regular.ttf")

# viñeta
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.62)) ** 2)
VIG = (1.0 - 0.42 * np.clip(d - 0.45, 0, 1) ** 1.6)[..., None]


def titulo(t):
    """'SAN FRANCISCO · 1969' arriba, entra a 0.3 s y sale a 2.0 s."""
    a = min(1, max(0, (t - 0.3) / 0.35)) * min(1, max(0, (2.05 - t) / 0.3))
    if a <= 0:
        return None
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(lay)
    f1 = ImageFont.truetype(FONT, 92)
    f2 = ImageFont.truetype(FONT, 46)
    for txt, f, y in (("SAN FRANCISCO", f1, 250), ("—  1969  —", f2, 360)):
        w = dr.textlength(txt, font=f)
        x = (W * 0.85 - w) / 2 + W * 0.02
        dr.text((x, y), txt, font=f, fill=(244, 236, 220, int(255 * a)),
                stroke_width=4, stroke_fill=(10, 10, 16, int(200 * a)))
    sh = lay.filter(ImageFilter.GaussianBlur(10))
    return sh, lay


rng = np.random.default_rng(7)
# ---- audio
ev = [
    (1.7, "motor", -27), (4.5, "motor", -29),            # taxi que pasa y frena
    (4.3, "footsteps", -29), (5.6, "footsteps", -29),    # pasos del periodista
    (7.0, "click", -26),                                 # puerta del taxi
    (7.05, "thud", -22),                                 # sobresalto
]
amb = [(0, DUR, "city"), (0, DUR, "wind")]
y = SFX.mix(np.zeros(1), ev, DUR, amb, sfx_db=True, amb_db=-30)
SFX.write_wav(out + ".wav", y)
enc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
     "-i", "-", "-i", out + ".wav", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)


N = int(DUR * FPS)
for i in range(N):
    t = i / FPS
    im = Image.open(os.path.join(src, f"{i:04d}.png")).convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    tt = titulo(t)
    if tt:
        sh, lay = tt
        im = im.convert("RGBA")
        im.alpha_composite(Image.merge("RGBA", (*Image.new("RGB", (W, H), (0, 0, 0)).split(), sh.split()[3])))
        im.alpha_composite(lay)
        im = im.convert("RGB")
    a = np.asarray(im, dtype=np.float32) * VIG
    g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None] * 7.0
    a = np.clip(a + g, 0, 255).astype(np.uint8)
    # fundido de entrada/salida muy corto
    k = min(1.0, (i + 1) / 6, (N - i) / 8)
    if k < 1:
        a = (a * k).astype(np.uint8)
    enc.stdin.write(a.tobytes())
enc.stdin.close()
enc.wait()
os.remove(out + ".wav")
print("ok", out)
