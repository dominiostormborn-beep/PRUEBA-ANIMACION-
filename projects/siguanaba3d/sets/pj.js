// Personajes de "La Siguanaba" (estilo oficial Gomitas 3D). Los MISMOS modelos en todas las escenas y en la hoja.
//
// LA SIGUANABA: gomita blanca-perla translúcida, cabello negro larguísimo (hasta la cintura) que brilla con la luna y vestido
// blanco largo y sencillo. Casi siempre de espaldas; sólo se le ve el perfil con una sonrisa. Dos formas:
//   forma(0) HERMOSA    forma(1) TENEBROSA: cabeza de CABALLO blanca-grisácea, ojos rojos, dientes grandes, carcajada y luz roja de abajo.
import { THREE, canvasTex, lerp, rng } from '/engine3d/lib/kit.js';
import { gomita, gummy, DIM, FACES } from '/engine3d/lib/gomita3d.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { part, shell, reach as reach0, MIEDO, SUSTO } from '/projects/silbon3d/sets/pj.js';
export { part, shell, MIEDO, SUSTO };
export { glowSprite, linterna, bandada } from '/projects/chupacabras3d/sets/pj.js';
import { glowSprite } from '/projects/chupacabras3d/sets/pj.js';
export { abuela, AB_SERIA } from '/projects/llorona3d/sets/pj.js';

const INK = 0x16131f;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const cloth = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...o });
const capDown = (len, r, seg = 12) => { const g = new THREE.CapsuleGeometry(r, len, 5, seg); g.translate(0, -len / 2, 0); return g; };
const recolor = (o, mat) => o.traverse(m => { if (m.isMesh && m.material.side !== THREE.BackSide) m.material = mat; });
export const reach = (g, side, target, pole = V(0, -0.3, -1), handLen = 0.05) => reach0(g, side, target, pole, DIM, handLen);

// =================================================================== MELENA: mechones que caen y ondean con el viento
const inkDyn = grow => { const m = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });
  m.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = position + normal * ${grow.toFixed(4)};`); }; return m; };
const hairTex = (() => { let c; return () => c || (c = (() => { const r = rng(5), r2 = rng(5);
  const draw = (g, W, H, em) => { g.fillStyle = em ? '#000' : '#0d0c16'; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 190; i++) { const x = (em ? r2 : r)() * W, a = (em ? r2 : r)(), w = 1 + (em ? r2 : r)() * 3; if (!em) { g.fillStyle = a < 0.5 ? 'rgba(0,0,0,0.6)' : `rgba(${70 + a * 40},${76 + a * 40},${120 + a * 50},${0.16 + a * 0.2})`; g.fillRect(x, 0, w, H); }
      else if (a > 0.35) { for (const [y0, h, k] of [[0.17, 0.12, 0.95], [0.46, 0.16, 0.5], [0.74, 0.12, 0.28]]) { const o = (a - 0.6) * 60, q = g.createLinearGradient(0, H * y0 + o - h * H * 0.6, 0, H * y0 + o + h * H * 0.6); q.addColorStop(0, 'rgba(120,150,235,0)'); q.addColorStop(0.5, `rgba(176,200,255,${k * a * 0.7})`); q.addColorStop(1, 'rgba(120,150,235,0)'); g.fillStyle = q; g.fillRect(x, 0, w, H); } } } };
  const a = canvasTex(256, 512, (g, W, H) => draw(g, W, H, false)), b = canvasTex(256, 512, (g, W, H) => draw(g, W, H, true)); for (const t of [a, b]) { t.wrapS = THREE.RepeatWrapping; t.flipY = false; t.needsUpdate = true; } return [a, b]; })()); })();
export const hairMat = () => { const [a, b] = hairTex(); return new THREE.MeshPhysicalMaterial({ color: 0xffffff, map: a, emissive: 0xffffff, emissiveMap: b, emissiveIntensity: 0.46, roughness: 0.42, clearcoat: 0.22, clearcoatRoughness: 0.4, envMapIntensity: 0.35 }); };
// locks: [{ pts:[Vector3...], w, d, ph }]; NR anillos x NS lados por mechón
function melena(headG, locks, mat, { ink = 0.007 } = {}) {
  const NR = 26, NS = 8, nv = (NR + 1) * NS, pos = new Float32Array(locks.length * nv * 3), uv = new Float32Array(locks.length * nv * 2), idx = [];
  const L = locks.map((l, k) => { const c = new THREE.CatmullRomCurve3(l.pts), C = [], S = []; const p = V(0, 0, 0), tg = V(0, 0, 0);
    for (let i = 0; i <= NR; i++) { c.getPoint(i / NR, p); c.getTangent(i / NR, tg); C.push(p.clone()); const m0 = c.getPoint(Math.max(0.42, i / NR)); const out = V(m0.x, 0, m0.z + (l.tieso ? 0.02 : 0)); if (out.lengthSq() < 1e-6) out.set(0, 0, -1); out.normalize(); S.push(V(0, 1, 0).cross(out).normalize()); }
    for (let i = 0; i <= NR; i++) for (let j = 0; j < NS; j++) { const q = (k * nv + i * NS + j) * 2; uv[q] = (k * 0.37) % 1 + Math.abs(j / NS * 2 - 1) * 0.42; uv[q + 1] = i / NR; }
    for (let i = 0; i < NR; i++) for (let j = 0; j < NS; j++) { const a = k * nv + i * NS + j, b = k * nv + i * NS + (j + 1) % NS; idx.push(a, a + NS, b, b, a + NS, b + NS); }
    return { ...l, C, S }; });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(idx);
  const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; const o = new THREE.Mesh(g, inkDyn(ink)); o.frustumCulled = false; const grp = new THREE.Group(); grp.add(m, o); headG.add(grp);
  const qi = new THREE.Quaternion(), p = V(0, 0, 0), q = V(0, 0, 0), s = V(0, 0, 0), up = V(0, 0, 0), t1 = V(0, 0, 0);
  function update(t = 0, amp = 1, wx = 0, wz = 0) {              // viento: amp = ondas; wx, wz = empuje sostenido (espacio de la cabeza)
    qi.copy(headG.quaternion).invert(); const P = []; let o3 = 0;
    for (const l of L) { P.length = 0;
      for (let i = 0; i <= NR; i++) { p.copy(l.C[i]); const v = Math.max(0, (0.02 - p.y)) / 0.85, sw = Math.min(1, Math.max(0, (0.02 - p.y) / 0.5)); const k = sw * sw * (3 - 2 * sw);
        q.copy(p).applyQuaternion(qi); p.lerp(q, k * 0.94);       // la parte baja no gira con la cabeza: cuelga sobre la espalda
        const w = v * v * amp, a = l.ph;
        p.x += (Math.sin(t * 2.1 + p.y * 5 + a) * 0.06 + Math.sin(t * 3.7 + p.y * 9 + a * 2.3) * 0.025) * w + wx * v * v * (0.8 + 0.35 * Math.sin(t * 2.6 + a));
        p.z += (Math.cos(t * 1.8 + p.y * 4 + a * 1.4) * 0.04) * w + wz * v * v * (0.8 + 0.3 * Math.cos(t * 2.2 + a)); p.y += Math.abs(wx) * v * v * 0.34 + Math.sin(t * 1.9 + a) * 0.012 * w; P.push(p.clone()); }
      for (let i = 0; i <= NR; i++) { const u = i / NR, f = Math.min(1, 0.12 + u * 6) * (1 - Math.pow(u, 3.2) * 0.93); t1.copy(P[Math.min(NR, i + 1)]).sub(P[Math.max(0, i - 1)]).normalize(); s.copy(l.S[i]).addScaledVector(t1, -l.S[i].dot(t1)).normalize(); up.crossVectors(s, t1);
        for (let j = 0; j < NS; j++) { const a = j / NS * 6.2832, c = Math.cos(a) * l.w * f, d = Math.sin(a) * l.d * f; pos[o3++] = P[i].x + s.x * c + up.x * d; pos[o3++] = P[i].y + s.y * c + up.y * d; pos[o3++] = P[i].z + s.z * c + up.z * d; } } }
    g.attributes.position.needsUpdate = true; g.computeVertexNormals(); }
  update(); return { group: grp, update, mat };
}

// =================================================================== LOFT (secciones suaves a lo largo de z): [z, medioAncho, arriba, abajo, cuadratura]
function loft(secs, { steps = 44, N = 32 } = {}) {
  const c = secs.map(s => V(s[1], s[2], s[3])), pos = [], uv = [], idx = [], n = secs.length - 1;
  const cr = (a, b, d, e, t) => 0.5 * (2 * b + (d - a) * t + (2 * a - 5 * b + 4 * d - e) * t * t + (3 * b - a - 3 * d + e) * t ** 3);
  for (let i = 0; i <= steps; i++) { const x = i / steps * n, k = Math.min(n - 1, Math.floor(x)), t = x - k, g = q => cr(secs[Math.max(0, k - 1)][q], secs[k][q], secs[k + 1][q], secs[Math.min(n, k + 2)][q], t);
    const z = g(0), w = Math.max(0.002, g(1)), hi = g(2), lo = g(3), e = 2 / g(4), my = (hi + lo) / 2, h = Math.max(0.002, (hi - lo) / 2);
    for (let j = 0; j <= N; j++) { const a = j / N * 6.2832, cc = Math.cos(a), ss = Math.sin(a); pos.push(w * Math.sign(cc) * Math.abs(cc) ** e, my + h * Math.sign(ss) * Math.abs(ss) ** e, z); uv.push(j / N, i / steps); }
    if (i < steps) for (let j = 0; j < N; j++) { const a = i * (N + 1) + j, b = a + N + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); } }
  for (const [i, f] of [[0, 1], [steps, 0]]) { const s = secs[i ? n : 0], ci = pos.length / 3; pos.push(0, (s[2] + s[3]) / 2, s[0]); uv.push(0.5, i ? 1 : 0); for (let j = 0; j < N; j++) { const a = i * (N + 1) + j; f ? idx.push(ci, a + 1, a) : idx.push(ci, a, a + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  { const nn = g.attributes.normal; for (let i = 0; i <= steps; i++) { const a = i * (N + 1), b = a + N, x = nn.getX(a) + nn.getX(b), y = nn.getY(a) + nn.getY(b), z = nn.getZ(a) + nn.getZ(b), l = Math.hypot(x, y, z) || 1; for (const k of [a, b]) nn.setXYZ(k, x / l, y / l, z / l); } }   // sin costura
  return g;
}

// =================================================================== CABEZA DE CABALLO TENEBROSA
export const CAB_SKIN = 0xdcd8e2;
const cabTex = () => { const r = rng(17); return canvasTex(1024, 1024, (g, W, H) => { const q = g.createLinearGradient(0, H, 0, 0); q.addColorStop(0, '#d9d5e0'); q.addColorStop(0.45, '#d2cdd9'); q.addColorStop(0.72, '#b3a9b8'); q.addColorStop(0.9, '#85788c'); q.addColorStop(1, '#6c5f74'); g.fillStyle = q; g.fillRect(0, 0, W, H);
  const at = (u, v) => [u * W, (1 - v) * H]; g.lineCap = 'round';
  for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '90,80,110' : '255,255,255'},${0.04 + r() * 0.08})`; g.beginPath(); g.ellipse(r() * W, r() * H, 14 + r() * 60, 10 + r() * 40, r() * 3, 0, 7); g.fill(); }
  for (const u of [0.13, 0.37]) { const [x, y] = at(u, 0.36), h = g.createRadialGradient(x, y, 6, x, y, 130); h.addColorStop(0, 'rgba(30,16,34,0.95)'); h.addColorStop(0.45, 'rgba(48,30,54,0.7)'); h.addColorStop(1, 'rgba(60,40,66,0)'); g.fillStyle = h; g.fillRect(x - 140, y - 140, 280, 280); }   // cuencas
  g.strokeStyle = 'rgba(40,26,46,0.75)'; for (let i = 0; i < 6; i++) { g.lineWidth = 7 - i * 0.6; const [x0, y0] = at(0.1, 0.66 + i * 0.03), [x1, y1] = at(0.4, 0.66 + i * 0.03); g.beginPath(); g.moveTo(x0, y0 + 14); g.quadraticCurveTo(W * 0.25, y0 - 20 - i * 2, x1, y1 + 14); g.stroke(); }   // arrugas del hocico
  g.lineWidth = 5; for (const s of [0, 1]) for (let i = 0; i < 5; i++) { const u0 = s ? 0.5 : 0.0; g.beginPath(); const [x, y] = at(Math.abs(u0 - 0.015 - i * 0.012 * (s ? 1 : -1)), 0.42 + i * 0.02); g.moveTo(x, y); g.quadraticCurveTo(x + (s ? -40 : 40), y - 60, x + (s ? -10 : 10), y - 130); g.stroke(); }
  g.lineWidth = 3; g.strokeStyle = 'rgba(70,50,80,0.45)'; for (let i = 0; i < 18; i++) { let x = r() * W, y = r() * H, a = r() * 6; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 5; k++) { a += (r() - 0.5) * 1.4; x += Math.cos(a) * 26; y += Math.sin(a) * 26; g.lineTo(x, y); } g.stroke(); } }); };
const toothM = () => new THREE.MeshPhysicalMaterial({ color: 0xf6eccb, roughness: 0.22, clearcoat: 0.8, emissive: 0x5a4a30, emissiveIntensity: 0.35 });
export function cabezaCaballo() {
  const root = new THREE.Group(), sk = gummy(0xffffff, { map: cabTex(), roughness: 0.34, clearcoat: 0.7, clearcoatRoughness: 0.28, sheen: 1, sheenColor: new THREE.Color(0xc8c0dc), emissive: 0xd8d0e8, emissiveIntensity: 0.05 });
  const plain = gummy(0xb7adbd, { roughness: 0.36, clearcoat: 0.6 }), dark = gummy(0x6f6277, { roughness: 0.35, clearcoat: 0.6 }), black = new THREE.MeshBasicMaterial({ color: 0x050106 }), gum = new THREE.MeshPhysicalMaterial({ color: 0x9a2434, roughness: 0.2, clearcoat: 1, emissive: 0x500810, emissiveIntensity: 0.5 }), throat = new THREE.MeshStandardMaterial({ color: 0x3a050c, roughness: 0.4, emissive: 0x3a0408, emissiveIntensity: 0.6, side: THREE.DoubleSide }), tm = toothM();
  const add = (p, geo, mt, x = 0, y = 0, z = 0, gr = 0.009) => { const o = part(geo, mt, gr); o.position.set(x, y, z); p.add(o); return o; };
  // cráneo + mandíbula superior
  add(root, loft([[-0.2, 0.06, 0.09, -0.05, 2], [-0.15, 0.14, 0.165, -0.12, 2.1], [-0.05, 0.178, 0.205, -0.16, 2.2], [0.06, 0.182, 0.205, -0.135, 2.3], [0.17, 0.152, 0.172, -0.085, 2.4], [0.3, 0.117, 0.128, -0.055, 2.5], [0.43, 0.108, 0.102, -0.046, 2.4], [0.54, 0.13, 0.1, -0.046, 2.3], [0.62, 0.132, 0.078, -0.04, 2.2], [0.67, 0.098, 0.045, -0.026, 2], [0.69, 0.04, 0.02, -0.008, 2]]), sk, 0, 0, 0, 0.012);
  for (const s of [-1, 1]) { const c = add(root, new THREE.SphereGeometry(0.135, 24, 18), sk, s * 0.108, -0.085, 0.015, 0.012); c.scale.set(0.5, 1.05, 1.1); }   // quijadas redondas
  // orejas echadas hacia atrás
  const ears = []; for (const s of [-1, 1]) { const e = new THREE.Group(); e.position.set(s * 0.105, 0.2, -0.03); e.rotation.set(-0.22, 0, -s * 0.42); e.scale.setScalar(1.22); root.add(e); const g = new THREE.LatheGeometry(new THREE.SplineCurve([[0.03, -0.02], [0.054, 0.04], [0.061, 0.095], [0.045, 0.15], [0.02, 0.19], [0.001, 0.2]].map(q => new THREE.Vector2(...q))).getPoints(18), 22); g.scale(1, 1, 0.62); e.add(part(g, plain, 0.01)); const gi = new THREE.SphereGeometry(0.036, 16, 12); gi.scale(1, 2.0, 0.55); gi.translate(0, 0.09, 0.025); e.add(new THREE.Mesh(gi, dark)); ears.push(e); }
  // ojos rojos hundidos, con ceño en V
  const eyeM = new THREE.MeshStandardMaterial({ color: 0x300000, emissive: 0xff1c08, emissiveIntensity: 3.2, roughness: 0.2 }), coreM = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.3, 0.5) }), halos = [], cores = [];
  for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(s * 0.118, 0.135, 0.158); g.rotation.set(-0.16, s * 0.4, 0); g.scale.setScalar(1.14); root.add(g);
    const so = new THREE.Mesh(new THREE.SphereGeometry(0.07, 22, 16), black); so.scale.set(1.05, 0.95, 0.5); g.add(so); const e = new THREE.Mesh(new THREE.SphereGeometry(0.05, 22, 16), eyeM); e.position.z = 0.016; e.scale.set(1.06, 0.96, 0.72); g.add(e);
    const pu = new THREE.Mesh(new THREE.SphereGeometry(0.02, 14, 10), black); pu.position.set(-s * 0.012, -0.004, 0.044); pu.scale.set(0.55, 1.15, 0.45); g.add(pu); const co = new THREE.Mesh(new THREE.SphereGeometry(0.008, 10, 8), coreM); co.position.set(-s * 0.002, 0.018, 0.05); g.add(co); cores.push(co);
    const bz = new THREE.CapsuleGeometry(0.026, 0.12, 5, 12); bz.rotateZ(Math.PI / 2); const br = part(bz, plain, 0.01); br.position.set(0, 0.057, 0.026); br.rotation.z = s * 0.42; g.add(br); const lo = new THREE.CapsuleGeometry(0.014, 0.085, 4, 10); lo.rotateZ(Math.PI / 2); const lb = part(lo, plain, 0.007); lb.position.set(0, -0.055, 0.02); lb.rotation.z = -s * 0.2; g.add(lb);
    const h = glowSprite(0xff2a10, 0.3, 0.5); h.position.set(0, 0, 0.09); g.add(h); halos.push(h); }
  // ollares abiertos
  for (const s of [-1, 1]) { const n = new THREE.Group(); n.position.set(s * 0.078, 0.052, 0.628); n.rotation.set(-0.35, s * 0.55, s * 0.5); root.add(n); n.add(part(new THREE.TorusGeometry(0.03, 0.0135, 10, 22).scale(0.8, 1.25, 1), dark, 0.006)); const h = new THREE.Mesh(new THREE.SphereGeometry(0.029, 14, 10), black); h.scale.set(0.78, 1.2, 0.3); n.add(h); }
  // boca: paladar, garganta, encías y dientes grandes
  const pal = new THREE.Mesh(new RoundedBoxGeometry(0.17, 0.02, 0.5, 3, 0.009), throat); pal.position.set(0, -0.052, 0.36); root.add(pal);
  const th = new THREE.Mesh(new THREE.SphereGeometry(0.105, 18, 14), throat); th.position.set(0, -0.09, 0.14); th.scale.set(0.95, 0.9, 0.7); root.add(th);
  const arco = (p, y, dir, k) => { const c = []; for (let i = -10; i <= 10; i++) { const a = i / 10 * 1.35; c.push(V(Math.sin(a) * 0.092 * k, y, 0.555 + Math.cos(a) * 0.088 * k)); } const G = [V(-0.09 * k, y, 0.2), ...c, V(0.09 * k, y, 0.2)]; p.add(part(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(G), 60, 0.021, 10), gum, 0.005));
    for (let i = 0; i < 6; i++) { const a = (i - 2.5) * 0.4, big = 1 - Math.abs(i - 2.5) * 0.07; const t = part(new RoundedBoxGeometry(0.039 * big, 0.086 * big, 0.026, 3, 0.01), tm, 0.0055); t.position.set(Math.sin(a) * 0.096 * k, y + dir * 0.042, 0.555 + Math.cos(a) * 0.096 * k); t.rotation.set(dir * -0.16, a, (i % 2 ? 0.05 : -0.04)); p.add(t); }
    for (const s of [-1, 1]) for (let i = 0; i < 5; i++) { const t = part(new RoundedBoxGeometry(0.032, 0.05, 0.05, 3, 0.011), tm, 0.005); t.position.set(s * 0.09 * k, y + dir * 0.028, 0.46 - i * 0.055); p.add(t); } };
  arco(root, -0.062, -1, 1);
  const jaw = new THREE.Group(); jaw.position.set(0, -0.09, 0.05); root.add(jaw);
  const jm = loft([[-0.07, 0.06, 0.0, -0.07, 2], [0.0, 0.12, 0.012, -0.09, 2.2], [0.12, 0.112, 0.008, -0.082, 2.4], [0.28, 0.094, 0.0, -0.062, 2.4], [0.42, 0.093, 0.0, -0.058, 2.3], [0.53, 0.108, -0.002, -0.062, 2.2], [0.585, 0.076, -0.01, -0.052, 2], [0.61, 0.03, -0.022, -0.04, 2]]); add(jaw, jm, sk, 0, 0, 0, 0.011);
  const inn = new THREE.Mesh(new RoundedBoxGeometry(0.15, 0.018, 0.5, 3, 0.008), throat); inn.position.set(0, 0.006, 0.28); jaw.add(inn);
  const J = new THREE.Group(); J.position.z = -0.075; jaw.add(J); arco(J, 0.012, 1, 0.9);
  const tg = loft([[0.02, 0.045, 0.02, -0.01, 2], [0.12, 0.052, 0.034, 0.0, 2.1], [0.28, 0.053, 0.036, 0.004, 2.2], [0.42, 0.05, 0.03, 0.004, 2.1], [0.49, 0.03, 0.02, 0.004, 2]]); const tongue = part(tg, new THREE.MeshPhysicalMaterial({ color: 0xc83a52, roughness: 0.2, clearcoat: 1, emissive: 0x5a0a18, emissiveIntensity: 0.4 }), 0.005); tongue.position.set(0, 0.016, 0.02); jaw.add(tongue);
  // músculo de la mejilla: une las dos mandíbulas en la comisura
  const ch = []; for (const s of [-1, 1]) { const g = new THREE.CapsuleGeometry(0.035, 0.1, 5, 14); g.scale(0.55, 1, 1.5); const c = part(g, plain, 0.009); c.position.set(s * 0.1, -0.1, 0.165); root.add(c); ch.push(c); }
  function set({ open = 1, eyes = 1, t = 0 } = {}) { jaw.rotation.x = 0.03 + open * 0.56; tongue.rotation.x = -open * 0.12 + Math.sin(t * 21) * 0.03 * open; tongue.position.y = 0.016 + open * 0.012; ch.forEach(c => { c.scale.y = 0.8 + open * 0.42; c.position.y = -0.09 - open * 0.035; }); eyeM.emissiveIntensity = 3.2 * eyes; halos.forEach(h => { h.material.opacity = 0.5 * eyes; h.visible = eyes > 0.02; }); cores.forEach(c => (c.visible = eyes > 0.3)); ears.forEach((e, i) => { e.rotation.x = -0.22 - 0.12 * Math.sin(t * 9 + i); }); }
  set({}); return { root, jaw, set, skin: sk, eyes: eyeM };
}

// =================================================================== LA SIGUANABA
export const PERLA = 0xf3f0f7;
// rostro de la mujer: ojos entrecerrados con pestañas, labios y una sonrisa de lado (sólo se le ve de perfil)
FACES.perla = (g, e, f, color, W, H) => {
  const cx = W / 2, INKC = '#16131f'; g.fillStyle = '#efeaf6'; g.fillRect(0, 0, W, H); e.fillStyle = '#000'; e.fillRect(0, 0, W, H);
  const q = g.createLinearGradient(0, H * 0.45, 0, H); q.addColorStop(0, 'rgba(120,130,190,0)'); q.addColorStop(1, 'rgba(120,130,190,0.35)'); g.fillStyle = q; g.fillRect(0, 0, W, H);
  for (const s of [-1, 1]) { const x = cx + s * 72, y = H * 0.44; const b = g.createRadialGradient(cx + s * 140, H * 0.64, 4, cx + s * 140, H * 0.64, 54); b.addColorStop(0, 'rgba(255,120,160,0.45)'); b.addColorStop(1, 'rgba(255,120,160,0)'); g.fillStyle = b; g.fillRect(0, 0, W, H);
    g.save(); g.beginPath(); g.ellipse(x, y, 56, 68, 0, 0, 7); g.fillStyle = '#fff'; g.fill(); g.clip(); const lx = (f.look?.[0] ?? 0) * 22; g.fillStyle = '#16131f'; g.beginPath(); g.ellipse(x + lx, y + 18, 27, 36, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x + lx + 9, y + 6, 8, 0, 7); g.fill();
    const lid = y - 68 + 136 * Math.max(0.46, f.blink || 0); g.fillStyle = '#cfc6e2'; g.fillRect(x - 70, y - 80, 140, lid - y + 80); g.restore();
    g.strokeStyle = INKC; g.lineCap = 'round'; g.lineWidth = 11; g.beginPath(); g.ellipse(x, y, 56, 68, 0, 0, 7); g.stroke(); g.lineWidth = 15; g.beginPath(); g.moveTo(x - 56, lid + 2); g.quadraticCurveTo(x, lid + 10, x + 56, lid + 2); g.stroke();
    g.lineWidth = 9; for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(x + s * (54 - i * 5), lid - 4 - i * 10); g.quadraticCurveTo(x + s * (74 - i * 4), lid - 12 - i * 15, x + s * (84 - i * 6), lid - 32 - i * 17); g.stroke(); }
    g.lineWidth = 12; g.beginPath(); g.moveTo(x - s * 36, y - 92); g.quadraticCurveTo(x + s * 14, y - 118, x + s * 56, y - 90); g.stroke(); }
  const my = H * 0.77; g.fillStyle = '#b3233f'; g.strokeStyle = INKC; g.lineWidth = 8; g.beginPath(); g.moveTo(cx - 92, my - 24); g.quadraticCurveTo(cx - 40, my + 6, cx - 12, my - 4); g.quadraticCurveTo(cx, my + 3, cx + 12, my - 4); g.quadraticCurveTo(cx + 40, my + 6, cx + 92, my - 24); g.quadraticCurveTo(cx, my + 72, cx - 92, my - 24); g.fill(); g.stroke();
  g.lineWidth = 7; g.beginPath(); g.moveTo(cx - 88, my - 20); g.quadraticCurveTo(cx, my + 34, cx + 88, my - 20); g.stroke(); g.fillStyle = 'rgba(255,220,230,0.6)'; g.beginPath(); g.ellipse(cx - 20, my + 33, 16, 5, 0.1, 0, 7); g.fill();
  e.save(); e.globalAlpha = 0.1; e.drawImage(g.canvas, 0, 0); e.restore(); };
function dedos(el, foreL, mat, side) { const g = new THREE.Group(); g.position.y = -foreL - 0.03; el.add(g); const out = [];
  for (let i = 0; i < 4; i++) { const f = new THREE.Group(); f.position.set((i - 1.5) * 0.024, -0.034, 0.006); f.rotation.z = (i - 1.5) * 0.09; g.add(f); f.add(part(capDown(0.036, 0.0115, 10), mat, 0.005)); const k = new THREE.Group(); k.position.y = -0.042; f.add(k); k.add(part(capDown(0.034 - Math.abs(i - 1.4) * 0.005, 0.0098, 10), mat, 0.005)); out.push({ f, k }); }
  const th = new THREE.Group(); th.position.set(-side * 0.04, -0.004, 0.022); th.rotation.set(-0.45, 0, -side * 0.75); g.add(th); th.add(part(capDown(0.045, 0.012, 10), mat, 0.005));
  return { g, curl(c) { out.forEach(({ f, k }) => { f.rotation.x = -c * 0.9; k.rotation.x = -c * 1.1; }); } }; }
const locksMujer = () => { const r = rng(8), out = []; const mk = (a, L, k, w) => { const s = Math.sin(a), c = -Math.cos(a), j = (r() - 0.5) * 0.05;
    out.push({ pts: [V(s * 0.17 + 0.012, 0.2, 0.185 - Math.abs(s) * 0.05), V(s * 0.12 + 0.006, 0.256 + k * 0.006, 0.05), V(s * 0.2, 0.245 + k * 0.012, c * 0.16), V(s * (0.268 + k * 0.02), 0.05, c * (0.226 + k * 0.022)), V(s * (0.272 + k * 0.016), -0.13, c * (0.24 + k * 0.022)), V(s * (0.225 + k * 0.012), -0.235, c * (0.232 + k * 0.025)), V(s * (0.14 + k * 0.012) + j * 0.5, -0.36, c * (0.215 + k * 0.03)), V(s * 0.112 + j * 0.9, -0.54, c * (0.19 + k * 0.03)), V(s * 0.096 + j * 1.3, -L, c * (0.17 + k * 0.03))], w, d: w * 0.42, ph: r() * 6.28 }); };
  for (let i = 0; i < 17; i++) mk((i / 16 - 0.5) * 3.2, 0.74 + r() * 0.07, 0, 0.064); for (let i = 0; i < 14; i++) mk((i / 13 - 0.5) * 2.9, 0.78 + r() * 0.1, 1, 0.044 + r() * 0.008);
  for (let i = 0; i < 8; i++) mk((i / 7 - 0.5) * 2.4 + 0.1, 0.82 + r() * 0.1, 1.9, 0.026 + r() * 0.012); for (const s of [-1, 1]) { mk(s * 1.68, 0.62, 0.3, 0.034); } return out; };
const locksCaballo = () => { const r = rng(18), out = []; const mk = (a, L, k, w) => { const s = Math.sin(a), c = -Math.cos(a), j = (r() - 0.5) * 0.09;
    out.push({ pts: [V(s * 0.03, 0.235, -0.07 + c * 0.03), V(s * 0.13, 0.23 + k * 0.012, -0.11 + c * 0.07), V(s * (0.215 + k * 0.02), 0.08, -0.08 + c * 0.15), V(s * (0.262 + k * 0.03), -0.14, -0.05 + c * (0.17 + k * 0.02)), V(s * 0.292 + j, -0.38, -0.02 + c * (0.18 + k * 0.03)), V(s * 0.292 + j * 1.8, -0.6, c * (0.18 + k * 0.03)), V(s * 0.262 + j * 2.4, -L, c * (0.17 + k * 0.03))], w, d: w * 0.45, ph: r() * 6.28 }); };
  for (let i = 0; i < 17; i++) mk((i / 16 - 0.5) * 3.9, 0.76 + r() * 0.1, 0, 0.05); for (let i = 0; i < 15; i++) mk((i / 14 - 0.5) * 3.7, 0.8 + r() * 0.12, 1, 0.034 + r() * 0.016);
  for (const [x, L, w, b] of [[-0.012, 0.29, 0.03, -0.02], [0.03, 0.25, 0.026, 0.05], [-0.055, 0.25, 0.024, -0.075], [0.01, 0.34, 0.018, 0.01], [0.07, 0.2, 0.02, 0.1]]) out.push({ pts: [V(x * 0.4, 0.235, -0.09), V(x * 0.8, 0.252, -0.01), V(x + b * 0.3, 0.222, 0.1), V(x + b * 0.8, 0.19, 0.1 + L * 0.35), V(x + b, 0.2 - L * 0.32, 0.1 + L * 0.72)], w, d: w * 0.5, ph: r() * 6, tieso: 1 });   // copete sobre la frente
  return out; };
export function siguanaba() {
  const S = gomita({ color: PERLA, hand: PERLA, noLegs: true, hair: { color: 0x0b0a14, style: 'short' }, outfit: { shirt: 0xf8f8ff, sleeve: 0xf8f8ff, torsoW: 0.29 }, dress: { color: 0xf8f8ff, len: 0.84, flare: 0.35 } });
  const skin = gummy(PERLA, { roughness: 0.28, clearcoat: 0.85, clearcoatRoughness: 0.2, sheen: 1, sheenColor: new THREE.Color(0xd0dcff), emissiveIntensity: 0.1, iridescence: 0.35, iridescenceIOR: 1.4 });
  S.dress.mat.emissiveIntensity = 0.1; S.torso.traverse(o => { if (o.isMesh && o.material.isMeshStandardMaterial && !o.material.isMeshPhysicalMaterial && o.material.color.getHex() === 0xf8f8ff) { o.material.emissive.set(0xc8d4ff); o.material.emissiveIntensity = 0.1; } });
  // manos finas, puños amplios
  S.hands = {}; for (const [a, side] of [[S.armL, 1], [S.armR, -1]]) { recolor(a.hand, skin); a.hand.scale.set(0.82, 0.95, 0.6); S.hands[side] = dedos(a.el, DIM.fore, skin, side); S.hands[side].curl(0.35); const cg = new THREE.CylinderGeometry(0.045, 0.085, 0.13, 22, 1, true); const cu = new THREE.Mesh(cg, cloth(0xf8f8ff, { side: THREE.DoubleSide, emissive: 0xc8d4ff, emissiveIntensity: 0.1 })); cu.position.y = -DIM.fore + 0.05; cu.castShadow = true; a.el.add(cu); const cs = shell(cg, 0.008); cs.position.copy(cu.position); a.el.add(cs); }
  // cinta en la cintura
  const ct = new THREE.Mesh(new THREE.TorusGeometry(0.142, 0.017, 8, 30), cloth(0xdfe4f6, { emissive: 0xc8d4ff, emissiveIntensity: 0.12 })); ct.rotation.x = Math.PI / 2; ct.scale.set(1, 0.74, 1); ct.position.y = 0.035; S.hips.add(ct);
  // falda sentada: la tela cae en pliegues sobre la piedra
  const prof = [[0.142, 0.06], [0.2, 0.035], [0.29, 0.0], [0.385, -0.05], [0.45, -0.14], [0.49, -0.28], [0.525, -0.44], [0.56, -0.58]].map(([a, b]) => new THREE.Vector2(a, b)); const lg = new THREE.LatheGeometry(new THREE.SplineCurve(prof).getPoints(22), 90); const base = lg.attributes.position.array.slice();
  const fold = t => { const p = lg.attributes.position; for (let i = 0; i < p.count; i++) { const x = base[i * 3], y = base[i * 3 + 1], z = base[i * 3 + 2], a = Math.atan2(x, z), v = Math.max(0, (0.03 - y) / 0.6), k = 1 + v * (0.085 * Math.sin(a * 11 + Math.sin(a * 3) * 1.4) + 0.04 * Math.sin(a * 19 + 1) + 0.015 * Math.sin(a * 5 + t * 1.8)); p.setXYZ(i, x * k, y + v * 0.04 * Math.sin(a * 5 + 1) , z * k * 0.94); } p.needsUpdate = true; lg.computeVertexNormals(); }; fold(0);
  const sit = new THREE.Group(); const sm = new THREE.Mesh(lg, S.dress.mat); sm.castShadow = sm.receiveShadow = true; const so = new THREE.Mesh(lg, inkDyn(0.011)); sit.add(sm, so); sit.visible = false; S.hips.add(sit);
  // cabello de la mujer, cabeza de caballo con su propia melena y luz roja desde abajo
  const hm = hairMat(); const capM = new THREE.MeshStandardMaterial({ color: 0x191b30, roughness: 0.75, envMapIntensity: 0.2 }); S.hair.group.children.forEach(o => { if (o.material.side !== THREE.BackSide) o.material = capM; });
  const GA = new THREE.Group(), GB = new THREE.Group(); S.head.add(GA, GB); GA.add(S.hair.group); S.hair.group.scale.set(0.96, 0.93, 0.95);
  const MA = melena(S.head, locksMujer(), hm), CB = cabezaCaballo(), MB = melena(S.head, locksCaballo(), hm); GA.add(MA.group); CB.root.position.set(0, 0.0, -0.02); GB.add(CB.root); GB.add(MB.group);
  const nk = part(new THREE.CylinderGeometry(0.1, 0.125, 0.3, 24), gummy(0xc9c2d0, { roughness: 0.36 }), 0.01); nk.position.set(0, 0.06, -0.03); nk.rotation.x = 0.12; S.neck.add(nk);
  const roja = new THREE.PointLight(0xff1a08, 0, 3.2, 1.6); roja.position.set(0, -0.3, 0.85); S.neck.add(roja);
  const telas = new Set(); S.root.traverse(o => { const m = o.material; if (o.isMesh && m.isMeshStandardMaterial && (m === skin || m.color.getHex() === 0xf8f8ff || m.color.getHex() === 0xdfe4f6)) telas.add(m); }); telas.forEach(m => (m.userData.c0 = [m.color.getHex(), m.emissiveIntensity]));
  let k = -1; function forma(q) { if (q === k) return; k = q; telas.forEach(m => { m.color.set(q > 0.5 ? (m === skin ? 0x9c97a8 : 0x6a6e86) : m.userData.c0[0]); m.emissiveIntensity = q > 0.5 ? 0.02 : m.userData.c0[1]; }); GA.visible = S.headMesh.visible = q < 0.5; GB.visible = nk.visible = q > 0.5; if (q < 0.5) roja.intensity = 0; }
  forma(0);
  return Object.assign(S, { skin, forma, cab: CB, roja, sit,
    perfil(o = {}) { S.face({ custom: 'perla', skin: PERLA, blink: 0, look: [0, 0], ...o }); },
    sentada(q) { sit.visible = q; S.dress.obj.visible = !q; },
    viento(t, amp = 1, wx = 0, wz = 0) { (k < 0.5 ? MA : MB).update(t, amp, wx, wz); if (sit.visible) fold(t); else S.dress.flow(t, 0.5 + amp * 0.5); },
    quieta(o = {}) { CB.set({ open: 0, eyes: 0, t: 0, ...o }); roja.intensity = o.luz ?? 0; },
    risa(t, o = 1, luz = 3) { const b = 0.72 + 0.28 * Math.abs(Math.sin(t * 13)); CB.set({ open: o * b, eyes: 1 + 0.15 * Math.sin(t * 31), t }); roja.intensity = luz; },
    height: 1.75 });
}
export function peine() {                                     // peine de madera (media luna con dientes)
  const root = new THREE.Group(), m = cloth(0x9a5a2a, { roughness: 0.5 }); const s = new THREE.Shape(); s.moveTo(-0.1, 0); s.quadraticCurveTo(-0.09, 0.062, 0, 0.066); s.quadraticCurveTo(0.09, 0.062, 0.1, 0); s.lineTo(-0.1, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.014, bevelEnabled: true, bevelSize: 0.004, bevelThickness: 0.004, bevelSegments: 2 }); g.translate(0, 0, -0.007); root.add(part(g, m, 0.006));
  for (let i = 0; i < 13; i++) { const t = part(new THREE.CylinderGeometry(0.0042, 0.0026, 0.085, 7), m, 0.003); t.position.set((i - 6) * 0.015, -0.04, 0); root.add(t); }
  const f = new THREE.Mesh(new THREE.CircleGeometry(0.016, 6), new THREE.MeshStandardMaterial({ color: 0xe8b84a, roughness: 0.4, metalness: 0.5 })); f.position.set(0, 0.033, 0.0125); root.add(f); return { root };
}
// luces y pose de carcajada
export const RISA = t => { const b = Math.abs(Math.sin(t * 13)); return { lean: -0.05 + b * 0.05, bob: b * 0.02, side: Math.sin(t * 6) * 0.04, headX: 0.1 - b * 0.12, headY: 0.05 * Math.sin(t * 9), headZ: 0.09 * Math.sin(t * 7), armL: [0.55, 0.62, 1.2, 0], armR: [0.55, 0.62, 1.2, 0] }; };

// =================================================================== HUMANOS
function sombrero(g, col, band = 0x2a1c12, rad = 0.43) { const h = new THREE.Group(); h.position.y = 0.195; g.head.add(h); const m = new THREE.MeshStandardMaterial({ color: col, roughness: 0.8 });
  const bg = new THREE.CylinderGeometry(rad, rad + 0.01, 0.026, 56, 2); { const p = bg.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, p.getY(i) + Math.pow(Math.abs(x) / rad, 3) * 0.1 - (z > 0 ? 0.03 * (z / rad) : 0)); } bg.computeVertexNormals(); } h.add(part(bg, m, 0.01));
  const cg = new THREE.CylinderGeometry(0.165, 0.215, 0.2, 30, 3); const c = part(cg, m, 0.011); c.position.y = 0.1; c.scale.z = 0.88; h.add(c); const t = part(new THREE.SphereGeometry(0.167, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), m, 0.011); t.position.y = 0.198; t.scale.set(1, 0.36, 0.88); h.add(t);
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.213, 0.221, 0.045, 30), cloth(band)); b.position.y = 0.035; b.scale.z = 0.9; h.add(b); g.hat = h; return h; }
// EL HOMBRE: gomita naranja, sombrero, camisa desabotonada; vuelve de una fiesta
export const NARANJA = 0xff8a2e;
export function hombre() {
  const g = gomita({ color: NARANJA, mustache: true, shoe: 0x5a3420, hair: { color: 0x22140c, style: 'short' }, outfit: { shirt: 0x3f8fb8, sleeve: 0x3f8fb8, pants: 0x4a4258, torsoW: 0.34 } });
  sombrero(g, 0xdcb878, 0xa8302a, 0.43); const sh = cloth(0x3f8fb8, { side: THREE.DoubleSide }), sk = gummy(NARANJA), lap = cloth(0x5aa8d0, { side: THREE.DoubleSide });
  const ch = new THREE.Shape(); ch.moveTo(-0.075, 0.42); ch.lineTo(0.075, 0.42); ch.lineTo(0.034, 0.02); ch.lineTo(-0.034, 0.02); ch.closePath(); const cm = part(new THREE.ExtrudeGeometry(ch, { depth: 0.012, bevelEnabled: false }), sk, 0.006); cm.position.z = 0.1; g.torso.add(cm);
  for (const s of [-1, 1]) { const l = new THREE.Shape(); l.moveTo(s * 0.062, 0.435); l.lineTo(s * 0.135, 0.43); l.lineTo(s * 0.098, 0.31); l.lineTo(s * 0.052, 0.27); l.closePath(); const lm = part(new THREE.ExtrudeGeometry(l, { depth: 0.012, bevelEnabled: false }), lap, 0.006); lm.position.z = 0.114; g.torso.add(lm);
    if (s > 0) for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.0105, 10, 8), cloth(0xfaf4e4, { roughness: 0.3 })); b.position.set(0.072 - i * 0.0075, 0.23 - i * 0.06, 0.112); g.torso.add(b); } }
  const tg = new THREE.CylinderGeometry(0.158, 0.198, 0.17, 34, 3, true, 0.22, Math.PI * 2 - 0.44); const tl = new THREE.Mesh(tg, sh); tl.scale.z = 0.74; tl.position.y = -0.045; tl.castShadow = true; g.hips.add(tl); const ts = shell(tg, 0.009); ts.scale.copy(tl.scale); ts.position.copy(tl.position); g.hips.add(ts);   // faldón por fuera
  // pelo despeinado (sin sombrero)
  const R = rng(6), hs = new THREE.Group(); g.head.add(hs); const hm = cloth(0x22140c, { roughness: 0.6 }); for (let i = 0; i < 26; i++) { const a = R() * 6.283, e = R(); const c = new THREE.ConeGeometry(0.045, 0.12 + R() * 0.05, 7); c.scale(1, 1, 0.6); c.translate(0, 0.045, 0); const m = part(c, hm, 0.006); m.position.set(Math.cos(a) * 0.19 * (1 - e * 0.6), 0.19 + e * 0.06, Math.sin(a) * 0.16 * (1 - e * 0.6) - 0.03); m.rotation.set(Math.sin(a) * 1.35 + (R() - 0.5) * 0.8, 0, -Math.cos(a) * 1.35 + (R() - 0.5) * 0.8); hs.add(m); }
  g.sombrero = q => { g.hat.visible = q; hs.visible = g.hair.group.visible = !q; }; g.sombrero(true); return g;
}
export const HO_FIESTA = { brow: 'raised', mouth: 'smile', lid: 0.3, blink: 0, pupil: 1, look: [0, 0] };
export const HO_ENCANTO = { brow: 'raised', mouth: 'smile', lid: 0, blink: 0, pupil: 1.15, look: [0, 0] };
export const HO_HORROR = { brow: 'worried', mouth: 'scream', open: 1, pupil: 0.34, lid: 0, blink: 0, look: [0, 0.1] };
export const HO_PERDIDO = { brow: 'worried', mouth: 'wavy', pupil: 0.36, lid: 0.16, blink: 0, look: [0.5, 0.5], age: 0.5 };
export const tambaleo = (ph, k = 1) => ({ side: Math.sin(ph * 0.5) * 0.15 * k, headZ: Math.sin(ph * 0.5 + 0.7) * 0.16 * k });
// otros hombres que andan solos de noche (montaje) y la gente del pueblo
export const solitario = (k = 0) => { const g = [
  () => gomita({ color: 0x6fc06a, mustache: true, shoe: 0x4a3020, outfit: { shirt: 0xe8dcc0, sleeve: 0xe8dcc0, pants: 0x5a4a3a, torsoW: 0.35 } }),
  () => gomita({ color: 0x5ab0f0, shoe: 0x3a2a1a, outfit: { shirt: 0xd8503a, sleeve: 0xd8503a, pants: 0x3a4058, torsoW: 0.33 } }),
  () => gomita({ color: 0xb87cf0, mustache: true, shoe: 0x4a3020, outfit: { shirt: 0xf0c04a, sleeve: 0xf0c04a, pants: 0x4a3a30, torsoW: 0.34 } })][k % 3](); sombrero(g, [0xc89a5c, 0xefe0b8, 0x7a5432][k % 3], [0x2a1c12, 0x2a4a8a, 0x1a100a][k % 3], 0.42); return g; };
export const vecinos = () => [
  gomita({ color: 0xff8fa4, shoe: 0x8a3a4a, hair: { color: 0x2a1810, style: 'bun' }, outfit: { shirt: 0xf4ecdc, sleeve: 0xf4ecdc, collar: true, torsoW: 0.31 }, dress: { color: 0x2f7f78, len: 0.72, flare: 0.31 } }),
  (() => { const g = gomita({ color: 0x6fc06a, mustache: true, shoe: 0x4a3020, outfit: { shirt: 0xf0e8d4, sleeve: 0xf0e8d4, pants: 0x7a6248, torsoW: 0.35 } }); sombrero(g, 0xe0c48a, 0x3a2414, 0.41); return g; })(),
  gomita({ color: 0xc79af6, shoe: 0x5a2a4a, hair: { color: 0x1a1016, style: 'pigtails' }, outfit: { shirt: 0xf2b43a, sleeve: 0xf2b43a, collar: true, torsoW: 0.3 }, dress: { color: 0xb83a4a, len: 0.72, flare: 0.31 } }),
  gomita({ color: 0x5ac8e8, scale: 0.72, shoe: 0x3a2a1a, hair: { color: 0x2a1a12, style: 'short' }, outfit: { shirt: 0xe86a3a, sleeve: 0xe86a3a, pants: 0x3a4a6a, torsoW: 0.32 } })];
export const joven = () => gomita({ color: 0x5ac8e8, scale: 0.92, shoe: 0x3a2a1a, hair: { color: 0x2a1a12, style: 'short' }, outfit: { shirt: 0xd84a3a, sleeve: 0xd84a3a, pants: 0x3a4a6a, torsoW: 0.32 } });

export function sombreroSuelto(col = 0xdcb878, band = 0xa8302a, rad = 0.43) { const root = new THREE.Group(), head = new THREE.Group(); root.add(head); sombrero({ head }, col, band, rad); head.children[0].position.y = 0; return { root }; }
// foto de la esposa (papel con marco blanco)
export function foto() { const root = new THREE.Group(); const t = canvasTex(256, 320, (g, W, H) => { g.fillStyle = '#fbf6ea'; g.fillRect(0, 0, W, H); const q = g.createLinearGradient(0, 16, 0, 250); q.addColorStop(0, '#f6cfa0'); q.addColorStop(1, '#d89a78'); g.fillStyle = q; g.fillRect(16, 16, W - 32, 236); g.lineWidth = 6; g.strokeStyle = '#16131f'; g.fillStyle = '#f4ecdc'; g.beginPath(); g.roundRect(70, 186, 116, 80, 24); g.fill(); g.stroke(); g.fillStyle = '#2a1810'; g.beginPath(); g.ellipse(128, 86, 72, 54, 0, 0, 7); g.fill(); g.beginPath(); g.arc(128, 40, 22, 0, 7); g.fill(); g.fillStyle = '#ff8fa4'; g.beginPath(); g.roundRect(66, 66, 124, 122, 48); g.fill(); g.stroke(); for (const s of [-1, 1]) { g.fillStyle = '#fff'; g.beginPath(); g.ellipse(128 + s * 26, 116, 18, 23, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#16131f'; g.beginPath(); g.ellipse(128 + s * 26, 120, 8, 11, 0, 0, 7); g.fill(); } g.beginPath(); g.arc(128, 146, 18, 0.3, 2.84); g.stroke(); g.fillStyle = '#fbf6ea'; g.fillRect(0, 252, W, 68); g.fillStyle = '#d8304a'; g.beginPath(); g.moveTo(128, 306); g.bezierCurveTo(84, 276, 104, 256, 128, 274); g.bezierCurveTo(152, 256, 172, 276, 128, 306); g.fill(); });
  const m = new THREE.Mesh(new RoundedBoxGeometry(0.19, 0.24, 0.008, 2, 0.003), new THREE.MeshStandardMaterial({ color: 0xfbf6ea, roughness: 0.5 })); const f = new THREE.Mesh(new THREE.PlaneGeometry(0.185, 0.232), new THREE.MeshStandardMaterial({ map: t, roughness: 0.45, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: 0.12 })); f.position.z = 0.0052; const o = shell(new RoundedBoxGeometry(0.19, 0.24, 0.008, 2, 0.003), 0.006); m.castShadow = true; root.add(m, f, o); return { root }; }
