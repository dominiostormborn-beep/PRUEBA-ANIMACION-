// Pueblo colonial centroamericano: casas de adobe con teja roja, iglesia con campanario, papel picado y focos de fiesta.
// (casas e iglesia: mismas piezas de "La Llorona")
import { THREE, rng, mat, box, canvasTex } from '/engine3d/lib/kit.js';
const noiseTex = (seed, base, spots, rep, n = 9000) => {
  const r = rng(seed);
  const t = canvasTex(1024, 1024, (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let i = 0; i < n; i++) { const c = spots[Math.floor(r() * spots.length)]; g.fillStyle = c;
      const s = 1 + r() * (i < 400 ? 22 : 4); g.globalAlpha = i < 400 ? 0.12 : 0.5; g.beginPath(); g.ellipse(r() * w, r() * h, s, s * (0.5 + r() * 0.6), r() * 3, 0, 7); g.fill(); }
    g.globalAlpha = 1;
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t;
};
const stoneTex = (seed, rep) => { const r = rng(seed);
  const t = canvasTex(512, 512, (g, W, H) => { g.fillStyle = '#7a6a5a'; g.fillRect(0, 0, W, H);
    for (let y = 0, row = 0; y < H; y += 32, row++) for (let x = -(row % 2) * 30; x < W; x += 60) {
      const c = 120 + r() * 50 | 0; g.fillStyle = `rgb(${c},${c - 14},${c - 30})`; g.fillRect(x + 2, y + 2, 56, 28);
      g.fillStyle = 'rgba(0,0,0,0.12)'; g.fillRect(x + 2, y + 24, 56, 6); }
    for (let i = 0; i < 2500; i++) { g.fillStyle = r() < 0.5 ? 'rgba(40,50,30,0.25)' : 'rgba(255,240,220,0.12)'; g.fillRect(r() * W, r() * H, 2 + r() * 4, 2 + r() * 3); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t; };


export { noiseTex, stoneTex };
export function piezas(scene) {
const houses = [];
const flameT = canvasTex(64, 128, (g, w, h) => { const gr = g.createRadialGradient(32, 84, 2, 32, 70, 52); gr.addColorStop(0, 'rgba(255,250,220,1)'); gr.addColorStop(0.2, 'rgba(255,200,90,0.9)');
  gr.addColorStop(0.5, 'rgba(255,120,30,0.35)'); gr.addColorStop(1, 'rgba(255,80,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
const wood = new THREE.MeshStandardMaterial({ map: noiseTex(9, '#5a3a24', ['#3a2418', '#6a4a30', '#2a1a10'], [1, 4], 3000), roughness: 0.9 });
const tileT = canvasTex(256, 256, (c, W, H) => { c.fillStyle = '#9a4a2a'; c.fillRect(0, 0, W, H);
  for (let i = 0; i < W; i += 16) { const gr = c.createLinearGradient(i, 0, i + 16, 0); gr.addColorStop(0, '#6a2a18'); gr.addColorStop(0.5, '#c0623a'); gr.addColorStop(1, '#6a2a18'); c.fillStyle = gr; c.fillRect(i, 0, 16, H); }
  for (let j = 0; j < H; j += 32) { c.fillStyle = 'rgba(40,10,5,0.5)'; c.fillRect(0, j, W, 3); } });
tileT.wrapS = tileT.wrapT = THREE.RepeatWrapping;
const WALLS = [['#c8865a', '#b47048'], ['#e8dcc4', '#cfc0a4'], ['#d8a64a', '#c08a3a'], ['#c86a4a', '#a8543a'], ['#8ab0c0', '#7090a0'], ['#e8d0a8', '#c8b08a']];
function adobe(x, z, ry, { w = 7, h = 2.9, d = 4.6, seed = 1, col = 0, wins = [1.1, 2.6] } = {}) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
  const [base, dark] = WALLS[col % WALLS.length];
  const wallT = canvasTex(512, 256, (c, W, Hh) => { c.fillStyle = base; c.fillRect(0, 0, W, Hh);
    const r = rng(seed * 13); for (let i = 0; i < 1600; i++) { c.fillStyle = [dark, '#ffffff', '#8a5a3a', base][i % 4]; c.globalAlpha = 0.18; c.fillRect(r() * W, r() * Hh, 2 + r() * 6, 2 + r() * 4); }
    c.globalAlpha = 0.45; c.strokeStyle = '#8a4a2a'; c.lineWidth = 2;
    for (const [px, py] of [[60, 170], [380, 60]]) for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) c.strokeRect(px + i * 22 + (j % 2) * 11, py + j * 11, 22, 11);
    c.globalAlpha = 1; const gr = c.createLinearGradient(0, Hh * 0.72, 0, Hh); gr.addColorStop(0, 'rgba(90,50,30,0)'); gr.addColorStop(1, 'rgba(70,40,25,0.55)'); c.fillStyle = gr; c.fillRect(0, 0, W, Hh); });
  const wm = new THREE.MeshStandardMaterial({ map: wallT, roughness: 0.95 });
  g.add(box(w, h, d, wm, 0, h / 2, 0));
  const tT = tileT.clone(); tT.needsUpdate = true; tT.repeat.set(w / 1.2, 2);
  const tm = new THREE.MeshStandardMaterial({ map: tT, roughness: 0.7 });
  for (const s of [-1, 1]) { const r = box(w + 0.6, 0.08, d / 2 + 0.7, tm, 0, h + 0.42, s * (d / 4 + 0.15)); r.rotation.x = s * 0.36; g.add(r); }
  g.add(box(w, 0.9, 0.1, wm, 0, h + 0.3, 0));
  g.add(box(1.05, 2.05, 0.08, mat(0x3a2414, { roughness: 0.8 }), -w / 2 + 1.4, 1.02, d / 2 + 0.03));
  g.add(box(1.25, 0.12, 0.2, wood, -w / 2 + 1.4, 2.12, d / 2 + 0.06));
  const wl = new THREE.MeshStandardMaterial({ color: 0x0a0806, emissive: 0xffa850, emissiveIntensity: 0, roughness: 0.4 });
  const flames = [];
  for (const wx of wins) { g.add(box(0.85, 0.85, 0.06, wl, wx, 1.55, d / 2 + 0.02, false));
    g.add(box(1.0, 0.1, 0.18, wood, wx, 1.08, d / 2 + 0.06), box(0.05, 0.85, 0.08, wood, wx, 1.55, d / 2 + 0.07), box(0.85, 0.05, 0.08, wood, wx, 1.55, d / 2 + 0.07));
    const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: flameT, color: 0xffffff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    f.scale.set(0.16, 0.32, 1); f.position.set(wx + 0.18, 1.3, d / 2 + 0.16); g.add(f);
    const cand = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.14, 8), mat(0xf4ecd8)); cand.position.set(wx + 0.18, 1.2, d / 2 + 0.14); g.add(cand);
    flames.push(f); }
  const pot = (px, s) => { const p = new THREE.Mesh(new THREE.SphereGeometry(0.22 * s, 14, 10), mat(0xa0482a, { roughness: 0.75 })); p.scale.y = 1.15; p.position.set(px, 0.22 * s, d / 2 + 0.35); p.castShadow = true; g.add(p);
    const pl = new THREE.Mesh(new THREE.IcosahedronGeometry(0.2 * s, 0), mat(0x4a7a34, { flatShading: true })); pl.position.set(px, 0.5 * s, d / 2 + 0.35); g.add(pl); };
  pot(-w / 2 + 0.4, 1.1); pot(w / 2 - 0.5, 0.9);
  const hs = { g, flames, wl, lit: 1, out: 1, setLit(k) { this.lit = k; this.apply(); },
    apply() { const v = this.lit * this.out; wl.emissiveIntensity = 2.3 * v; for (const f of flames) { f.visible = v > 0.02; f.material.opacity = v; } } };
  houses.push(hs);
  return hs;
}

const clock = {}, bell = {};
function iglesia(pos, ry = 0) {
{
  const g = new THREE.Group(); g.position.set(...pos); g.rotation.y = ry; scene.add(g);
  const stT = canvasTex(512, 512, (c, W, Hh) => { c.fillStyle = '#e8dcc4'; c.fillRect(0, 0, W, Hh); const r = rng(77);
    for (let i = 0; i < 3000; i++) { c.fillStyle = r() < 0.6 ? 'rgba(150,120,90,0.12)' : 'rgba(255,255,255,0.2)'; c.fillRect(r() * W, r() * Hh, 2 + r() * 8, 2 + r() * 6); }
     });
  stT.wrapS = stT.wrapT = THREE.RepeatWrapping;
  const st = new THREE.MeshStandardMaterial({ map: stT, roughness: 0.92 });
  const quarry = new THREE.MeshStandardMaterial({ map: stoneTex(40, [0.6, 0.6]), color: 0xd8a888, roughness: 0.9 });
  g.add(box(6.6, 7.2, 13, st, 0, 3.6, 0));                                  // nave
  const roof = new THREE.Mesh(new THREE.CylinderGeometry(3.3, 3.3, 13, 24, 1, false, -Math.PI / 2, Math.PI), st); roof.rotation.x = Math.PI / 2; roof.scale.y = 1; roof.position.set(0, 7.2, 0); roof.scale.set(1, 1, 0.35); roof.castShadow = true; g.add(roof);
  // fachada con remate curvo (espadaña)
  const fs = new THREE.Shape(); fs.moveTo(-3.7, 0); fs.lineTo(3.7, 0); fs.lineTo(3.7, 7.6);
  fs.bezierCurveTo(3.0, 8.0, 2.2, 8.2, 1.6, 8.4); fs.bezierCurveTo(1.2, 9.6, -1.2, 9.6, -1.6, 8.4); fs.bezierCurveTo(-2.2, 8.2, -3.0, 8.0, -3.7, 7.6); fs.lineTo(-3.7, 0);
  const fg = new THREE.ExtrudeGeometry(fs, { depth: 0.6, bevelEnabled: false }); const fm = new THREE.Mesh(fg, st); fm.position.z = 6.5; fm.castShadow = fm.receiveShadow = true; g.add(fm);
  // portada de cantera con arco
  g.add(box(2.6, 3.6, 0.2, quarry, 0, 1.8, 7.12));
  const door = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.85, 0.1, 24, 1, false, -Math.PI / 2, Math.PI), mat(0x2a1a10)); door.rotation.x = Math.PI / 2; door.position.set(0, 2.5, 7.2); g.add(door);
  g.add(box(1.7, 2.5, 0.1, mat(0x3a2214, { roughness: 0.8 }), 0, 1.25, 7.2));
  for (const s of [-1, 1]) { const col = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.16, 3.4, 12), quarry); col.position.set(s * 1.15, 1.7, 7.3); col.castShadow = true; g.add(col); }
  // ventana coral
  const rose = new THREE.Mesh(new THREE.CircleGeometry(0.55, 24), new THREE.MeshStandardMaterial({ color: 0x0a0806, emissive: 0xffa850, emissiveIntensity: 0 })); rose.position.set(0, 5.2, 7.12); g.add(rose);
  houses.push({ setLit(k) { rose.material.emissiveIntensity = 1.6 * k; }, apply() {}, flames: [] });
  // nicho con cruz en el remate
  g.add(box(0.12, 0.9, 0.12, quarry, 0, 9.65, 6.8), box(0.5, 0.12, 0.12, quarry, 0, 9.8, 6.8));
  // torre campanario (a la izquierda vista de frente)
  const TX = 4.2;
  g.add(box(2.8, 10, 2.8, st, TX, 5, 5.4));
  g.add(box(3.0, 0.25, 3.0, quarry, TX, 10.1, 5.4));
  // cuerpo de campanas: cuatro pilares con arcos
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) g.add(box(0.45, 2.6, 0.45, st, TX + sx * 1.0, 11.5, 5.4 + sz * 1.0));
  for (const s of [-1, 1]) { g.add(box(2.45, 0.45, 0.45, st, TX, 12.6, 5.4 + s * 1.0)); g.add(box(0.45, 0.45, 2.45, st, TX + s * 1.0, 12.6, 5.4)); }
  g.add(box(2.6, 0.22, 2.6, quarry, TX, 12.92, 5.4));
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1.05, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xd8c8a8, roughness: 0.6 })); dome.position.set(TX, 13.0, 5.4); dome.castShadow = true; g.add(dome);
  const ironM = new THREE.MeshStandardMaterial({ color: 0x2a2420, metalness: 0.6, roughness: 0.4 });
  g.add(box(0.07, 1.0, 0.07, ironM, TX, 14.4, 5.4), box(0.45, 0.07, 0.07, ironM, TX, 14.6, 5.4));
  // campana
  const pts = []; for (let i = 0; i <= 16; i++) { const v = i / 16; pts.push(new THREE.Vector2(0.12 + 0.5 * Math.pow(v, 2.2) + (v > 0.92 ? 0.05 : 0), 0.7 - v * 0.7)); }
  const bg = new THREE.LatheGeometry(pts, 28); bg.translate(0, -0.72, 0);
  const bm = new THREE.Mesh(bg, new THREE.MeshStandardMaterial({ color: 0x8a6a30, metalness: 0.85, roughness: 0.35, side: THREE.DoubleSide })); bm.castShadow = true;
  const bp = new THREE.Group(); bp.position.set(TX, 12.35, 5.4); bp.add(bm); g.add(bp); bell.pivot = bp;
  g.add(box(1.9, 0.12, 0.12, wood, TX, 12.38, 5.4));
  // reloj en la cara frontal de la torre
  const cT = canvasTex(256, 256, (c, W) => { c.fillStyle = '#f2ead8'; c.beginPath(); c.arc(128, 128, 120, 0, 7); c.fill(); c.lineWidth = 10; c.strokeStyle = '#3a2a1a'; c.stroke();
    c.fillStyle = '#2a1e14'; c.font = 'bold 30px serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    const N = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.save(); c.translate(128 + Math.sin(a) * 92, 128 - Math.cos(a) * 92); c.fillText(N[i], 0, 0); c.restore(); } });
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.85, 40), new THREE.MeshStandardMaterial({ map: cT, roughness: 0.6, emissive: 0xfff0d0, emissiveIntensity: 0.0, emissiveMap: cT }));
  face.position.set(TX, 8.3, 6.83); g.add(face); clock.face = face;
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.88, 0.06, 8, 40), quarry); ring.position.copy(face.position); g.add(ring);
  const handM = new THREE.MeshStandardMaterial({ color: 0x1a120c, roughness: 0.5 });
  const mkHand = (L, W) => { const p = new THREE.Group(); p.position.set(TX, 8.3, 6.86); const m = box(W, L, 0.02, handM, 0, L / 2 - 0.08, 0, false); p.add(m); g.add(p); return p; };
  clock.hour = mkHand(0.5, 0.07); clock.min = mkHand(0.74, 0.045);
  clock.setTime = (h, m) => { clock.min.rotation.z = -m / 60 * Math.PI * 2; clock.hour.rotation.z = -((h % 12) + m / 60) / 12 * Math.PI * 2; };
  clock.setTime(11, 52);
  // barda del atrio
  for (const s of [-1, 1]) g.add(box(3.4, 1.1, 0.4, st, s * 5.5, 0.55, 8.6));
}
}
return { adobe, iglesia, houses, bell, clock };
}
// papel picado: hilera de banderitas de colores entre dos puntos
export function papelPicado(a, b, n = 11, seed = 1) { const r = rng(seed), g = new THREE.Group(), C = ['#e8386a', '#f2a82a', '#3aa86a', '#3a8ad8', '#8a4ac8', '#f26a2a'], P = [], A = new THREE.Vector3(...a), B = new THREE.Vector3(...b); const at = t => A.clone().lerp(B, t).add(new THREE.Vector3(0, -0.55 * 4 * t * (1 - t), 0)); const cg = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([0, 0.25, 0.5, 0.75, 1].map(at)), 24, 0.008, 5); g.add(new THREE.Mesh(cg, mat(0xf0e8d8)));
  for (let i = 0; i < n; i++) { const t = canvasTex(128, 160, (c, W, H) => { c.clearRect(0, 0, W, H); c.fillStyle = C[(i + seed) % C.length]; c.beginPath(); c.moveTo(0, 0); c.lineTo(W, 0); c.lineTo(W, H * 0.8); for (let k = 0; k < 6; k++) c.quadraticCurveTo(W - (k + 0.5) * W / 6, H * 1.15, W - (k + 1) * W / 6, H * 0.8); c.closePath(); c.fill(); c.globalCompositeOperation = 'destination-out'; for (const [x, y, q] of [[64, 60, 20], [32, 34, 9], [96, 34, 9], [32, 90, 9], [96, 90, 9], [64, 106, 8], [64, 20, 7]]) { c.beginPath(); c.moveTo(x, y - q); c.lineTo(x + q, y); c.lineTo(x, y + q); c.lineTo(x - q, y); c.fill(); } }); t.format = THREE.RGBAFormat;
    const p = new THREE.Group(); p.position.copy(at((i + 0.5) / n)); p.rotation.y = Math.atan2(-(B.z - A.z), B.x - A.x); const ge = new THREE.PlaneGeometry(0.42, 0.52); ge.translate(0, -0.27, 0); p.add(new THREE.Mesh(ge, new THREE.MeshStandardMaterial({ map: t, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.9, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: 0.25 }))); g.add(p); P.push([p.children[0], r() * 6]); }
  g.userData.flow = t => P.forEach(([m, a]) => (m.rotation.x = 0.22 * Math.sin(t * 2.6 + a))); return g; }
// focos de colores en cordón
export function focos(a, b, n = 10, seed = 1) { const g = new THREE.Group(), C = [0xffc060, 0xff8a5a, 0xffe08a, 0x9ad8ff], A = new THREE.Vector3(...a), B = new THREE.Vector3(...b); const at = t => A.clone().lerp(B, t).add(new THREE.Vector3(0, -0.5 * 4 * t * (1 - t), 0)); g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([0, 0.25, 0.5, 0.75, 1].map(at)), 24, 0.01, 5), mat(0x20181a))); for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.055, 10, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(C[(i + seed) % C.length]).multiplyScalar(1.7) })); m.position.copy(at((i + 0.5) / n)).y -= 0.07; g.add(m); } return g; }
