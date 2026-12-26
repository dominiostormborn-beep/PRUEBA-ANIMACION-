// Piezas de los llanos: palma de moriche, casa de bahareque con techo de palma, lámpara de kerosén, río, pasto, luciérnagas, cama.
import { THREE, rng, canvasTex } from '/engine3d/lib/kit.js';
import { part, shell, glowSprite } from './pj.js';
export { V, ambiente, suelo, parche, cerca, plankTex, maleza, noiseTex, arbol } from '/projects/chupacabras3d/sets/comun.js';
import { V, plankTex } from '/projects/chupacabras3d/sets/comun.js';
const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.88, ...o });
const shadowAll = g => { g.traverse(o => { if (o.isMesh && o.material.side !== THREE.BackSide) { o.castShadow = true; o.receiveShadow = true; } }); return g; };

// ------------------------------------------------------------------ MORICHE: tronco recto y copa redonda de hojas en abanico
const fanTex = (() => { let t; return () => t || (t = (() => { const R = rng(3); const x = canvasTex(512, 512, (g, W, H) => { g.clearRect(0, 0, W, H); g.translate(W / 2, H * 0.52); g.lineCap = 'round';
  for (let i = 0; i < 46; i++) { const a = -Math.PI / 2 + (i / 45 - 0.5) * 5.0, L = W * (0.4 + R() * 0.08); g.strokeStyle = ['#5d8a34', '#77a544', '#4c7a2c', '#8fb550'][i % 4]; g.lineWidth = 13; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * L * 0.72, Math.sin(a) * L * 0.72); g.stroke(); g.lineWidth = 6; g.beginPath(); g.moveTo(Math.cos(a) * L * 0.7, Math.sin(a) * L * 0.7); g.quadraticCurveTo(Math.cos(a) * L * 0.9, Math.sin(a) * L * 0.9, Math.cos(a) * L, Math.sin(a) * L + 14); g.stroke(); } });
  x.format = THREE.RGBAFormat; return x; })()); })();
const trunkTex = (() => { let t; return () => t || (t = (() => { const x = canvasTex(64, 512, (c, W, H) => { c.fillStyle = '#8c7a62'; c.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 16) { c.fillStyle = 'rgba(50,38,26,0.55)'; c.fillRect(0, y, W, 4); c.fillStyle = 'rgba(255,240,210,0.16)'; c.fillRect(0, y + 5, W, 3); } }); return x; })()); })();
export function morichal(R, spots) {                        // spots: [x, z, alto]
  const g = new THREE.Group(), n = spots.length, K = 26;
  const tg = new THREE.CylinderGeometry(0.15, 0.21, 1, 9); tg.translate(0, 0.5, 0); const tr = new THREE.InstancedMesh(tg, M(0xffffff, { map: trunkTex() }), n);
  const lg = new THREE.PlaneGeometry(2.3, 2.3, 4, 4); { const p = lg.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, -(x * x + Math.max(0, y) ** 2) * 0.16); } lg.computeVertexNormals(); }
  const lf = new THREE.InstancedMesh(lg, new THREE.MeshStandardMaterial({ map: fanTex(), alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.75 }), n * K);
  const sg = new THREE.CylinderGeometry(0.022, 0.034, 1, 5); sg.translate(0, 0.5, 0); const st = new THREE.InstancedMesh(sg, M(0x7a9a48), n * K);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), s = V(1, 1, 1), up = V(0, 1, 0), z = V(0, 0, 1), col = new THREE.Color(); let j = 0;
  spots.forEach(([x, zz, h], i) => { q.setFromAxisAngle(up, R() * 6); tr.setMatrixAt(i, m4.compose(V(x, 0, zz), q, s.set(1, h, 1)));
    for (let k = 0; k < K; k++) { const a = k * 2.4 + R() * 0.3, dry = k > K - 6, el = dry ? -0.85 - R() * 0.3 : 1.35 - (k / (K - 6)) * 1.75 + R() * 0.15; const d = V(Math.cos(a) * Math.cos(el), Math.sin(el), Math.sin(a) * Math.cos(el)); const L = dry ? 0.7 : 1.15 + R() * 0.35; const c = V(x, h, zz);
      q.setFromUnitVectors(up, d); st.setMatrixAt(j, m4.compose(c, q, s.set(1, L, 1)));
      const side = V(-Math.sin(a), 0, Math.cos(a)), nrm = V().crossVectors(side, d).normalize(); const mm = new THREE.Matrix4().makeBasis(side, d, nrm); q.setFromRotationMatrix(mm); const sc = (dry ? 0.7 : 0.9 + R() * 0.25); lf.setMatrixAt(j, m4.compose(c.clone().addScaledVector(d, L + 0.1), q, s.set(sc, sc, sc)));
      col.set(dry ? 0xb8904a : 0xffffff).multiplyScalar(0.85 + R() * 0.3); lf.setColorAt(j, col); j++; } });
  for (const o of [tr, lf, st]) { o.castShadow = o.receiveShadow = true; o.instanceMatrix.needsUpdate = true; o.frustumCulled = false; g.add(o); } return g;
}

// ------------------------------------------------------------------ BAHAREQUE: barro sobre caña, con trozos caídos que dejan ver el entramado
export function barroTex(seed = 4, base = '#d9a566', cañas = 7) {
  const r = rng(seed); const t = canvasTex(1024, 512, (g, W, H) => { g.fillStyle = base; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '120,70,30' : '255,226,170'},${0.05 + r() * 0.1})`; g.beginPath(); g.ellipse(r() * W, r() * H, 10 + r() * 60, 6 + r() * 26, r() * 3, 0, 7); g.fill(); }
    for (let i = 0; i < 1800; i++) { g.strokeStyle = `rgba(${r() < 0.5 ? '90,54,24' : '255,236,190'},${r() * 0.35})`; g.lineWidth = 1.4; const x = r() * W, y = r() * H, a = r() * 3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 9, y + Math.sin(a) * 9); g.stroke(); }
    for (let i = 0; i < cañas; i++) { const x = 60 + r() * (W - 200), y = 40 + r() * (H - 160), w = 60 + r() * 90, h = 44 + r() * 66; const path = () => { g.beginPath(); for (let k = 0; k <= 14; k++) { const a = k / 14 * 6.283, q = 0.78 + 0.22 * Math.sin(k * 2.7 + i * 3); g[k ? 'lineTo' : 'moveTo'](x + Math.cos(a) * w * 0.6 * q, y + Math.sin(a) * h * 0.6 * q); } };
      g.save(); path(); g.fillStyle = '#5a3a1e'; g.fill(); g.clip(); for (let yy = y - h; yy < y + h; yy += 17) { g.fillStyle = '#b98a48'; g.fillRect(x - w, yy, w * 2, 10); g.fillStyle = 'rgba(60,34,12,0.6)'; g.fillRect(x - w, yy + 9, w * 2, 3); } for (let xx = x - w; xx < x + w; xx += 46) { g.fillStyle = '#7a5228'; g.fillRect(xx, y - h, 9, h * 2); } g.restore(); path(); g.lineWidth = 5; g.strokeStyle = 'rgba(90,52,22,0.8)'; g.stroke(); }
    for (let i = 0; i < 26; i++) { g.strokeStyle = 'rgba(80,46,20,0.5)'; g.lineWidth = 1.5 + r() * 2; let x = r() * W, y = r() * H, a = r() * 6; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 6; k++) { a += (r() - 0.5) * 1.3; x += Math.cos(a) * 22; y += Math.sin(a) * 22; g.lineTo(x, y); } g.stroke(); }
    const gr = g.createLinearGradient(0, H * 0.72, 0, H); gr.addColorStop(0, 'rgba(90,50,24,0)'); gr.addColorStop(1, 'rgba(90,50,24,0.5)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
export function pajaTex(seed = 6) { const r = rng(seed); const t = canvasTex(512, 512, (g, W, H) => { g.fillStyle = '#9a7a44'; g.fillRect(0, 0, W, H);
  for (let row = 0; row < 8; row++) { const y0 = row * H / 8; g.fillStyle = 'rgba(40,26,10,0.4)'; g.fillRect(0, y0, W, 12); for (let i = 0; i < 210; i++) { g.strokeStyle = `rgba(${['216,180,112', '120,88,44', '178,142,80', '240,208,142'][i % 4]},0.75)`; g.lineWidth = 1.5 + r() * 2; const x = r() * W; g.beginPath(); g.moveTo(x, y0); g.lineTo(x + (r() - 0.5) * 12, y0 + H / 8 + r() * 10); g.stroke(); } } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
function alero(R, L, m) {                                   // fleco de palma colgando del borde del techo
  const n = Math.floor(L * 34); const bg = new THREE.PlaneGeometry(0.05, 0.42, 1, 2); bg.translate(0, -0.21, 0); { const p = bg.attributes.position; for (let i = 0; i < p.count; i++) p.setX(i, p.getX(i) * (1 + p.getY(i) * 1.6)); }
  const im = new THREE.InstancedMesh(bg, m, n); const o = new THREE.Object3D(), c = new THREE.Color(); for (let i = 0; i < n; i++) { o.position.set((R() - 0.5) * L, (R() - 0.5) * 0.05, (R() - 0.5) * 0.09); o.rotation.set((R() - 0.5) * 0.5, (R() - 0.5) * 1.2, (R() - 0.5) * 0.3); o.scale.set(1, 0.6 + R() * 0.7, 1); o.updateMatrix(); im.setMatrixAt(i, o.matrix); im.setColorAt(i, c.setHSL(0.1 + R() * 0.03, 0.45, 0.36 + R() * 0.24)); } im.castShadow = true; return im;
}
// casa con frente en +z. lit: ventana encendida
export function bahareque(R, { w = 6.4, d = 4, h = 2.5, seed = 4, lit = 1, win = 1.55, door = -1.35, vuelo = 1.5, pilares = [-1, 1] } = {}) {
  const g = new THREE.Group(); const bt = barroTex(seed); bt.repeat.set(w / 5, 1); const wm = M(0xffffff, { map: bt, roughness: 0.95 }); const post = M(0xffffff, { map: plankTex(seed, '#6a4a2c') });
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), wm); body.position.set(0, h / 2, -d / 2); g.add(body);
  for (const x of [-w / 2, w / 2]) { const p = part(new THREE.CylinderGeometry(0.085, 0.1, h, 9), post, 0.01); p.position.set(x, h / 2, 0.02); g.add(p); }
  for (const x of pilares.map(q => q * (w / 2 - 0.15))) { const p = part(new THREE.CylinderGeometry(0.075, 0.09, h - 0.32, 9), post, 0.01); p.position.set(x, (h - 0.32) / 2, vuelo - 0.25); g.add(p); }
  const beam = part(new THREE.CylinderGeometry(0.065, 0.065, w + 0.3, 8), post, 0.009); beam.rotation.z = Math.PI / 2; beam.position.set(0, h - 0.3, vuelo - 0.25); g.add(beam);
  const pt = pajaTex(seed + 2); pt.repeat.set(w / 1.6, 1.6); const pm = M(0xffffff, { map: pt, side: THREE.DoubleSide, roughness: 1 }), fm = new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide, roughness: 1 });
  const ridge = h + 1.75, W2 = w / 2 + 0.7, zF = vuelo + 0.15, zB = -d - 0.7, zc = -d / 2, yE = h - 0.42;
  const quad = (a, b, c, e) => { const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.Float32BufferAttribute([...a, ...b, ...c, ...a, ...c, ...e], 3)); ge.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1], 2)); ge.computeVertexNormals(); g.add(new THREE.Mesh(ge, pm)); };
  quad([-W2, yE, zF], [W2, yE, zF], [W2 - 1.4, ridge, zc], [-W2 + 1.4, ridge, zc]); quad([W2, yE, zB], [-W2, yE, zB], [-W2 + 1.4, ridge, zc], [W2 - 1.4, ridge, zc]);
  quad([W2, yE, zF], [W2, yE, zB], [W2 - 1.4, ridge, zc], [W2 - 1.4, ridge, zc]); quad([-W2, yE, zB], [-W2, yE, zF], [-W2 + 1.4, ridge, zc], [-W2 + 1.4, ridge, zc]);
  const f1 = alero(R, W2 * 2, fm); f1.position.set(0, yE + 0.04, zF); g.add(f1); for (const s of [-1, 1]) { const f = alero(R, zF - zB, fm); f.rotation.y = Math.PI / 2; f.position.set(s * W2, yE + 0.04, (zF + zB) / 2); g.add(f); }
  const dm = M(0xffffff, { map: plankTex(seed + 1, '#6a5038', '#4f7f86') }), fr = M(0x5a3c22);
  if (door !== null) { const f = part(new THREE.BoxGeometry(1.06, 2.02, 0.08), fr, 0.01); f.position.set(door, 1.01, 0.02); g.add(f); const p = new THREE.Mesh(new THREE.BoxGeometry(0.9, 1.92, 0.06), dm); p.position.set(door, 0.97, 0.05); g.add(p); const k = part(new THREE.SphereGeometry(0.03, 10, 8), M(0x2a2018), 0.005); k.position.set(door + 0.34, 0.98, 0.1); g.add(k); }
  const wg = new THREE.Group(); wg.position.set(win, 1.42, 0.03); g.add(wg); const f = part(new THREE.BoxGeometry(1.0, 0.95, 0.08), fr, 0.01); wg.add(f);
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(0.84, 0.79), new THREE.MeshStandardMaterial({ color: 0x100804, emissive: 0xffb050, emissiveIntensity: 1.1 * lit })); glow.position.z = 0.046; wg.add(glow);
  for (let i = -1; i <= 1; i++) { const b = part(new THREE.CylinderGeometry(0.017, 0.017, 0.8, 8), fr, 0.005); b.position.set(i * 0.22, 0, 0.065); wg.add(b); }
  for (const s of [-1, 1]) { const sh = new THREE.Group(); sh.position.set(s * 0.5, 0, 0.05); sh.rotation.y = -s * 0.35; const q = part(new THREE.BoxGeometry(0.44, 0.88, 0.035), dm, 0.008); q.position.x = s * 0.22; sh.add(q); wg.add(sh); }
  shadowAll(g); f1.receiveShadow = false; return { root: g, glow, win: wg };
}
// ------------------------------------------------------------------ LÁMPARA de kerosén (origen: el asa, cuelga hacia abajo)
export function lampara(I = 14, dist = 9, shadow = true) {
  const root = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0xb03a28, metalness: 0.5, roughness: 0.4 }), dk = new THREE.MeshStandardMaterial({ color: 0x3a3028, metalness: 0.7, roughness: 0.4 });
  const h = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.007, 6, 24, Math.PI), dk); h.position.y = -0.1; root.add(h);
  const at = (geo, mt, y, gr = 0.007) => { const p = part(geo, mt, gr); p.position.y = y; root.add(p); return p; };
  at(new THREE.CylinderGeometry(0.03, 0.055, 0.05, 16), m, -0.11); at(new THREE.CylinderGeometry(0.062, 0.05, 0.03, 16), m, -0.15); at(new THREE.CylinderGeometry(0.095, 0.105, 0.085, 20), m, -0.39); at(new THREE.CylinderGeometry(0.05, 0.075, 0.03, 16), dk, -0.335, 0.005);
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.007, 0.25, 6), dk); b.position.set(s * 0.1, -0.23, 0); root.add(b); }
  const gl = new THREE.Mesh(new THREE.SphereGeometry(0.075, 20, 14), new THREE.MeshPhysicalMaterial({ color: 0xfff0d0, transparent: true, opacity: 0.28, roughness: 0.08, clearcoat: 1, depthWrite: false })); gl.scale.y = 1.12; gl.position.y = -0.245; root.add(gl);
  const fg = new THREE.SphereGeometry(0.02, 12, 10); fg.scale(1, 2.1, 1); const flame = new THREE.Mesh(fg, new THREE.MeshBasicMaterial({ color: new THREE.Color(3.2, 1.9, 0.7) })); flame.position.y = -0.25; root.add(flame);
  const halo = glowSprite(0xffa040, 0.95, 0.65); halo.position.y = -0.24; root.add(halo);
  const L = new THREE.PointLight(0xffa650, I, dist, 1.5); L.position.y = -0.25; if (shadow) { L.castShadow = true; L.shadow.mapSize.set(1024, 1024); L.shadow.bias = -0.002; L.shadow.normalBias = 0.03; } root.add(L);
  root.traverse(o => { if (o.isMesh) o.castShadow = false; });
  return { root, light: L, halo, flame, flicker(t, k = 1) { const f = 1 + 0.07 * Math.sin(t * 17) + 0.05 * Math.sin(t * 29 + 1); L.intensity = I * f * k; flame.scale.set(1, f, 1); flame.visible = k > 0.05; halo.material.opacity = 0.65 * f * k; } };
}
// ------------------------------------------------------------------ RÍO: cinta que serpentea, agua que refleja el cielo
export function rio(pts, w = 7) {
  const c = new THREE.CatmullRomCurve3(pts.map(([x, z]) => V(x, 0, z))); const n = 160, pos = [], uv = [], idx = [];
  for (let i = 0; i <= n; i++) { const p = c.getPointAt(i / n), t = c.getTangentAt(i / n), s = V(-t.z, 0, t.x), ww = w * (0.85 + 0.25 * Math.sin(i * 0.23)); for (const q of [-1, 1]) { pos.push(p.x + s.x * q * ww / 2, 0.03, p.z + s.z * q * ww / 2); uv.push(q * 0.5 + 0.5, i / 6); } if (i < n) { const a = i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  const nt = canvasTex(256, 256, (x, W, H) => { const im = x.createImageData(W, H); for (let y = 0; y < H; y++) for (let k = 0; k < W; k++) { const a = Math.sin(y / H * 6.283 * 6 + Math.sin(k / W * 6.283 * 2) * 1.6) * 0.5 + Math.sin(k / W * 6.283 * 3 + y / H * 6.283 * 4) * 0.3; const o = (y * W + k) * 4; im.data[o] = 128 + a * 14; im.data[o + 1] = 128 + a * 34; im.data[o + 2] = 250; im.data[o + 3] = 255; } x.putImageData(im, 0, 0); });
  nt.colorSpace = THREE.NoColorSpace; nt.wrapS = nt.wrapT = THREE.RepeatWrapping; nt.repeat.set(2, 1);
  const m = new THREE.Mesh(g, new THREE.MeshPhysicalMaterial({ color: 0x4a6a80, roughness: 0.1, metalness: 0.55, normalMap: nt, normalScale: new THREE.Vector2(0.55, 0.55), envMapIntensity: 1.5, side: THREE.DoubleSide })); m.receiveShadow = true;
  return { mesh: m, flow(t) { nt.offset.y = -t * 0.18; }, curve: c };
}
// ------------------------------------------------------------------ PASTO de sabana (matas altas doradas) y LUCIÉRNAGAS
export function pasto(R, list, { col = [0.13, 0.5, 0.42], per = 30, hh = 0.75 } = {}) {
  const bg = new THREE.PlaneGeometry(0.045, hh, 1, 3); bg.translate(0, hh / 2, 0); { const p = bg.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) / hh; p.setZ(i, y * y * 0.3 * hh); p.setX(i, p.getX(i) * (1 - y * 0.92)); } }
  const im = new THREE.InstancedMesh(bg, M(0xffffff, { side: THREE.DoubleSide }), list.length * per); const o = new THREE.Object3D(), c = new THREE.Color(); o.rotation.order = 'YXZ'; let j = 0;
  for (const [x, z, r] of list) for (let i = 0; i < per; i++) { const a = R() * 6.28, d = Math.sqrt(R()) * r; o.position.set(x + Math.cos(a) * d, 0, z + Math.sin(a) * d); o.rotation.set(0.1 + R() * 0.45, R() * 6.28, 0); o.scale.set(1.3, 0.55 + R() * 0.85, 1); o.updateMatrix(); im.setMatrixAt(j, o.matrix); im.setColorAt(j, c.setHSL(col[0] + R() * 0.07, col[1], col[2] * (0.7 + R() * 0.6))); j++; }
  im.castShadow = im.receiveShadow = true; im.frustumCulled = false; return im;
}
export function luciernagas(n, box, seed = 5) { const R = rng(seed), g = new THREE.Group(), L = []; for (let i = 0; i < n; i++) { const s = glowSprite(0xd8ff6a, 0.09, 0.9); g.add(s); L.push({ s, p: V(box[0] + R() * (box[1] - box[0]), box[2] + R() * (box[3] - box[2]), box[4] + R() * (box[5] - box[4])), a: R() * 6, f: 1.5 + R() * 2 }); }
  return { group: g, update(t) { for (const q of L) { q.s.position.set(q.p.x + Math.sin(t * 0.9 + q.a) * 0.25, q.p.y + Math.sin(t * 1.3 + q.a * 2) * 0.18, q.p.z + Math.cos(t * 0.7 + q.a) * 0.25); q.s.material.opacity = Math.max(0, Math.sin(t * q.f + q.a)) ** 2; } } }; }
export function estrellas(scene, seed = 9, n = 900) { const R = rng(seed), g = new THREE.BufferGeometry(), p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = R() * 6.283, e = 0.1 + R() * 1.35; p.set([Math.cos(a) * Math.cos(e) * 400, Math.sin(e) * 400, Math.sin(a) * Math.cos(e) * 400], i * 3); } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); const s = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 1.7, sizeAttenuation: false, fog: false, transparent: true, opacity: 0.9 })); scene.add(s); return s; }
// ------------------------------------------------------------------ COBIJA de retazos
export function cobijaTex(seed = 8) { const r = rng(seed), C = ['#c8503c', '#e8b04a', '#3f8f8a', '#f0e0c0', '#7a4a8a', '#5a8ac0', '#d87a50']; const t = canvasTex(768, 768, (g, W, H) => { const n = 6, s = W / n; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { g.fillStyle = C[Math.floor(r() * C.length)]; g.fillRect(x * s, y * s, s, s); g.fillStyle = 'rgba(255,255,255,0.25)'; const k = Math.floor(r() * 3); if (k === 0) for (let i = 0; i < 5; i++) g.fillRect(x * s, y * s + i * s / 5, s, 5); if (k === 1) for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(x * s + (i % 3 + 0.5) * s / 3, y * s + (Math.floor(i / 3) + 0.5) * s / 3, 8, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(40,20,20,0.55)'; g.lineWidth = 3; g.setLineDash([9, 6]); g.strokeRect(x * s + 3, y * s + 3, s - 6, s - 6); g.setLineDash([]); } }); return t; }
