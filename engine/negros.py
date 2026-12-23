"""REGLA "CERO PANTALLAS NEGRAS": revisa un video cuadro por cuadro buscando cuadros negros o casi negros.

  python3 engine/negros.py final.mp4 [--permitir 61.34-62.4] [--umbral 20] [--corregir]

- Mide el brillo medio (YAVG de ffmpeg signalstats, escala 0-255; el negro de video es 16) de cada cuadro
  y además corre blackdetect para reportar tramos negros.
- Un cuadro es "negro" si su YAVG < umbral, si más del 80 % de sus píxeles son casi negros, o si es una
  "caída" (mucho más negro que los cuadros vecinos, típico de transiciones), salvo dentro de los tramos permitidos (p. ej. el corte a negro
  final que pide el guion).
- Con --corregir: reemplaza cada cuadro negro por el cuadro bueno anterior (o el siguiente si no hay anterior),
  vuelve a codificar el video (el audio se copia tal cual) y lo revisa otra vez.
- Imprime el reporte: "frames negros encontrados: X, corregidos: X".
"""
import json
import os
import re
import subprocess
import sys

import numpy as np


def _probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate,nb_frames", "-of", "json", path], capture_output=True, text=True, check=True).stdout
    st = json.loads(out)["streams"][0]
    a, b = st["r_frame_rate"].split("/")
    return int(st["width"]), int(st["height"]), float(a) / float(b)


def brillo(path):
    """YAVG por cuadro (lista) con signalstats."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-",
                        "-an", "-f", "null", "-"], capture_output=True, text=True, check=True)
    return [float(m) for m in re.findall(r"lavfi\.signalstats\.YAVG=([0-9.]+)", p.stdout)]


def pct_negro(path, th=28):
    """% de píxeles casi negros (luma < th) por cuadro, con el filtro blackframe."""
    p = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf", f"blackframe=amount=0:threshold={th}", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    d = {int(a): float(b) for a, b in re.findall(r"frame:(\d+) pblack:(\d+)", p.stderr)}
    return [d.get(i, 0.0) for i in range(max(d) + 1)] if d else []


def tramos_negros(path):
    """Tramos negros según blackdetect (mín. 1 cuadro, píxel < 10 %)."""
    p = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf", "blackdetect=d=0.03:pix_th=0.10:pic_th=0.98", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", p.stderr)]


def revisar(path, permitir=(), umbral=20.0, max_pct=80.0):
    """Cuadro malo = brillo medio YAVG < umbral, o más de max_pct % del cuadro casi negro (fuera de lo permitido)."""
    w, h, fps = _probe(path)
    y = brillo(path)
    pb = pct_negro(path)
    pb += [0.0] * (len(y) - len(pb))
    ok = lambda i: any(a - 0.5 / fps <= i / fps <= b + 0.5 / fps for (a, b) in permitir)
    Y, P = np.array(y), np.array(pb)

    def caida(i):
        """Caída a negro entre escenas: el cuadro está mucho más negro que sus vecinos (±2-3 cuadros)."""
        # tiene que ser más negro que AMBOS lados: un corte a una toma oscura (pero legible) no es una caída
        izq = [k for k in (i - 3, i - 2) if k >= 0]
        der = [k for k in (i + 2, i + 3) if k < len(Y)]
        if not izq or not der:
            return False
        return (P[i] > 50 and P[i] - np.median(P[izq]) > 20 and P[i] - np.median(P[der]) > 20
                and Y[i] < 0.75 * min(np.median(Y[izq]), np.median(Y[der])))

    malos = [i for i, v in enumerate(y) if (v < umbral or pb[i] > max_pct or caida(i)) and not ok(i)]
    det = [(a, b) for (a, b) in tramos_negros(path) if not any(a >= pa - 0.05 and b <= pb + 0.05 for (pa, pb) in permitir)]
    return dict(fps=fps, w=w, h=h, n=len(y), yavg=y, pblack=pb, malos=malos, tramos=det, min=min(y) if y else None)


def corregir(path, malos, fps, w, h):
    """Reescribe el video reemplazando los cuadros malos por el bueno más cercano (anterior, si no el siguiente)."""
    malos = set(malos)
    tmp = path + ".fix.mp4"
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", f"{fps}", "-i", "-",
                            "-i", path, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-c:a", "copy", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    size = w * h * 3
    frames, ultimo_bueno, pendientes, i = [], None, 0, 0
    while True:
        buf = dec.stdout.read(size)
        if len(buf) < size:
            break
        if i in malos:
            if ultimo_bueno is not None:
                enc.stdin.write(ultimo_bueno)
            else:
                pendientes += 1                    # al inicio: se rellenan con el primer cuadro bueno
        else:
            for _ in range(pendientes):
                enc.stdin.write(buf)
            pendientes = 0
            ultimo_bueno = buf
            enc.stdin.write(buf)
        i += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    os.replace(tmp, path)


def main(path, permitir=(), umbral=20.0, fix=True):
    r = revisar(path, permitir, umbral)
    encontrados = len(r["malos"])
    corregidos = 0
    if encontrados:
        print(f"[negros] cuadros detectados: {[(i, round(i / r['fps'], 2)) for i in r['malos'][:40]]}")
    if encontrados and fix:
        corregir(path, r["malos"], r["fps"], r["w"], r["h"])
        r2 = revisar(path, permitir, umbral)
        corregidos = encontrados - len(r2["malos"])
        r = r2
    print(f"[negros] {os.path.basename(path)}: {r['n']} cuadros · brillo mínimo YAVG {r['min']:.1f} (umbral {umbral:.0f}) · "
          f"máx. % casi negro {max(r['pblack'] or [0]):.0f} · tramos permitidos por guion: {list(permitir) or 'ninguno'}")
    if r["malos"]:
        print(f"[negros] cuadros que siguen mal: {[(i, round(i / r['fps'], 2)) for i in r['malos'][:20]]}")
    if r["tramos"]:
        print(f"[negros] blackdetect fuera de lo permitido: {r['tramos']}")
    print(f"frames negros encontrados: {encontrados}, corregidos: {corregidos}")
    return encontrados, corregidos, r


if __name__ == "__main__":
    a = sys.argv[1:]
    perm = []
    if "--permitir" in a:
        for tr in a[a.index("--permitir") + 1].split(","):
            x, y = tr.split("-"); perm.append((float(x), float(y)))
    um = float(a[a.index("--umbral") + 1]) if "--umbral" in a else 20.0
    main(a[0], perm, um, fix="--corregir" in a)
