"""Prueba "Gomitas 3D": une los cuadros de .r3d/pueblo con un ambiente bajo (viento, pasos, susto) -> prueba_gomitas3d.mp4"""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'engine'))
import sfx

DUR = 9.0
n = int(DUR * sfx.SR)
mixb = np.zeros(n)

def put(t, y, db):
    y = np.asarray(y, dtype=float)
    if y.ndim > 1: y = y.mean(axis=1)
    y = y / (np.max(np.abs(y)) + 1e-9) * 10 ** (db / 20)
    i = int(t * sfx.SR); j = min(n, i + len(y)); mixb[i:j] += y[:j - i]

put(0, sfx.wind(DUR), -29)
for k in range(6):                       # pasos de Toño (1.7 pasos/s) hasta que se detiene
    put(0.15 + k * 0.59, sfx.step(), -27)
put(4.35, sfx.whoosh(0.4, 200, 1800), -24)  # se asusta
put(4.4, sfx.boing(), -26)
put(6.0, sfx.footsteps(3, 0.45), -28)    # llega el policía
mixb = np.clip(mixb, -1, 1)
wav = os.path.join(HERE, 'amb.wav'); sfx.write_wav(wav, mixb)
out = os.path.join(HERE, 'prueba_gomitas3d.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(HERE, '.r3d/pueblo/%04d.png'), '-i', wav,
                '-vf', "noise=alls=5:allf=t,vignette=PI/5", '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium',
                '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
os.remove(wav)
print('listo', out)
