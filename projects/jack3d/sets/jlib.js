// Piezas comunes del Londres victoriano de 1888 (Jack el Destripador 3D).
// Ladrillo rojo oscuro, adoquines mojados, faroles de gas con luz ámbar, niebla amarillo-verdosa.
import { THREE, mat, emis, box, canvasTex, clamp, rng } from '/engine3d/lib/kit.js';
import { mergeGeometries } from '/engine3d/node_modules/three/examples/jsm/utils/BufferGeometryUtils.js';

// ------------------------------------------------------------------ texturas
export function brickTex(base = [92, 38, 30], seed = 1, { soot = 0.35, rep = [2, 2] } = {}) {
  const R = rng(seed);
  const t = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#2a2420'; g.fillRect(0, 0, w, h);                      // mortero oscuro
    const bh = 16, bw = 46;
    for (let r = 0; r * bh < h; r++) for (let c = -1; c * bw < w; c++) {
      const x = c * bw + (r % 2 ? bw / 2 : 0), y = r * bh, k = 0.7 + R() * 0.45;
      g.fillStyle = `rgb(${base[0] * k | 0},${base[1] * k | 0},${base[2] * k | 0})`; g.fillRect(x + 1.5, y + 1.5, bw - 3, bh - 3);
    }
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, `rgba(10,10,8,${soot})`); gr.addColorStop(0.5, 'rgba(10,10,8,0)'); gr.addColorStop(1, `rgba(10,10,8,${soot * 0.8})`);
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(20,18,14,${0.05 + R() * 0.12})`; g.fillRect(R() * w, R() * h, 4 + R() * 20, 30 + R() * 140); }   // churretes de hollín
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t;
}
export function cobbleTex(seed = 2, rep = [3, 3]) {
  const R = rng(seed);
  const t = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = '#121212'; g.fillRect(0, 0, w, h);
    for (let r = 0; r < 22; r++) for (let c = 0; c < 15; c++) {
      const x = c * 35 + (r % 2 ? 17 : 0) + R() * 3, y = r * 23.5 + R() * 2, k = 40 + R() * 38;
      g.fillStyle = `rgb(${k * 1.02 | 0},${k | 0},${k * 0.92 | 0})`;
      g.beginPath(); g.ellipse(x, y + 11, 15.5, 10, 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = 'rgba(255,240,200,0.10)'; g.beginPath(); g.ellipse(x - 3, y + 8, 8, 4, 0, 0, Math.PI * 2); g.fill();
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t;
}
// adoquín mojado: brilla con los faroles
export function cobbleMat(rep = [3, 3], seed = 2) {
  return new THREE.MeshStandardMaterial({ map: cobbleTex(seed, rep), roughness: 0.22, metalness: 0.35, color: 0xb8b0a0 });
}
export function brickMat(base, seed, rep) { return new THREE.MeshStandardMaterial({ map: brickTex(base, seed, { rep }), roughness: 0.9 }); }

// ------------------------------------------------------------------ farol de gas (poste de hierro + linterna de vidrio)
export function gasLamp({ height = 3.4, intensity = 14, distance = 13, color = 0xffc46a, light = true, bracket = false } = {}) {
  const g = new THREE.Group();
  const iron = mat(0x141614, { roughness: 0.5, metalness: 0.6 });
  if (!bracket) {
    g.add(box(0.26, 0.3, 0.26, iron, 0, 0.15, 0));
    const post = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.08, height - 0.3, 8), iron); post.position.y = 0.3 + (height - 0.3) / 2; post.castShadow = true; g.add(post);
    g.add(box(0.5, 0.04, 0.04, iron, 0, height - 0.55, 0));                    // travesaño para la escalera del farolero
  } else {
    const arm = box(0.7, 0.05, 0.05, iron, 0.35, height + 0.15, 0); g.add(arm);
  }
  const lx = bracket ? 0.7 : 0, ly = height + (bracket ? 0 : 0.05);
  const glassM = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: color, emissiveIntensity: 2.4, roughness: 0.3, transparent: true, opacity: 0.92 });
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.12, 0.42, 4, 1), glassM); glass.rotation.y = Math.PI / 4; glass.position.set(lx, ly + 0.21, 0); g.add(glass);
  const cap = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.2, 4), iron); cap.rotation.y = Math.PI / 4; cap.position.set(lx, ly + 0.52, 0); g.add(cap);
  g.add(box(0.06, 0.08, 0.06, iron, lx, ly + 0.66, 0));
  const flame = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), emis(0xfff0c0, 6)); flame.position.set(lx, ly + 0.18, 0); g.add(flame);
  // halo en la niebla
  const haloM = new THREE.SpriteMaterial({ map: glowTex(), color, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false });
  const halo = new THREE.Sprite(haloM); halo.scale.set(2.2, 2.2, 1); halo.position.set(lx, ly + 0.22, 0); g.add(halo);
  let pl = null;
  if (light) { pl = new THREE.PointLight(color, intensity, distance, 1.6); pl.position.set(lx, ly + 0.1, 0); g.add(pl); }
  const self = { group: g, light: pl, glass: glassM, flame, halo, base: intensity,
    set(k) { glassM.emissiveIntensity = 2.4 * k; flame.visible = k > 0.05; flame.material.emissiveIntensity = 6 * k; haloM.opacity = 0.55 * k; if (pl) pl.intensity = self.base * k; } };
  return self;
}
let _glow = null;
export function glowTex() {
  return _glow || (_glow = canvasTex(128, 128, (g, w, h) => { const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(0.2, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); }));
}
let _puff = null;
export function puffTex() {
  return _puff || (_puff = canvasTex(128, 128, (g, w, h) => { for (let i = 0; i < 14; i++) { const x = 30 + Math.random() * 68, y = 30 + Math.random() * 68, r = 18 + Math.random() * 28;
    const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,255,255,0.32)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); } }));
}

// ------------------------------------------------------------------ humo de chimeneas (sprites que suben y se abren)
export function smokeStacks(R, points, { color = 0x8a8a72, n = 7, rise = 1.2, opacity = 0.5 } = {}) {
  const grp = new THREE.Group(); const ps = [];
  for (const p of points) for (let i = 0; i < n; i++) {
    const m = new THREE.SpriteMaterial({ map: puffTex(), color, transparent: true, opacity, depthWrite: false });
    const s = new THREE.Sprite(m); grp.add(s); ps.push({ s, p, ph: i / n + R() * 0.1, dx: (R() - 0.5) * 0.6 });
  }
  grp.update = t => { for (const q of ps) { const k = (t * rise * 0.12 + q.ph) % 1;
    q.s.position.set(q.p.x + q.dx * k + k * 2.2, q.p.y + k * 6, q.p.z + k * 0.8); const sc = 0.8 + k * 4; q.s.scale.set(sc, sc, 1);
    q.s.material.opacity = (k < 0.15 ? k / 0.15 : 1 - (k - 0.15) / 0.85) * 0.5; } };
  return grp;
}

// ------------------------------------------------------------------ ciudad: hileras de casas adosadas fusionadas en pocas mallas
// rows: [{x, z0, z1, side: +1 (fachada mira a +X) | -1}] ; devuelve {group, chimneys: [Vector3]}
export function terraceRows(R, rows, { depth = 8.5, hMin = 8, hMax = 13 } = {}) {
  const acc = { b0: [], b1: [], b2: [], roof: [], chim: [], lit: [], dark: [], trim: [], door: [] };
  const chimneys = [];
  const put = (arr, geo, x, y, z, ry = 0) => { const m = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, 0)), new THREE.Vector3(1, 1, 1)); geo.applyMatrix4(m); arr.push(geo); };
  for (const r of rows) {
    let z = r.z0;
    while (z > r.z1) {
      const w = 4.6 + R() * 2.2, h = hMin + Math.floor(R() * 3) * 1.6 + R() * (hMax - hMin - 3), zc = z - w / 2;
      if (z - w < r.z1) break;
      const s = r.side, fx = r.x;                      // fx = línea de fachada; la casa se extiende hacia -s
      const cx = fx - s * depth / 2;
      const tone = ['b0', 'b1', 'b2'][Math.floor(R() * 3)];
      put(acc[tone], new THREE.BoxGeometry(depth, h, w - 0.06), cx, h / 2, zc);
      // tejado a dos aguas (cumbrera paralela a la calle)
      const prism = new THREE.CylinderGeometry(0.5, 0.5, 1, 3, 1); prism.rotateX(-Math.PI / 2);      // prisma triangular, cumbrera a lo largo de Z
      const rh = 1.4 + R() * 1.0, sy = rh / 0.75; prism.scale((depth + 0.3) / 0.866, sy, w - 0.02);
      put(acc.roof, prism, cx, h + 0.25 * sy, zc);
      // cornisa
      put(acc.trim, new THREE.BoxGeometry(0.25, 0.22, w - 0.06), fx + s * 0.05, h - 0.3, zc);
      // chimeneas en la medianera
      for (const dz of R() < 0.5 ? [w / 2 - 0.35] : [w / 2 - 0.35, -w / 2 + 0.35]) {
        const ch = 1.6 + R() * 1.2;
        put(acc.chim, new THREE.BoxGeometry(1.4, ch, 0.7), cx - s * (R() - 0.5) * 1.5, h + ch / 2 + 0.4, zc + dz);
        for (const k of [-0.4, 0, 0.4]) put(acc.chim, new THREE.CylinderGeometry(0.11, 0.13, 0.45, 6), cx + k, h + ch + 0.62, zc + dz);
        chimneys.push(new THREE.Vector3(cx, h + ch + 0.9, zc + dz));
      }
      // ventanas de guillotina por piso (algunas encendidas en ámbar)
      const floors = Math.max(2, Math.floor((h - 1.2) / 2.9));
      const nW = w > 5.8 ? 3 : 2;
      for (let f = 0; f < floors; f++) for (let k = 0; k < nW; k++) {
        if (f === 0 && k === 0) { put(acc.door, new THREE.BoxGeometry(0.12, 2.2, 1.0), fx + s * 0.02, 1.1, zc - w / 2 + 0.9); continue; }
        const wz = zc + (k - (nW - 1) / 2) * (w / nW), wy = 1.7 + f * 2.9;
        const lit = R() < (f === 0 ? 0.4 : 0.3);
        put(lit ? acc.lit : acc.dark, new THREE.BoxGeometry(0.1, 1.5, 0.85), fx + s * 0.02, wy, wz);
        put(acc.trim, new THREE.BoxGeometry(0.16, 0.1, 1.05), fx + s * 0.06, wy - 0.8, wz);
        put(acc.trim, new THREE.BoxGeometry(0.14, 0.14, 1.05), fx + s * 0.05, wy + 0.82, wz);
      }
      z -= w;
    }
  }
  const M = {
    b0: brickMat([96, 38, 30], 11, [2, 2]), b1: brickMat([74, 34, 28], 12, [2, 2]), b2: brickMat([110, 58, 40], 13, [2, 2]),
    roof: mat(0x3a4046, { roughness: 0.45, metalness: 0.25 }), chim: brickMat([80, 40, 32], 14, [1, 1]),
    lit: new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffa848, emissiveIntensity: 1.5 }),
    dark: mat(0x0c1014, { roughness: 0.1, metalness: 0.6 }), trim: mat(0x6a645a, { roughness: 0.8 }), door: mat(0x1a1410, { roughness: 0.7 }),
  };
  const g = new THREE.Group();
  for (const k in acc) if (acc[k].length) { const geo = mergeGeometries(acc[k], false); const m = new THREE.Mesh(geo, M[k]); m.castShadow = k !== 'lit'; m.receiveShadow = true; g.add(m); }
  return { group: g, chimneys };
}

// ------------------------------------------------------------------ carruaje de un caballo (hansom/berlina), mira a +Z
export function carriage({ color = 0x141618 } = {}) {
  const g = new THREE.Group();
  const body = mat(color, { roughness: 0.35, metalness: 0.3 }), wood = mat(0x2a1a10, { roughness: 0.7 }), brass = mat(0xb08a40, { roughness: 0.35, metalness: 0.8 });
  g.add(box(1.4, 1.2, 1.9, body, 0, 1.35, -0.4), box(1.5, 0.08, 2.0, body, 0, 2.0, -0.4), box(1.3, 0.12, 2.3, wood, 0, 0.75, -0.2));
  g.add(box(1.42, 0.5, 0.7, mat(0x0a0c10, { roughness: 0.05, metalness: 0.8 }), 0, 1.6, -0.4));              // ventanillas
  g.add(box(0.9, 0.1, 0.6, wood, 0, 1.95, 0.75), box(0.9, 0.5, 0.08, wood, 0, 2.2, 0.48));                    // pescante
  const wheels = [];
  for (const [x, z, r] of [[-0.78, -0.9, 0.62], [0.78, -0.9, 0.62], [-0.78, 0.65, 0.45], [0.78, 0.65, 0.45]]) {
    const wg = new THREE.Group(); wg.position.set(x, r, z);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(r - 0.03, 0.035, 6, 20), wood); rim.rotation.y = Math.PI / 2; wg.add(rim);
    for (let i = 0; i < 6; i++) { const sp = box(0.03, r * 2 - 0.08, 0.03, wood, 0, 0, 0, false); sp.rotation.x = i * Math.PI / 6; wg.add(sp); }
    g.add(wg); wheels.push({ g: wg, r });
  }
  const lamps = [];
  for (const x of [-0.78, 0.78]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.2, 0.14), emis(0xffc060, 2.5)); l.position.set(x, 1.85, 0.55); g.add(l); g.add(box(0.16, 0.05, 0.16, brass, x, 1.98, 0.55)); lamps.push(l); }
  // varas y caballo
  for (const x of [-0.42, 0.42]) g.add(box(0.05, 0.05, 2.4, wood, x, 1.0, 1.9));
  const horse = new THREE.Group(); horse.position.set(0, 0, 2.5); g.add(horse);
  const hM = mat(0x5a3e2a, { roughness: 0.5 });
  horse.add(box(0.55, 0.65, 1.6, hM, 0, 1.35, 0));
  const neck = box(0.35, 0.8, 0.35, hM, 0, 1.85, 0.72); neck.rotation.x = 0.55; horse.add(neck);
  const head = box(0.26, 0.3, 0.62, hM, 0, 2.15, 1.12); head.rotation.x = 0.7; horse.add(head);
  horse.add(box(0.08, 0.5, 0.1, mat(0x0a0806), 0, 2.0, 0.7));
  const legs = [];
  for (const [x, z] of [[-0.18, 0.6], [0.18, 0.6], [-0.18, -0.6], [0.18, -0.6]]) { const lg = new THREE.Group(); lg.position.set(x, 1.1, z); const l = box(0.13, 1.1, 0.13, hM, 0, -0.55, 0); lg.add(l); horse.add(lg); legs.push(lg); }
  const tail = box(0.1, 0.6, 0.1, mat(0x0a0806), 0, 1.3, -0.85); tail.rotation.x = -0.35; horse.add(tail);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return { group: g, wheels, legs, lamps,
    step(dist) { for (const w of wheels) w.g.rotation.x = dist / w.r; legs.forEach((l, i) => { l.rotation.x = 0.45 * Math.sin(dist * 2.4 + (i % 2 ? Math.PI : 0) + (i > 1 ? Math.PI / 2 : 0)); }); } };
}

// ------------------------------------------------------------------ muros de callejón (ladrillo con ventanas oscuras / encendidas)
export function alleyWall(R, len, h, { tone = [88, 36, 28], seed = 5, litProb = 0.2, side = 1 } = {}) {
  const g = new THREE.Group();
  g.add(box(0.6, h, len, brickMat(tone, seed, [len / 4, h / 4]), 0, h / 2, 0));
  const lit = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffa040, emissiveIntensity: 1.3 });
  const dark = mat(0x0a0c10, { roughness: 0.1, metalness: 0.6 }), trim = mat(0x5a544a);
  for (let z = -len / 2 + 1.5; z < len / 2 - 1; z += 2.6 + R() * 1.4) for (let y = 2.0; y < h - 1; y += 2.9) {
    if (R() < 0.25) continue;
    const L = R() < litProb;
    g.add(box(0.06, 1.3, 0.8, L ? lit : dark, side * 0.31, y, z, false), box(0.12, 0.08, 1.0, trim, side * 0.33, y - 0.7, z, false));
  }
  return g;
}

// charco: espejo oscuro sobre el adoquín
export function puddle(w, d) {
  const p = new THREE.Mesh(new THREE.CircleGeometry(1, 24), new THREE.MeshStandardMaterial({ color: 0x050607, roughness: 0.02, metalness: 0.95 }));
  p.scale.set(w, d, 1); p.rotation.x = -Math.PI / 2; p.position.y = 0.012; return p;
}
// reflejo ámbar alargado del farol sobre el adoquín mojado (plano aditivo suave, fijo)
let _pool = null;
export function lampPool(color = 0xffb860, w = 1.4, len = 5, k = 0.5) {
  _pool = _pool || canvasTex(128, 512, (g, W, H) => { const im = g.createImageData(W, H);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const dx = (x / W - 0.5) / 0.22, dy = (y / H - 0.5) / 0.32, i = (y * W + x) * 4;
      const a = Math.exp(-dx * dx - dy * dy) * (0.6 + 0.4 * Math.sin(y * 0.25) ** 2); im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = 255 * a | 0; }
    g.putImageData(im, 0, 0); });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, len), new THREE.MeshBasicMaterial({ map: _pool, color, transparent: true, opacity: k, blending: THREE.AdditiveBlending, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.y = 0.02; return m;
}

// ------------------------------------------------------------------ mano 3D low-poly (palma hacia abajo, dedos hacia -Z) con manga
// skin: color de piel o de guante; sleeve: color de la manga (null = sin manga); cuff: puño de camisa
export function hand3d({ skin = 0xd8a880, sleeve = 0x2a2620, cuff = 0xe8e2d0, curl = 0.35 } = {}) {
  const g = new THREE.Group();
  const sk = mat(skin, { roughness: 0.6 });
  const palm = new THREE.Mesh(new THREE.BoxGeometry(0.082, 0.026, 0.09), sk); palm.position.set(0, 0, 0); g.add(palm);
  const fingers = [];
  for (const [x, len] of [[-0.03, 0.07], [-0.01, 0.08], [0.01, 0.078], [0.03, 0.062]]) {
    const f = new THREE.Group(); f.position.set(x, 0, -0.045); g.add(f);
    const a = new THREE.Mesh(new THREE.CapsuleGeometry(0.0085, len * 0.5, 3, 6), sk); a.rotation.x = Math.PI / 2; a.position.z = -len * 0.28; f.add(a);
    const b = new THREE.Group(); b.position.z = -len * 0.55; f.add(b);
    const c = new THREE.Mesh(new THREE.CapsuleGeometry(0.008, len * 0.32, 3, 6), sk); c.rotation.x = Math.PI / 2; c.position.z = -len * 0.2; b.add(c);
    f.rotation.x = -curl * 0.5; b.rotation.x = -curl; fingers.push([f, b]);
  }
  const th = new THREE.Group(); th.position.set(-0.045, -0.004, -0.01); th.rotation.y = 0.7; g.add(th);
  const tm = new THREE.Mesh(new THREE.CapsuleGeometry(0.01, 0.045, 3, 6), sk); tm.rotation.x = Math.PI / 2; tm.position.z = -0.03; th.add(tm);
  if (sleeve !== null) {
    if (cuff !== null) { const cf = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.04, 0.05, 12), mat(cuff, { roughness: 0.8 })); cf.rotation.x = Math.PI / 2; cf.position.z = 0.07; g.add(cf); }
    const sl = new THREE.Mesh(new THREE.CylinderGeometry(0.046, 0.05, 0.4, 12), mat(sleeve, { roughness: 0.9 })); sl.rotation.x = Math.PI / 2; sl.position.z = 0.29; g.add(sl);
  }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  g.setCurl = k => { for (const [f, b] of fingers) { f.rotation.x = -k * 0.5; b.rotation.x = -k; } };
  return g;
}

// ------------------------------------------------------------------ escritura a mano ilegible (líneas de "cursiva" sin palabras reales)
export function scribble(g, x0, y0, x1, { size = 14, seed = 7, color = '#2a1a14', width = 2.2 } = {}) {
  const R = rng(seed);
  g.strokeStyle = color; g.lineWidth = width; g.lineCap = 'round'; g.lineJoin = 'round';
  let x = x0;
  while (x < x1 - size) {
    const wl = size * (2 + R() * 5);
    g.beginPath(); g.moveTo(x, y0);
    const end = Math.min(x1, x + wl);
    while (x < end) {
      const h = size * (0.45 + R() * 0.35) * (R() < 0.15 ? 2.0 : 1), st = size * (0.35 + R() * 0.25);
      g.bezierCurveTo(x + st * 0.2, y0 - h, x + st * 0.9, y0 - h, x + st * 0.6, y0 - h * 0.2);
      g.bezierCurveTo(x + st * 0.4, y0 + (R() < 0.12 ? size * 0.8 : 0), x + st * 1.0, y0 + 2, x + st * 1.2, y0);
      x += st;
    }
    g.stroke(); x += size * (0.7 + R() * 0.6);
  }
}
