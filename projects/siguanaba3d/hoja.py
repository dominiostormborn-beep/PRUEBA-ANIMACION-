"""Hoja de personajes de La Siguanaba: render de sets/hoja.html (12 vistas) + rótulos -> hoja_siguanaba.png"""
import glob
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
NOMBRES = ["LA SIGUANABA: DE ESPALDAS", "PEINANDO SU CABELLO", "SU PERFIL Y SU SONRISA", "FORMA TENEBROSA",
           "CARA DE CABALLO", "LA CARCAJADA", "DE LADO", "EL HOMBRE (vuelve de una fiesta)",
           "EL HOMBRE HORRORIZADO", "\"ASIGUANADO\"", "LA ABUELA Y EL JOVEN", "LA GENTE DEL PUEBLO"]
W, H = 540, 760
tmp = tempfile.mkdtemp()
ps = [subprocess.Popen(["node", "engine3d/render.js", "projects/siguanaba3d/sets/hoja.html", tmp, "--fps", "1", "--dur", "12", "--w", str(W), "--h", str(H), "--only", r], cwd=ROOT, stdout=subprocess.DEVNULL)
      for r in ("0,1,2", "3,4,5", "6,7,8", "9,10,11")]
assert all(p.wait() == 0 for p in ps)
f = ImageFont.truetype(os.path.join(ROOT, "engine/assets/fonts/Anton-Regular.ttf") if os.path.exists(os.path.join(ROOT, "engine/assets/fonts/Anton-Regular.ttf")) else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
im = Image.new("RGB", (W * 4 + 50, (H + 60) * 3 + 20), "#171a2c")
d = ImageDraw.Draw(im)
for i, p in enumerate(sorted(glob.glob(tmp + "/*.png"))):
    x, y = 10 + (i % 4) * (W + 10), 10 + (i // 4) * (H + 60)
    im.paste(Image.open(p).convert("RGB"), (x, y))
    t = NOMBRES[i]
    d.text((x + W / 2 - d.textlength(t, font=f) / 2, y + H + 8), t, font=f, fill="#ffd23a" if i < 7 else "#f6f1e6")
im.save(os.path.join(HERE, "hoja_siguanaba.png"))
