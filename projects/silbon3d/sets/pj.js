// Personajes de "El Silbón" (estilo oficial Gomitas 3D). Los MISMOS modelos en todas las escenas y en la hoja.
//
// EL SILBÓN: gomita gris verdosa translúcida, el doble de alto que un hombre (≈3.4 m), brazos y piernas larguísimos,
// sombrero llanero de ala muy ancha y gastada, ropa rota, descalzo y saco de tela al hombro. Dos caras:
//   NORMAL: rostro en sombra bajo el sombrero, sólo dos ojos pequeños que brillan.
//   TENEBROSA: ojos blancos huecos y brillantes, boca alargada y fruncida en silbido, piel agrietada, luz verde de abajo.
import { THREE, canvasTex, lerp, rng } from '/engine3d/lib/kit.js';
import { gomita, gummy, FACES } from '/engine3d/lib/gomita3d.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { glowSprite, linterna, escopeta, bandada } from '/projects/chupacabras3d/sets/pj.js';

const INK = 0x16131f;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const inkM = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });
const cloth = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...o });
export function shell(geo, grow = 0.012) {
  const g = geo.clone(); const p = g.attributes.position, n = g.attributes.normal;
  for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + n.getX(i) * grow, p.getY(i) + n.getY(i) * grow, p.getZ(i) + n.getZ(i) * grow);
  return new THREE.Mesh(g, inkM);
}
export function part(geo, mat, grow = 0.012) {
  const g = new THREE.Group(); const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; g.add(m);
  if (grow) g.add(shell(geo, grow)); g.mesh = m; return g;
}
const capDown = (len, r, seg = 12) => { const g = new THREE.CapsuleGeometry(r, len, 5, seg); g.translate(0, -len / 2, 0); return g; };
const recolor = (o, mat) => o.traverse(m => { if (m.isMesh && m.material.side !== THREE.BackSide) m.material = mat; });
const hex = c => '#' + new THREE.Color(c).getHexString();

// ------------------------------------------------------------------ telas
function raggedTex(col, seed, teeth = 11) {                // tela con el borde de abajo hecho jirones
  const r = rng(seed);
  const t = canvasTex(512, 256, (g, W, H) => { g.clearRect(0, 0, W, H); g.fillStyle = hex(col); g.beginPath(); g.moveTo(0, 0); g.lineTo(W, 0);
    const n = teeth * 2; g.lineTo(W, H * 0.6); for (let i = n; i >= 0; i--) g.lineTo(i / n * W, i % 2 ? H * (0.72 + r() * 0.27) : H * (0.28 + r() * 0.3)); g.closePath(); g.fill();
    g.globalCompositeOperation = 'source-atop';
    for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,250,230'},${0.05 + r() * 0.12})`; g.lineWidth = 1 + r() * 2; const x = r() * W; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + (r() - 0.5) * 12, H); g.stroke(); }
    for (let i = 0; i < 18; i++) { g.fillStyle = 'rgba(50,40,24,0.28)'; g.beginPath(); g.ellipse(r() * W, r() * H, 8 + r() * 26, 6 + r() * 16, r() * 3, 0, 7); g.fill(); } });
  t.wrapS = THREE.RepeatWrapping; t.format = THREE.RGBAFormat; return t;
}
function ragged(r0, r1, h, col, seed, teeth) {             // faldón / puño en jirones (abierto abajo)
  const g = new THREE.CylinderGeometry(r0, r1, h, 26, 1, true); g.translate(0, -h / 2, 0);
  const m = new THREE.Mesh(g, cloth(0xffffff, { map: raggedTex(col, seed, teeth), alphaTest: 0.5, side: THREE.DoubleSide })); m.castShadow = true; return m;
}
function wornTex(col, seed) {                              // tela vieja: manchas, remiendos y costuras
  const r = rng(seed);
  const t = canvasTex(256, 256, (g, W, H) => { g.fillStyle = hex(col); g.fillRect(0, 0, W, H);
    for (let i = 0; i < 30; i++) { g.fillStyle = `rgba(${r() < 0.6 ? '40,32,20' : '230,220,190'},${0.08 + r() * 0.12})`; g.beginPath(); g.ellipse(r() * W, r() * H, 10 + r() * 34, 8 + r() * 22, r() * 3, 0, 7); g.fill(); }
    for (let i = 0; i < 3; i++) { const x = r() * W * 0.7, y = r() * H * 0.7; g.fillStyle = `rgba(${90 + r() * 60},${70 + r() * 50},50,0.75)`; g.fillRect(x, y, 46, 40); g.strokeStyle = '#efe4c4'; g.lineWidth = 2; g.setLineDash([6, 5]); g.strokeRect(x + 3, y + 3, 40, 34); g.setLineDash([]); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
function burlapTex() {
  const r = rng(12);
  const t = canvasTex(256, 256, (g, W, H) => { g.fillStyle = '#b8935c'; g.fillRect(0, 0, W, H);
    for (let y = 0; y < H; y += 6) for (let x = 0; x < W; x += 6) { g.fillStyle = ((x + y) / 6) % 2 ? 'rgba(80,54,24,0.38)' : 'rgba(255,232,180,0.22)'; g.fillRect(x, y, 5, 5); }
    for (let i = 0; i < 14; i++) { g.fillStyle = 'rgba(70,46,22,0.25)'; g.beginPath(); g.ellipse(r() * W, r() * H, 10 + r() * 34, 8 + r() * 20, r() * 3, 0, 7); g.fill(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 2); return t;
}

// =================================================================== HUESO DE CARICATURA y SACO
const boneMat = new THREE.MeshPhysicalMaterial({ color: 0xe6e2d6, roughness: 0.5, clearcoat: 0.3, clearcoatRoughness: 0.5, emissive: 0xfff6e0, emissiveIntensity: 0.05 });
export function hueso(L = 0.42, r = 0.04) {                // blanco y limpio: una caña con dos bolitas en cada punta
  const g = new THREE.Group();
  g.add(part(new THREE.CapsuleGeometry(r * 0.78, L - r * 2, 4, 14), boneMat, 0.011));
  for (const y of [-1, 1]) for (const x of [-1, 1]) { const k = part(new THREE.SphereGeometry(r * 1.22, 16, 12), boneMat, 0.011); k.position.set(x * r * 0.88, y * (L / 2 - r * 0.6), 0); g.add(k); }
  return g;
}
export function saco(s = 1) {                              // saco de tela con la boca fruncida; asoman puntas de hueso
  const root = new THREE.Group(); const R = rng(5);
  const m = cloth(0xffffff, { map: burlapTex(), roughness: 0.95 });
  const prof = [[0, 0], [0.16, 0.0], [0.27, 0.06], [0.32, 0.2], [0.3, 0.38], [0.22, 0.54], [0.11, 0.63], [0.085, 0.67], [0.13, 0.74], [0.17, 0.8]];
  const geo = new THREE.LatheGeometry(prof.map(([a, b]) => new THREE.Vector2(a, b)), 36);
  const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x);
    const k = 1 + 0.06 * Math.sin(a * 3 + y * 9) + 0.045 * Math.sin(a * 7 - y * 12) * (y < 0.6 ? 1 : 1.8); p.setXYZ(i, x * k, y, z * k); }
  geo.computeVertexNormals();
  const b = part(geo, m, 0.014); m.side = THREE.DoubleSide; root.add(b);
  const rope = new THREE.Mesh(new THREE.TorusGeometry(0.098, 0.018, 8, 24), cloth(0x6a4a26)); rope.rotation.x = Math.PI / 2; rope.position.y = 0.665; root.add(rope);
  const bones = []; for (let i = 0; i < 4; i++) { const h = hueso(0.34, 0.034); const a = i * 1.7; h.position.set(Math.cos(a) * 0.06, 0.78 + (i % 2) * 0.05, Math.sin(a) * 0.06); h.rotation.set(Math.sin(a) * 0.45, 0, -Math.cos(a) * 0.45); root.add(h); bones.push(h); }
  root.scale.setScalar(s);
  return { root, body: b, bones, rope };
}

// =================================================================== SOMBRERO LLANERO GASTADO
function sombreroRoto(col = 0x4a3c2c, rad = 0.66) {
  const g = new THREE.Group(); const R = rng(9);
  const tx = wornTex(col, 31); tx.repeat.set(1, 1);
  const m = new THREE.MeshStandardMaterial({ color: 0xffffff, map: tx, roughness: 0.95, side: THREE.DoubleSide });
  const ring = new THREE.RingGeometry(0.17, rad, 96, 7); ring.rotateX(-Math.PI / 2);
  const notch = [0.5, 1.9, 3.3, 4.4, 5.6].map(a => [a, 0.05 + R() * 0.07, 0.05 + R() * 0.06]);
  const p = ring.attributes.position;
  for (let i = 0; i < p.count; i++) { let x = p.getX(i), z = p.getZ(i); const r = Math.hypot(x, z), a = (Math.atan2(z, x) + Math.PI * 2) % (Math.PI * 2), k = (r - 0.17) / (rad - 0.17);
    let nr = r * (1 + 0.02 * Math.sin(a * 13) * k); for (const [na, w, d] of notch) { const q = Math.abs(a - na) / w; if (q < 1) nr -= d * (1 - q) * k * k * 2; }
    x *= nr / r; z *= nr / r;
    const y = -k * k * 0.1 + Math.pow(Math.abs(x) / rad, 3) * 0.17 + Math.sin(a * 5 + 1) * 0.018 * k + (z > 0 ? 0.05 * k * k * (z / rad) : 0);   // ala vencida atrás, levantada a los lados, libre al frente (se ven los ojos)
    p.setXYZ(i, x, y, z); }
  ring.computeVertexNormals();
  const brim = new THREE.Mesh(ring, m); brim.castShadow = brim.receiveShadow = true; g.add(brim);
  const eg = ring.clone(); { const q = eg.attributes.position; for (let i = 0; i < q.count; i++) { const x = q.getX(i), z = q.getZ(i), r = Math.hypot(x, z); q.setXYZ(i, x * (1 + 0.014 / r), q.getY(i) - 0.012, z * (1 + 0.014 / r)); } }
  const edge = new THREE.Mesh(eg, new THREE.MeshBasicMaterial({ color: INK, side: THREE.DoubleSide })); g.add(edge);
  const cg = new THREE.CylinderGeometry(0.17, 0.225, 0.2, 32, 3); const c = part(cg, m, 0.012); c.position.y = 0.09; c.scale.z = 0.95; g.add(c);
  const tg = new THREE.SphereGeometry(0.172, 26, 12, 0, Math.PI * 2, 0, Math.PI / 2); const t = part(tg, m, 0.012); t.position.y = 0.185; t.scale.set(1, 0.42, 0.95); t.rotation.z = 0.1; g.add(t);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.225, 0.234, 0.05, 32, 1, true), cloth(0x1c1610)); band.position.y = 0.03; band.scale.z = 0.96; g.add(band);
  return g;
}
// sombrero llanero entero (pelo e' guama): ala ancha plana, copa baja
function sombreroLlanero(g, col, band = 0x2a1c12, rad = 0.46) {
  const h = new THREE.Group(); h.position.y = 0.195; g.head.add(h); const m = new THREE.MeshStandardMaterial({ color: col, roughness: 0.8 });
  const bg = new THREE.CylinderGeometry(rad, rad + 0.01, 0.026, 56, 2);
  { const p = bg.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, p.getY(i) + Math.pow(Math.abs(x) / rad, 3) * 0.085 - (z > 0 ? 0.02 * (z / rad) : 0)); } bg.computeVertexNormals(); }
  h.add(part(bg, m, 0.01));
  const c = part(new THREE.CylinderGeometry(0.17, 0.215, 0.17, 30), m, 0.011); c.position.y = 0.085; c.scale.z = 0.92; h.add(c);
  const t = part(new THREE.SphereGeometry(0.172, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), m, 0.011); t.position.y = 0.168; t.scale.set(1, 0.38, 0.92); h.add(t);
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.213, 0.221, 0.045, 30), cloth(band)); b.position.y = 0.035; b.scale.z = 0.935; h.add(b);
  g.hat = h; return h;
}

// =================================================================== CARA DEL SILBÓN
const grietas = (() => { const r = rng(44), out = []; for (let i = 0; i < 15; i++) { const side = i % 2 ? 1 : 0; let x = side ? 470 - r() * 110 : 40 + r() * 110, y = 30 + r() * 400, a = r() * 6.28; const pts = [[x, y]];
  for (let k = 0; k < 5; k++) { a += (r() - 0.5) * 1.5; x += Math.cos(a) * (12 + r() * 20); y += Math.sin(a) * (12 + r() * 20); pts.push([x, y]); if (k === 2) { const b = a + 1; pts.push([x + Math.cos(b) * 16, y + Math.sin(b) * 16], [x, y]); } } out.push(pts); } return out; })();
FACES.silbon = (g, e, f, color, W, H) => {
  const cx = W / 2, k = f.k ?? 0, gl = f.gl ?? 1, wh = f.whistle ?? 1;
  g.fillStyle = hex(color); g.fillRect(0, 0, W, H); e.fillStyle = '#000'; e.fillRect(0, 0, W, H);
  if (k < 0.5) {                                             // NORMAL: rostro en sombra, dos ojos pequeños
    const s = g.createLinearGradient(0, 0, 0, H); s.addColorStop(0, 'rgba(6,8,10,0.97)'); s.addColorStop(0.62, 'rgba(8,12,12,0.93)'); s.addColorStop(1, 'rgba(10,16,14,0.7)'); g.fillStyle = s; g.fillRect(0, 0, W, H);
    for (const q of [-1, 1]) { const x = cx + q * 66, y = H * 0.5;
      const h = e.createRadialGradient(x, y, 2, x, y, 40); h.addColorStop(0, `rgba(235,255,210,${gl})`); h.addColorStop(0.35, `rgba(170,230,140,${0.55 * gl})`); h.addColorStop(1, 'rgba(60,120,50,0)'); e.fillStyle = h; e.fillRect(x - 44, y - 44, 88, 88);
      g.fillStyle = `rgba(244,255,226,${gl})`; g.beginPath(); g.ellipse(x, y, 15, 19 * (1 - (f.blink || 0) * 0.9), 0, 0, 7); g.fill(); e.fillStyle = `rgba(250,255,235,${gl})`; e.beginPath(); e.ellipse(x, y, 14, 18 * (1 - (f.blink || 0) * 0.9), 0, 0, 7); e.fill(); }
    if (wh > 0) { g.strokeStyle = `rgba(150,180,150,${0.4 * wh})`; g.lineWidth = 7; g.beginPath(); g.ellipse(cx, H * 0.77, 13, 19, 0, 0, 7); g.stroke(); g.fillStyle = `rgba(0,0,0,${wh})`; g.fill(); }
    e.save(); e.globalCompositeOperation = 'lighter'; e.globalAlpha = 0.03; e.drawImage(g.canvas, 0, 0); e.restore(); return; }
  // TENEBROSA
  const s = g.createLinearGradient(0, 0, 0, H); s.addColorStop(0, 'rgba(6,12,10,0.62)'); s.addColorStop(0.4, 'rgba(10,20,14,0.16)'); s.addColorStop(1, 'rgba(150,255,170,0.12)'); g.fillStyle = s; g.fillRect(0, 0, W, H);
  for (const q of [-1, 1]) {                                 // mejillas hundidas
    const h = g.createRadialGradient(cx + q * 118, H * 0.72, 4, cx + q * 118, H * 0.72, 78); h.addColorStop(0, 'rgba(8,16,12,0.72)'); h.addColorStop(1, 'rgba(8,16,12,0)'); g.fillStyle = h; g.fillRect(0, H * 0.4, W, H * 0.6); }
  g.lineCap = 'round'; g.lineJoin = 'round';                  // piel agrietada (barro seco)
  for (const [lw, col] of [[9, 'rgba(190,225,190,0.28)'], [5, 'rgba(10,18,14,0.92)']]) { g.lineWidth = lw; g.strokeStyle = col; for (const c of grietas) { g.beginPath(); c.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke(); } }
  const ey = H * 0.4;
  for (const q of [-1, 1]) { const x = cx + q * 80;           // cuencas hondas con ojos blancos huecos que brillan
    const h = g.createRadialGradient(x, ey, 30, x, ey, 104); h.addColorStop(0, 'rgba(0,0,0,1)'); h.addColorStop(0.62, 'rgba(2,6,5,0.95)'); h.addColorStop(1, 'rgba(2,6,5,0)'); g.fillStyle = h; g.fillRect(x - 108, ey - 108, 216, 216);
    g.fillStyle = '#020403'; g.beginPath(); g.ellipse(x, ey, 64, 78, q * 0.2, 0, 7); g.fill();
    g.save(); g.translate(x, ey + 4); g.rotate(q * 0.2); const w = g.createRadialGradient(0, 0, 4, 0, 0, 52); w.addColorStop(0, '#ffffff'); w.addColorStop(0.75, '#f2fff2'); w.addColorStop(1, '#a8d8b4'); g.fillStyle = w; g.beginPath(); g.ellipse(0, 0, 37, 49, 0, 0, 7); g.fill(); g.restore();
    e.save(); e.translate(x, ey + 4); e.rotate(q * 0.2); const w2 = e.createRadialGradient(0, 0, 4, 0, 0, 50); w2.addColorStop(0, `rgba(255,255,255,${gl})`); w2.addColorStop(0.8, `rgba(205,255,215,${0.8 * gl})`); w2.addColorStop(1, 'rgba(120,220,140,0)'); e.fillStyle = w2; e.beginPath(); e.ellipse(0, 0, 38, 50, 0, 0, 7); e.fill(); e.restore(); }
  g.strokeStyle = 'rgba(6,12,10,0.95)';                       // entrecejo hundido
  g.lineWidth = 15; for (const q of [-1, 1]) { g.beginPath(); g.moveTo(cx + q * 18, ey - 58); g.quadraticCurveTo(cx + q * 66, ey - 104, cx + q * 138, ey - 74); g.stroke(); }
  g.lineWidth = 5; for (const q of [-1, 1]) { g.beginPath(); g.moveTo(cx + q * 8, ey - 40); g.lineTo(cx + q * 12, ey - 8); g.stroke(); }
  const my = H * 0.785, mo = f.open ?? 1;                     // boca alargada y fruncida: agujero alto y angosto con pliegues
  const sh = g.createRadialGradient(cx, my, 14, cx, my, 86); sh.addColorStop(0, 'rgba(6,12,10,0.85)'); sh.addColorStop(1, 'rgba(6,12,10,0)'); g.fillStyle = sh; g.fillRect(cx - 90, my - 90, 180, 180);
  g.lineWidth = 5; g.strokeStyle = 'rgba(6,14,10,0.95)'; for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283; g.beginPath(); g.moveTo(cx + Math.cos(a) * 25, my + Math.sin(a) * 41); g.lineTo(cx + Math.cos(a) * (46 + (i % 3) * 8), my + Math.sin(a) * (62 + (i % 3) * 7)); g.stroke(); }
  g.fillStyle = '#000'; g.beginPath(); g.ellipse(cx, my, 16 + 6 * mo, 28 + 14 * mo, 0, 0, 7); g.fill();
  e.save(); e.globalCompositeOperation = 'lighter'; e.globalAlpha = f.emis ?? 0.05; e.drawImage(g.canvas, 0, 0); e.restore();
};

// =================================================================== EL SILBÓN
export const SILBON_SKIN = 0x84a68c;
export const SDIM = { hip: 1.74, spine: 0.78, neck: 0.1, upper: 0.74, fore: 0.72, thigh: 0.9, shin: 0.82 };
function dedos(el, foreL, mat, side) {                       // dedos largos y huesudos
  const g = new THREE.Group(); g.position.y = -foreL - 0.05; el.add(g); const out = [];
  for (let i = 0; i < 4; i++) { const f = new THREE.Group(); f.position.set((i - 1.5) * 0.026, -0.025, 0.012); f.rotation.z = (i - 1.5) * 0.1; g.add(f);
    const a = part(capDown(0.075, 0.0125, 8), mat, 0.006); f.add(a); const k = new THREE.Group(); k.position.y = -0.082; f.add(k); k.add(part(capDown(0.07, 0.0105, 8), mat, 0.006)); out.push({ f, k }); }
  const th = new THREE.Group(); th.position.set(-side * 0.045, 0.0, 0.03); th.rotation.set(-0.5, 0, -side * 0.7); g.add(th); th.add(part(capDown(0.075, 0.0125, 8), mat, 0.006));
  return { g, curl(c) { out.forEach(({ f, k }) => { f.rotation.x = -c * 0.9; k.rotation.x = -c * 1.15; }); } };
}
export function silbon() {
  const S = gomita({ color: SILBON_SKIN, shoe: SILBON_SKIN, dim: SDIM, outfit: { shirt: 0x6e6a58, sleeve: 0x6e6a58, pants: 0x4c4638, torsoW: 0.32 } });
  const skin = gummy(SILBON_SKIN, { roughness: 0.32, clearcoat: 0.75, clearcoatRoughness: 0.3, sheen: 1, sheenColor: new THREE.Color(0xb8f0c4), sheenRoughness: 0.35, emissiveIntensity: 0.12, transparent: true, opacity: 0.86 });
  const shirtM = cloth(0xffffff, { map: wornTex(0x77725e, 3), roughness: 0.95 }), pantM = cloth(0xffffff, { map: wornTex(0x544c3a, 8), roughness: 0.95 });
  // ropa vieja y remendada
  S.torso.traverse(o => { if (o.isMesh && o.material.color?.getHex() === 0x6e6a58) o.material = shirtM; });
  S.neck.traverse(o => { if (o.isMesh && o.material.color?.getHex() === 0x6e6a58) o.material = shirtM; });
  S.hips.traverse(o => { if (o.isMesh && o.material.color?.getHex() === 0x4c4638) o.material = pantM; });
  // antebrazos y canillas de gomita translúcida, puños en jirones
  const D = SDIM; S.hands = {};
  for (const [a, side] of [[S.armL, 1], [S.armR, -1]]) { recolor(a.el.children[0], skin); recolor(a.hand, skin); a.hand.scale.set(0.95, 1.15, 0.7);
    const cuff = ragged(0.062, 0.088, 0.24, 0x77725e, 60 + side, 6); cuff.position.y = 0.04; a.el.add(cuff); S.hands[side] = dedos(a.el, D.fore, skin, side); S.hands[side].curl(0.55); }
  for (const [l, side] of [[S.legL, 1], [S.legR, -1]]) { recolor(l.kn.children[0], skin);
    const cuff = ragged(0.072, 0.11, 0.34, 0x544c3a, 70 + side, 6); cuff.position.y = 0.06; l.kn.add(cuff);
    l.ft.clear();                                              // descalzo: pie largo con dedos
    const fg = new THREE.CapsuleGeometry(0.046, 0.16, 5, 14); fg.rotateX(Math.PI / 2); fg.scale(1.05, 0.62, 1); const ft = part(fg, skin, 0.01); ft.position.set(0, -0.005, 0.075); l.ft.add(ft);
    for (let i = 0; i < 5; i++) { const t = part(new THREE.SphereGeometry(i === (side > 0 ? 0 : 4) ? 0.023 : 0.0165, 10, 8), skin, 0.007); t.position.set((i - 2) * 0.023, -0.012, 0.195 - Math.abs(i - 2) * 0.008); l.ft.add(t); } }
  const hem = ragged(0.165, 0.235, 0.42, 0x77725e, 15, 9); hem.scale.z = 0.72; hem.position.y = 0.05; S.hips.add(hem);
  const cord = new THREE.Mesh(new THREE.TorusGeometry(0.155, 0.017, 8, 28), cloth(0xa08050)); cord.rotation.x = Math.PI / 2; cord.scale.set(1, 0.72, 1); cord.position.y = 0.02; S.hips.add(cord);
  const nk = part(capDown(0.16, 0.05), skin, 0.01); nk.rotation.x = Math.PI; nk.position.y = -0.04; S.neck.add(nk);
  // cabeza larga + labios fruncidos en 3D + sombrero
  S.head.scale.set(0.96, 1.2, 0.98); S.headMat.transparent = false;
  const lipM = gummy(0x6c8f76, { roughness: 0.35 });
  const lips = new THREE.Group(); lips.position.set(0, -0.128, 0.205); S.head.add(lips);
  const lg = new THREE.TorusGeometry(0.036, 0.017, 10, 26); lg.scale(0.85, 1.25, 1.5); lips.add(part(lg, lipM, 0.006));
  const hole = new THREE.Mesh(new THREE.CircleGeometry(0.03, 20), new THREE.MeshBasicMaterial({ color: 0x000000 })); hole.scale.set(0.85, 1.25, 1); hole.position.z = 0.012; lips.add(hole);
  const hat = sombreroRoto(); hat.position.set(0, 0.222, -0.03); hat.scale.set(1, 0.84, 1); hat.rotation.x = -0.1; S.head.add(hat); S.hat = hat;
  // saco colgado al hombro derecho (queda a la espalda)
  const SA = saco(1.15); S.sack = SA; S.torso.add(SA.root);
  SA.root.position.set(-0.2, D.spine - 0.62, -0.36); SA.root.rotation.set(0.12, 0.4, 0.12);
  // luces propias: verde desde abajo (sólo la cara tenebrosa) y brillo de ojos
  let last = null;
  function cara(k, o = {}) { S.headMat.emissiveIntensity = 3; S.face({ custom: 'silbon', skin: SILBON_SKIN, k, gl: 1, open: 1, whistle: 1, blink: 0, ...o }); lips.visible = k > 0.5; const p = o.pucker ?? 1; lips.scale.set(1, 1, 0.6 + p); }
  cara(0);
  return Object.assign(S, { cara, lips, skin, foot: 0.045,
    hombro(k) { SA.root.visible = k; },
    height: 3.4 });
}
// poses del Silbón (piernas y brazos largos)
export const S_CARGA = { armR: [0.35, 0.62, 2.5, -0.28] };           // mano al hombro sujetando el saco
export function silbonWalk(ph, k = 1) {                         // zancada lenta, larguísima y encorvada
  const s = Math.sin(ph), c = Math.cos(ph);
  return { bob: (Math.abs(c) - 1) * 0.1 * k, lean: 0.16, side: s * 0.035 * k, turn: s * 0.07 * k, headX: -0.02, headZ: -s * 0.04,
    armL: [-s * 0.5 * k, 0.07, 0.2 + Math.max(0, -s) * 0.3, 0], ...S_CARGA,
    legL: [s * 0.44 * k, 0.015, Math.max(0, Math.sin(ph + Math.PI / 2)) * 0.7 * k + 0.05], legR: [-s * 0.44 * k, 0.015, Math.max(0, Math.sin(ph - Math.PI / 2)) * 0.7 * k + 0.05] };
}
export const S_SENTADO = (asiento = 0.5) => ({ bob: asiento + 0.06 - SDIM.hip, lean: 0.3, headX: 0.0, legL: [1.88, 0.2, 1.95], legR: [1.88, 0.2, 1.95], armL: [0.55, 0.35, 0.7, 0], armR: [0.55, 0.35, 0.7, 0] });

// =================================================================== HUMANOS
const pantRoll = (g, skinCol, cuffCol) => { const m = gummy(skinCol); for (const l of [g.legL, g.legR]) { recolor(l.kn.children[0], m);
  const c = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.07, 0.075, 18), cloth(cuffCol)); c.position.y = -0.1; l.kn.add(c); const u = part(capDown(0.06, 0.057), cloth(cuffCol), 0.01); l.kn.add(u); } g.shinMat = m; };
// EL JOVEN: gomita naranja, camisa y pantalón remangado, sombrero
export const JOVEN = 0xff8c2e;
export const joven = () => { const g = gomita({ color: JOVEN, shoe: 0x8a5a30, finger: true, outfit: { shirt: 0xf6eedc, sleeve: 0xf6eedc, pants: 0x4a6a96, torsoW: 0.33, paliacate: true } });
  pantRoll(g, JOVEN, 0x5c7ca8); sombreroLlanero(g, 0xe0c07c, 0x8a2a1c, 0.43);
  const s0 = g.setSkin; g.setSkin = (c, e) => { s0(c, e); g.shinMat.color.set(c); g.shinMat.emissive.set(c); }; return g; };
export const JOVEN_CAPRICHO = { blink: 0, lid: 0, brow: 'angry', mouth: 'frown', look: [0, 0] };
export const JOVEN_EXIGE = { blink: 0, lid: 0, brow: 'angry', mouth: 'open', look: [0.2, 0] };
export const JOVEN_FURIA = { blink: 0, lid: 0, brow: 'evil', mouth: 'grit', pupil: 0.6, look: [0, 0] };
// EL PADRE: gomita café, hombre mayor, sombrero
export const padre = () => { const g = gomita({ color: 0x96603a, mustache: true, shoe: 0x4a3020, outfit: { shirt: 0x5a8a86, sleeve: 0x5a8a86, pants: 0x5a4a38, belt: 0x3a2414, torsoW: 0.35 } });
  sombreroLlanero(g, 0x7a5432, 0x2a1a10, 0.45); g.face({ age: 0.6, mustacheCol: '#8a8078' }); return g; };
export const sombreroPadre = () => { const h = { head: new THREE.Group() }; const s = sombreroLlanero(h, 0x7a5432, 0x2a1a10, 0.45); s.position.y = 0; return h.head; };
// EL ABUELO: gomita color miel, bigote blanco, sombrero negro y liquiliqui crema
export const abuelo = () => { const g = gomita({ color: 0xe8a838, mustache: true, shoe: 0x3a2418, finger: true, outfit: { shirt: 0xf2e6c8, sleeve: 0xf2e6c8, pants: 0xe2d4b2, belt: 0x4a2a16, torsoW: 0.35 } });
  sombreroLlanero(g, 0x33261e, 0xc8a050, 0.46); g.F.mustache = false; g.face({ age: 1 });
  const wm = cloth(0xfdfaf2, { roughness: 0.9, emissive: 0xffffff, emissiveIntensity: 0.12 }), mo = new THREE.Group(); mo.position.set(0, -0.088, 0.212); g.head.add(mo);   // bigote blanco de verdad
  for (const q of [-1, 1]) { const c = new THREE.CatmullRomCurve3([V(0, 0.012, 0.006), V(q * 0.05, 0.02, 0.012), V(q * 0.1, -0.004, 0.0), V(q * 0.135, -0.05, -0.022)]); const tg = new THREE.TubeGeometry(c, 18, 0.024, 10); { const p = tg.attributes.position, o = V(0, 0, 0); for (let i = 0; i < p.count; i++) { const u = Math.floor(i / 11) / 18; c.getPointAt(u, o); const f = 0.55 + 0.75 * Math.sin(Math.min(1, u * 1.15 + 0.12) * Math.PI); p.setXYZ(i, o.x + (p.getX(i) - o.x) * f, o.y + (p.getY(i) - o.y) * f, o.z + (p.getZ(i) - o.z) * f); } tg.computeVertexNormals(); } mo.add(part(tg, wm, 0.007)); }
  const gold = new THREE.MeshStandardMaterial({ color: 0xd8a840, metalness: 0.9, roughness: 0.3 }); for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.013, 10, 8), gold); b.position.set(0, 0.36 - i * 0.085, 0.107); g.torso.add(b); }
  return g; };
export const ABUELO_FURIA = { blink: 0, brow: 'angry', mouth: 'flat', look: [0, 0] };
// EL LLANERO de la noche: gomita azul verdosa con ruana
export const llanero = () => { const g = gomita({ color: 0x3fb8a4, mustache: true, shoe: 0x4a3020, outfit: { shirt: 0xe8b84a, sleeve: 0xe8b84a, pants: 0x3a3a5a, belt: 0x3a2414, torsoW: 0.34 } });
  sombreroLlanero(g, 0xc89a5c, 0x3a2214, 0.44); return g; };
// LA FAMILIA (las mujeres, sin vello facial)
export const familia = () => ({
  mama: gomita({ color: 0xff8fa4, shoe: 0x8a3a4a, hair: { color: 0x2a1810, style: 'bun' }, outfit: { shirt: 0xf4f0e6, sleeve: 0xf4f0e6, torsoW: 0.31 }, dress: { color: 0xf4f0e6, len: 0.6, flare: 0.25 } }),
  papa: gomita({ color: 0x6fc06a, mustache: true, shoe: 0x4a3020, hair: { color: 0x2a1a12, style: 'short' }, outfit: { shirt: 0xdfe8f0, sleeve: 0xdfe8f0, pants: 0x7a8aa0, torsoW: 0.34 } }),
  nina: gomita({ color: 0xffd048, scale: 0.72, shoe: 0x8a5a9a, hair: { color: 0x3a2214, style: 'pigtails' }, outfit: { shirt: 0xf2a8c8, sleeve: 0xf2a8c8, torsoW: 0.3 }, dress: { color: 0xf2a8c8, len: 0.5, flare: 0.22 } }),
  nino: gomita({ color: 0x5ab0f0, scale: 0.7, shoe: 0x3a4a6a, hair: { color: 0x2a1a12, style: 'short' }, outfit: { shirt: 0xffe9a0, sleeve: 0xffe9a0, pants: 0x5a7aa0, torsoW: 0.32 } }) });
export const MIEDO = { brow: 'worried', mouth: 'o', pupil: 0.55, look: [0, 0], blink: 0, lid: 0 };
export const SUSTO = { brow: 'raised', mouth: 'scream', pupil: 0.45, look: [0, 0.1], blink: 0, lid: 0 };
export const DUERME = { brow: 'neutral', mouth: 'flat', blink: 1, look: [0, 0] };

// =================================================================== LÁTIGO (siempre lejos de la gente)
export function latigo(n = 26, L = 2.2) {
  const root = new THREE.Group(); const m = cloth(0x3a2212, { roughness: 0.6 });
  const h = part(new THREE.CylinderGeometry(0.02, 0.024, 0.26, 10), cloth(0x6a3e1e), 0.006); root.add(h);
  const beads = []; for (let i = 0; i < n; i++) { const r = lerp(0.017, 0.006, i / n); const b = new THREE.Mesh(new THREE.CapsuleGeometry(r, L / n, 3, 7), m); b.castShadow = true; root.add(b); beads.push(b); }
  const up = V(0, 1, 0);
  return { root, shape(fn) { let a = fn(0); for (let i = 0; i < n; i++) { const b = fn((i + 1) / n), d = b.clone().sub(a); beads[i].position.copy(a).addScaledVector(d, 0.5); beads[i].scale.y = d.length() / (L / n); beads[i].quaternion.setFromUnitVectors(up, d.normalize()); a = b; } },
    enrollado() { this.shape(k => { const a = k * Math.PI * 7; const r = 0.13 + 0.012 * Math.sin(a * 0.7); return V(Math.sin(a) * 0.02 + 0.02, -0.16 + Math.cos(a) * r, Math.sin(a) * r); }); } };
}

// =================================================================== CUADRÚPEDOS (perro, venado, cebú)
const eyeBlack = new THREE.MeshPhysicalMaterial({ color: 0x140c08, roughness: 0.12, clearcoat: 0.8 });
const toothM = new THREE.MeshPhysicalMaterial({ color: 0xfaf6ea, roughness: 0.25, clearcoat: 0.6, emissive: 0x4a4638, emissiveIntensity: 0.3 });
function pelajeTex(base, spots, seed, n = 9, big = 60) {
  const r = rng(seed); const t = canvasTex(512, 512, (g, W, H) => { g.fillStyle = base; g.fillRect(0, 0, W, H);
    for (let i = 0; i < n; i++) { g.fillStyle = spots[i % spots.length]; g.beginPath(); const x = r() * W, y = r() * H; for (let k = 0; k <= 12; k++) { const a = k / 12 * 6.283, q = big * (0.6 + r() * 0.7); g[k ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q); } g.fill(); }
    for (let i = 0; i < 2600; i++) { g.strokeStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,240,220'},${r() * 0.12})`; const x = r() * W, y = r() * H; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 2, y + 9); g.stroke(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
const furMat = (map, o = {}) => new THREE.MeshPhysicalMaterial({ color: 0xffffff, map, roughness: 0.5, clearcoat: 0.35, clearcoatRoughness: 0.5, sheen: 0.5, sheenRoughness: 0.5, ...o });
// PERRO de monte (criollo cazador): pecho hondo, cintura fina, hocico largo con dientes, orejas caídas, ojos que brillan
export function perro(k = 0) {
  const C = [['#8a4e26', ['#6e3a1a', '#a4683a'], 0xe8cfa4], ['#2a2422', ['#1a1614', '#3a302a'], 0xc47a3a], ['#e6d6b8', ['#9a5c2c', '#b87a44'], 0xf6ecd8], ['#c0883e', ['#a87030', '#d8a45a'], 0xf2dcb0]][k % 4];
  const fur = furMat(pelajeTex(C[0], C[1], 20 + k, k === 2 ? 7 : 12, k === 2 ? 80 : 40)), light = furMat(pelajeTex(hex(C[2]), [hex(C[2])], 30 + k, 1, 10)), dark = cloth(0x181210, { roughness: 0.35 });
  const earM = furMat(pelajeTex(C[1][0], [C[1][0]], 40 + k, 1, 10));
  const root = new THREE.Group(), body = new THREE.Group(); body.position.y = 0.52; root.add(body);
  const prof = [[0, -0.36], [0.075, -0.34], [0.115, -0.27], [0.115, -0.18], [0.095, -0.06], [0.112, 0.05], [0.145, 0.17], [0.15, 0.25], [0.12, 0.33], [0.06, 0.38], [0, 0.39]];
  const tg = new THREE.LatheGeometry(prof.map(([a, b]) => new THREE.Vector2(a, b)), 26); tg.rotateX(Math.PI / 2); tg.scale(0.86, 1.12, 1); body.add(part(tg, fur, 0.011));
  const ch = part(new THREE.SphereGeometry(0.115, 18, 14), light, 0.009); ch.scale.set(0.82, 1.15, 0.95); ch.position.set(0, -0.045, 0.285); body.add(ch);
  const neck = new THREE.Group(); neck.position.set(0, 0.07, 0.31); body.add(neck);
  const nm = part(new THREE.CapsuleGeometry(0.082, 0.16, 5, 14), fur, 0.01); nm.rotation.x = 0.85; nm.position.set(0, 0.07, 0.07); neck.add(nm);
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.088, 0.013, 8, 24), cloth(0xb83a2a, { roughness: 0.5 })); collar.position.set(0, 0.085, 0.085); collar.rotation.x = -0.72; neck.add(collar);
  const head = new THREE.Group(); head.position.set(0, 0.18, 0.17); neck.add(head);
  const sk = part(new RoundedBoxGeometry(0.19, 0.165, 0.2, 5, 0.075), fur, 0.01); head.add(sk);
  const mz = new RoundedBoxGeometry(0.1, 0.082, 0.18, 4, 0.036); { const p = mz.attributes.position; for (let i = 0; i < p.count; i++) p.setX(i, p.getX(i) * (1 - Math.max(0, p.getZ(i)) * 1.6)); mz.computeVertexNormals(); }
  const mu = part(mz, light, 0.009); mu.position.set(0, -0.022, 0.155); head.add(mu);
  const nose = part(new THREE.SphereGeometry(0.026, 14, 10), dark, 0.004); nose.scale.set(1.2, 0.85, 0.8); nose.position.set(0, 0.008, 0.248); head.add(nose);
  const jaw = new THREE.Group(); jaw.position.set(0, -0.058, 0.07); head.add(jaw);
  const jm = part(new RoundedBoxGeometry(0.074, 0.034, 0.17, 4, 0.016), light, 0.008); jm.position.set(0, -0.012, 0.075); jaw.add(jm);
  const inn = new THREE.Mesh(new THREE.BoxGeometry(0.058, 0.006, 0.13), cloth(0x7a1e2a)); inn.position.set(0, 0.007, 0.075); jaw.add(inn);
  const ton = new THREE.Mesh(new THREE.CapsuleGeometry(0.019, 0.09, 4, 10), cloth(0xe8687a, { roughness: 0.4 })); ton.scale.y = 1; ton.rotation.x = Math.PI / 2 + 0.12; ton.position.set(0, 0.014, 0.1); jaw.add(ton);
  for (const s of [-1, 1]) { for (const [z, h] of [[0.226, 0.034], [0.19, 0.018], [0.165, 0.018]]) { const t = new THREE.Mesh(new THREE.ConeGeometry(0.0085, h, 8), toothM); t.rotation.x = Math.PI; t.position.set(s * 0.03, -0.062 - h * 0.25, z); head.add(t); }
    const t2 = new THREE.Mesh(new THREE.ConeGeometry(0.0075, 0.028, 8), toothM); t2.position.set(s * 0.026, 0.018, 0.145); jaw.add(t2); }
  const eyeM = new THREE.MeshStandardMaterial({ color: 0x201808, emissive: 0xffe070, emissiveIntensity: 1.7, roughness: 0.2 }); const lids = [];
  for (const s of [-1, 1]) { const e = part(new THREE.SphereGeometry(0.0255, 14, 10), eyeM, 0.007); e.position.set(s * 0.056, 0.03, 0.09); head.add(e); const p = new THREE.Mesh(new THREE.SphereGeometry(0.0105, 8, 6), new THREE.MeshBasicMaterial({ color: 0x140a04 })); p.position.set(s * 0.058, 0.03, 0.111); head.add(p);
    const b = part(new THREE.CapsuleGeometry(0.011, 0.04, 3, 8), earM, 0.004); b.position.set(s * 0.052, 0.063, 0.095); b.rotation.set(0, 0, Math.PI / 2 + s * 0.42); head.add(b); }
  const ears = []; for (const s of [-1, 1]) { const e = new THREE.Group(); e.position.set(s * 0.088, 0.062, -0.012); head.add(e); const eg = new THREE.SphereGeometry(0.06, 16, 12); eg.scale(0.28, 1.35, 0.85); eg.translate(0, -0.062, 0); e.add(part(eg, earM, 0.009)); ears.push({ e, s }); }
  const legs = [];
  for (const [x, z, back] of [[-0.075, 0.23, 0], [0.075, 0.23, 0], [-0.08, -0.24, 1], [0.08, -0.24, 1]]) { const hp = new THREE.Group(); hp.position.set(x, -0.04, z); body.add(hp);
    if (back) { const th = part(new THREE.SphereGeometry(0.085, 16, 12), fur, 0.009); th.scale.set(0.62, 1.25, 0.95); th.position.y = -0.045; hp.add(th); }
    hp.add(part(capDown(0.21, back ? 0.034 : 0.036), fur, 0.009)); const kn = new THREE.Group(); kn.position.y = -0.22; hp.add(kn); kn.add(part(capDown(0.2, 0.0245), k === 1 ? light : fur, 0.009));
    const pg = new THREE.SphereGeometry(0.036, 14, 10); pg.scale(1, 0.62, 1.4); const pw = part(pg, light, 0.009); pw.position.set(0, -0.235, 0.018); kn.add(pw);
    for (const q of [-1, 0, 1]) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.005, 0.017, 6), dark); c.rotation.x = Math.PI / 2; c.position.set(q * 0.016, -0.24, 0.07); kn.add(c); }
    legs.push({ hp, kn, back }); }
  const tail = new THREE.Group(); tail.position.set(0, 0.07, -0.34); body.add(tail); const tp = []; let cur = tail; for (let i = 0; i < 4; i++) { cur.add(part(capDown(0.075, 0.021 - i * 0.0035), i === 3 ? light : fur, 0.007)); const n = new THREE.Group(); n.position.y = -0.08; cur.add(n); tp.push(cur); cur = n; }
  function pose({ t = 0, run = 0, ph = 0, bark = 0, crouch = 0 } = {}) {    // run 0..1: galope; bark 0..1: boca abierta
    const s = Math.sin(ph), c = Math.cos(ph);
    body.position.y = 0.52 - crouch * 0.1 + run * 0.055 * Math.sin(ph + 0.6); body.rotation.x = run * 0.13 * c - crouch * 0.1;
    legs.forEach((l, i) => { const o = l.back ? Math.PI * 0.85 : 0, d = i % 2 ? 0.35 : 0, a = Math.sin(ph + o + d);
      l.hp.rotation.x = run * a * 0.98 + (1 - run) * (l.back ? 0.22 : -0.04); l.kn.rotation.x = run * (l.back ? 0.45 + 0.65 * Math.max(0, Math.cos(ph + o + d)) : 0.15 + 1.05 * Math.max(0, Math.cos(ph + o + d))) * (l.back ? -1 : 1) * (l.back ? -1 : 1) + (1 - run) * (l.back ? -0.42 : 0.06) + crouch * 0.4; });
    neck.rotation.x = -run * 0.13 * c + 0.12 * run - bark * 0.24; head.rotation.x = -0.02 - run * 0.1 + bark * 0.02; jaw.rotation.x = 0.1 + bark * 0.62 + run * 0.12;
    ears.forEach(({ e, s: q }) => { e.rotation.set(run * (0.75 + 0.35 * c), 0, q * (0.22 + run * (0.4 + 0.3 * s))); });
    tail.rotation.x = 1.15 + run * 0.7 + 0.12 * s; tp.slice(1).forEach((n, i) => { n.rotation.x = 0.16 + run * 0.06 * Math.sin(ph + i); n.rotation.z = (1 - run) * Math.sin(t * 13) * 0.22; });
  }
  pose({}); return { root, body, head, neck, jaw, legs, pose, eyes: eyeM, height: 0.9 };
}
// base para venado y cebú
function herbivoro({ fur, light, hoof = 0x2a1e16, H = 0.62, L = 0.5, r = 0.17, neckL = 0.34, neckA = 0.55, headS = 1, legR = 0.034 }) {
  const root = new THREE.Group(), body = new THREE.Group(); body.position.y = H + r * 0.7; root.add(body);
  const prof = [[0, -L], [r * 0.62, -L * 0.94], [r * 0.95, -L * 0.72], [r, -L * 0.35], [r * 1.04, 0.05 * L], [r * 1.05, L * 0.45], [r * 0.9, L * 0.78], [r * 0.5, L * 0.97], [0, L]];
  const tg = new THREE.LatheGeometry(prof.map(([a, b]) => new THREE.Vector2(a, b)), 26); tg.rotateX(Math.PI / 2); tg.scale(0.84, 1.1, 1); body.add(part(tg, fur, 0.013));
  const neck = new THREE.Group(); neck.position.set(0, r * 0.45, L * 0.78); body.add(neck); neck.rotation.x = neckA;
  const ng = new THREE.CylinderGeometry(r * 0.44, r * 0.72, neckL, 16, 3); ng.translate(0, neckL / 2, 0); neck.add(part(ng, fur, 0.012));
  const head = new THREE.Group(); head.position.y = neckL; head.rotation.x = -neckA; head.scale.setScalar(headS); neck.add(head);
  const skl = part(new THREE.SphereGeometry(0.1, 20, 16), fur, 0.011); skl.scale.set(0.92, 0.95, 1.1); head.add(skl);
  const sn = new THREE.CapsuleGeometry(0.056, 0.13, 5, 16); sn.rotateX(Math.PI / 2); const snm = part(sn, fur, 0.01); snm.rotation.x = 0.34; snm.position.set(0, -0.045, 0.125); head.add(snm);
  const mzz = part(new THREE.SphereGeometry(0.056, 16, 12), light, 0.009); mzz.scale.set(1.08, 0.88, 0.8); mzz.position.set(0, -0.082, 0.212); head.add(mzz);
  const no = new THREE.Mesh(new THREE.SphereGeometry(0.03, 12, 8), cloth(0x241a18, { roughness: 0.3 })); no.scale.set(1.25, 0.6, 0.5); no.position.set(0, -0.062, 0.25); head.add(no);
  for (const s of [-1, 1]) { const e = part(new THREE.SphereGeometry(0.0235, 14, 10), eyeBlack, 0.006); e.position.set(s * 0.079, 0.012, 0.062); head.add(e); const h = new THREE.Mesh(new THREE.SphereGeometry(0.0065, 6, 5), new THREE.MeshBasicMaterial({ color: 0xffffff })); h.position.set(s * 0.09, 0.022, 0.08); head.add(h); }
  const legs = []; const hm = cloth(hoof, { roughness: 0.4 });
  for (const [x, z, back] of [[-r * 0.52, L * 0.62, 0], [r * 0.52, L * 0.62, 0], [-r * 0.55, -L * 0.66, 1], [r * 0.55, -L * 0.66, 1]]) { const hp = new THREE.Group(); hp.position.set(x, -r * 0.35, z); body.add(hp); const u = (H + r * 0.35) * 0.5;
    const th = part(new THREE.SphereGeometry(r * 0.5, 14, 10), fur, 0.01); th.scale.set(0.62, 1.35, 0.95); th.position.y = -r * 0.2; hp.add(th);
    hp.add(part(capDown(u, legR * 1.25), fur, 0.01)); const kn = new THREE.Group(); kn.position.y = -u; hp.add(kn); kn.add(part(capDown(u - 0.05, legR), fur, 0.01));
    const hf = part(new THREE.CylinderGeometry(legR * 1.1, legR * 1.4, 0.07, 12), hm, 0.007); hf.position.y = -u + 0.035; kn.add(hf); legs.push({ hp, kn, back }); }
  const tail = new THREE.Group(); tail.position.set(0, r * 0.55, -L * 0.94); body.add(tail);
  function walk(ph, k = 1) { legs.forEach((l, i) => { const o = [0, Math.PI, Math.PI, 0][i], a = Math.sin(ph + o); l.hp.rotation.x = a * 0.42 * k; l.kn.rotation.x = Math.max(0, Math.cos(ph + o)) * 0.6 * k * 1; }); }
  function correr(ph, k = 1) { body.rotation.x = 0.12 * Math.cos(ph) * k; legs.forEach((l, i) => { const a = Math.sin(ph + (l.back ? 2.7 : 0) + (i % 2) * 0.3); l.hp.rotation.x = a * 0.95 * k; l.kn.rotation.x = Math.max(0, Math.cos(ph + (l.back ? 2.7 : 0))) * 1.0 * k; }); }
  return { root, body, neck, head, legs, tail, walk, correr, neckA };
}
export function venado() {
  const fur = furMat(pelajeTex('#c4813e', ['#b07034', '#d09450'], 51, 10, 36)), light = furMat(pelajeTex('#f6e8cc', ['#fff6e2'], 52, 3, 30));
  const A = herbivoro({ fur, light, H: 0.66, L: 0.44, r: 0.165, neckL: 0.36, neckA: 0.42, legR: 0.024 });
  const am = cloth(0xe0c698, { roughness: 0.6 });
  for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(s * 0.045, 0.075, -0.02); g.rotation.set(-0.25, 0, -s * 0.42); A.head.add(g); const c = new THREE.CatmullRomCurve3([V(0, 0, 0), V(s * 0.05, 0.12, -0.03), V(s * 0.07, 0.25, 0.02), V(s * 0.02, 0.37, 0.1)]); g.add(part(new THREE.TubeGeometry(c, 16, 0.0125, 8), am, 0.007));
    for (const [y, a] of [[0.12, 0.8], [0.24, 0.6]]) { const t = part(capDown(0.1, 0.0095, 8), am, 0.006); t.position.set(s * (0.05 + y * 0.05), y, -0.01); t.rotation.set(Math.PI - a, 0, 0); g.add(t); }
    const eg = new THREE.SphereGeometry(0.05, 14, 10); eg.scale(0.55, 1.5, 0.3); eg.translate(0, 0.06, 0); const e = part(eg, fur, 0.008); e.position.set(s * 0.075, 0.045, -0.03); e.rotation.z = -s * 1.05; A.head.add(e); const ei = new THREE.Mesh(eg.clone().scale(0.6, 0.75, 1), light); ei.position.set(s * 0.082, 0.05, -0.018); ei.rotation.z = -s * 1.05; A.head.add(ei); }
  const bl = part(new THREE.SphereGeometry(0.12, 16, 12), light, 0); bl.scale.set(0.85, 0.6, 2.4); bl.position.y = -0.095; A.body.add(bl);
  const tg = new THREE.SphereGeometry(0.05, 12, 10); tg.scale(0.7, 1.4, 0.6); tg.translate(0, -0.04, 0); A.tail.add(part(tg, light, 0.008)); A.tail.rotation.x = 0.5; return A;
}
export function cebu(k = 0) {                                 // ganado llanero: joroba, papada, cuernos y orejas caídas
  const B = [['#e8e2d6', ['#cfc6b6', '#f4f0e8']], ['#a8683a', ['#8e542c', '#bc7c4a']], ['#f0ece2', ['#5a3a26', '#6a4630']]][k % 3];
  const fur = furMat(pelajeTex(B[0], B[1], 61 + k, 8, k === 2 ? 74 : 44)), light = furMat(pelajeTex('#f2d8c4', ['#ecc8b0'], 64, 3, 30));
  const A = herbivoro({ fur, light, H: 0.62, L: 0.82, r: 0.34, neckL: 0.42, neckA: 0.95, headS: 1.65, legR: 0.052 });
  const hp = part(new THREE.SphereGeometry(0.17, 18, 14), fur, 0.012); hp.scale.set(0.75, 1.1, 1.15); hp.position.set(0, 0.42, 0.46); A.body.add(hp);
  const dw = part(new THREE.SphereGeometry(0.15, 16, 12), fur, 0.011); dw.scale.set(0.35, 1.35, 1.2); dw.position.set(0, -0.12, 0.84); A.body.add(dw);
  const hm = cloth(0xe8dcc0, { roughness: 0.4 });
  for (const s of [-1, 1]) { const c = new THREE.CatmullRomCurve3([V(s * 0.05, 0.07, -0.02), V(s * 0.115, 0.085, -0.03), V(s * 0.15, 0.13, -0.02), V(s * 0.145, 0.18, 0.0)]); const hg = new THREE.TubeGeometry(c, 16, 0.0165, 9); { const p = hg.attributes.position, q = V(0, 0, 0); for (let i = 0; i < p.count; i++) { const u = Math.floor(i / 10) / 16; c.getPointAt(Math.min(1, u), q); const f = 1 - 0.88 * u; p.setXYZ(i, q.x + (p.getX(i) - q.x) * f, q.y + (p.getY(i) - q.y) * f, q.z + (p.getZ(i) - q.z) * f); } hg.computeVertexNormals(); } A.head.add(part(hg, hm, 0.005));
    const eg = new THREE.SphereGeometry(0.05, 14, 10); eg.scale(0.35, 1.7, 0.8); eg.translate(0, -0.075, 0); const e = part(eg, fur, 0.008); e.position.set(s * 0.09, 0.03, -0.03); e.rotation.z = s * 0.75; A.head.add(e); }
  A.tail.add(part(capDown(0.5, 0.018), fur, 0.008)); const tf = part(new THREE.SphereGeometry(0.045, 10, 8), cloth(0x2a1e18), 0.007); tf.scale.y = 1.8; tf.position.y = -0.54; A.tail.add(tf); A.tail.rotation.x = 0.12; return A;
}
// GARZA blanca: de pie o volando (cuello en S, pico amarillo, patas largas)
export function garza() {
  const root = new THREE.Group(); const w = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.5, clearcoat: 0.3, side: THREE.DoubleSide, emissive: 0xffffff, emissiveIntensity: 0.08 }), bk = cloth(0xf0b030, { roughness: 0.4 }), lg = cloth(0x2a2420);
  const body = new THREE.Group(); body.position.y = 0.62; root.add(body); const bg = new THREE.SphereGeometry(0.12, 20, 14); bg.scale(0.72, 0.8, 1.65); body.add(part(bg, w, 0.009));
  const tl = part(new THREE.ConeGeometry(0.075, 0.2, 10), w, 0.007); tl.scale.z = 0.4; tl.rotation.x = -Math.PI / 2 - 0.15; tl.position.set(0, -0.01, -0.24); body.add(tl);
  const nk = new THREE.Group(); body.add(nk); const mk = pts => part(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.026, 10), w, 0.008);
  const N1 = mk([V(0, 0.04, 0.16), V(0, 0.16, 0.24), V(0, 0.27, 0.17), V(0, 0.4, 0.2)]), N2 = mk([V(0, 0.03, 0.15), V(0, 0.09, 0.26), V(0, 0.03, 0.3), V(0, 0.08, 0.36)]); nk.add(N1, N2);
  const hd = new THREE.Group(); nk.add(hd); hd.add(part(new THREE.SphereGeometry(0.043, 14, 10).scale(0.85, 0.9, 1.3), w, 0.007)); const b = part(new THREE.ConeGeometry(0.016, 0.17, 8), bk, 0.005); b.rotation.x = Math.PI / 2; b.position.z = 0.125; hd.add(b); for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.0085, 8, 6), eyeBlack); e.position.set(s * 0.034, 0.01, 0.025); hd.add(e); }
  const lgs = new THREE.Group(); lgs.position.set(0, -0.07, -0.02); body.add(lgs); for (const s of [-1, 1]) { const l = part(capDown(0.52, 0.0095, 8), lg, 0.004); l.position.x = s * 0.035; lgs.add(l); }
  const wings = []; for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(s * 0.06, 0.05, 0.05); body.add(g); const sh = new THREE.Shape(); sh.moveTo(0, 0.12); sh.quadraticCurveTo(s * 0.3, 0.2, s * 0.62, 0.02); for (let i = 0; i < 6; i++) sh.lineTo(s * (0.6 - i * 0.1), i % 2 ? -0.13 : -0.19); sh.lineTo(0, -0.12);
    const wg = new THREE.ShapeGeometry(sh, 8); wg.rotateX(Math.PI / 2); const m = new THREE.Mesh(wg, w); m.castShadow = true; g.add(m); wings.push({ g, s }); }
  function pose({ fly = 0, ph = 0 } = {}) { const f = fly > 0.5; N1.visible = !f; N2.visible = f; hd.position.set(0, f ? 0.085 : 0.415, f ? 0.4 : 0.225); lgs.rotation.x = f ? 1.45 : 0; body.position.y = f ? 0 : 0.62;
    wings.forEach(({ g, s }) => { g.rotation.set(0, f ? 0 : s * 1.35, f ? s * (0.15 + 0.7 * Math.sin(ph)) : s * -0.25); g.visible = f; }); }
  pose({}); return { root, pose };
}

// =================================================================== ALCANZAR UN PUNTO (dos huesos): la mano llega a target
const _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _dn = V(0, -1, 0);
export function reach(g, side, target, pole = V(0, -0.3, -1), D = SDIM, handLen = 0.05) {
  const a = side < 0 ? g.armR : g.armL; g.root.updateMatrixWorld(true); const sc = g.root.getWorldScale(V(1, 1, 1)).x;
  const P0 = a.sh.getWorldPosition(V(0, 0, 0)), L1 = D.upper * sc, L2 = (D.fore + handLen) * sc; const d = target.clone().sub(P0); const len = Math.min(d.length(), (L1 + L2) * 0.999); d.normalize();
  const x = (L1 * L1 - L2 * L2 + len * len) / (2 * len), h = Math.sqrt(Math.max(0, L1 * L1 - x * x)); const po = pole.clone().addScaledVector(d, -pole.dot(d)).normalize();
  const el = P0.clone().addScaledVector(d, x).addScaledVector(po, h), hd = P0.clone().addScaledVector(d, len);
  a.sh.parent.getWorldQuaternion(_q).invert(); a.sh.quaternion.setFromUnitVectors(_dn, el.clone().sub(P0).normalize().applyQuaternion(_q)); a.sh.updateMatrixWorld(true);
  a.sh.getWorldQuaternion(_q).invert(); a.el.quaternion.setFromUnitVectors(_dn, hd.clone().sub(el).normalize().applyQuaternion(_q)); a.el.updateMatrixWorld(true); return hd;
}
