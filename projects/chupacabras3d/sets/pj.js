// Personajes de "El Chupacabras" (estilo oficial Gomitas 3D). Los MISMOS modelos en todas las escenas y en la hoja.
//
// EL CHUPACABRAS: diseño 100 % original del canal, hecho sólo con la descripción de los testigos de 1995:
// camina en dos patas, mide ~1.35 m, es delgado, piel gris verdosa, espinas a lo largo de la espalda, brazos y piernas
// largos, cabeza alargada hacia atrás y ojos grandes, oscuros, con brillo rojo. Gomita translúcida gris-verde oscura
// con el contorno negro del canal. Piernas de ave (talón alto), tres dedos con garras cortas, cresta de espinas que
// se eriza. Dos versiones: SOMBRA (silueta casi negra, sólo los ojos rojos) y TENEBROSA (boca abierta con colmillos,
// espinas erizadas, ojos encendidos).
import { THREE, canvasTex, lerp } from '/engine3d/lib/kit.js';
import { gomita, gummy } from '/engine3d/lib/gomita3d.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const INK = 0x16131f;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const inkM = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });
function shell(geo, grow = 0.012) {
  const g = geo.clone(); const p = g.attributes.position, n = g.attributes.normal;
  for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + n.getX(i) * grow, p.getY(i) + n.getY(i) * grow, p.getZ(i) + n.getZ(i) * grow);
  return new THREE.Mesh(g, inkM);
}
// pieza con contorno: el grupo lleva la malla y el casco negro
function part(geo, mat, grow = 0.012) {
  const g = new THREE.Group(); const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; g.add(m);
  if (grow) g.add(shell(geo, grow)); g.mesh = m; return g;
}
const capsuleDown = (len, r, seg = 12) => { const g = new THREE.CapsuleGeometry(r, len, 5, seg); g.translate(0, -len / 2, 0); return g; };
const glowTex = (() => { let t = null; return () => t || (t = canvasTex(128, 128, (g) => {
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.25, 'rgba(255,255,255,0.5)');
  r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); })); })();
export function glowSprite(color = 0xff2a10, size = 0.2, opacity = 1) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity }));
  s.scale.setScalar(size); return s;
}

// =================================================================== EL CHUPACABRAS
export const CHUPA_SKIN = 0x5c7660;
export function chupacabras() {
  const root = new THREE.Group();
  const skin = gummy(CHUPA_SKIN, { roughness: 0.36, clearcoat: 0.7, clearcoatRoughness: 0.35, emissiveIntensity: 0.09, sheen: 1.0,
    sheenColor: new THREE.Color(0xa8e0b0), sheenRoughness: 0.4 });
  const belly = gummy(0x86a088, { roughness: 0.42, clearcoat: 0.5, emissiveIntensity: 0.07, sheen: 0.8, sheenColor: new THREE.Color(0xc8f0c8) });
  const spineM = new THREE.MeshPhysicalMaterial({ color: 0x2c3a30, roughness: 0.3, clearcoat: 0.8, emissive: 0x1a2a1e, emissiveIntensity: 0.2 });
  const clawM = new THREE.MeshStandardMaterial({ color: 0x1a1612, roughness: 0.35 });
  const mouthM = new THREE.MeshStandardMaterial({ color: 0x3a0a12, roughness: 0.6, emissive: 0x200408, emissiveIntensity: 0.3 });
  const fangM = new THREE.MeshPhysicalMaterial({ color: 0xf4f0dc, roughness: 0.25, clearcoat: 0.6, emissive: 0x302c20, emissiveIntensity: 0.25 });
  const mats = [skin, belly];
  const base = mats.map(m => ({ c: m.color.clone(), e: m.emissiveIntensity, s: m.sheen }));

  const hips = new THREE.Group(); root.add(hips);
  const torso = new THREE.Group(); hips.add(torso);
  const pelvis = part(new THREE.SphereGeometry(0.085, 20, 14), skin); pelvis.scale.set(1.25, 0.8, 0.95); hips.add(pelvis);
  const waist = part(new THREE.CapsuleGeometry(0.055, 0.12, 5, 14), skin); waist.position.y = 0.09; torso.add(waist);
  const chest = part(new THREE.CapsuleGeometry(0.085, 0.16, 6, 16), skin); chest.scale.set(1.2, 1, 0.88); chest.position.y = 0.24; torso.add(chest);
  const plate = part(new THREE.CapsuleGeometry(0.06, 0.16, 5, 14), belly, 0); plate.scale.set(1.15, 1, 0.5); plate.position.set(0, 0.2, 0.05); torso.add(plate);
  // costillas marcadas (líneas oscuras sutiles): delgado
  const neck = new THREE.Group(); neck.position.set(0, 0.34, 0.02); torso.add(neck);
  const neckM = part(capsuleDown(0.1, 0.034), skin); neckM.rotation.x = Math.PI; neck.add(neckM);
  // cabeza alargada hacia atrás
  const head = new THREE.Group(); head.position.set(0, 0.12, 0.01); neck.add(head);
  const skull = part(new THREE.SphereGeometry(0.125, 32, 22), skin, 0.012); skull.scale.set(0.92, 0.88, 1.6); skull.rotation.x = -0.62; skull.position.set(0, 0.1, -0.07); head.add(skull);
  const muzzle = part(new THREE.SphereGeometry(0.066, 22, 16), skin, 0.01); muzzle.scale.set(0.95, 0.78, 1.0); muzzle.position.set(0, 0.03, 0.065); head.add(muzzle);
  const mouth = new THREE.Mesh(new THREE.SphereGeometry(0.045, 16, 12), mouthM); mouth.scale.set(0.9, 0.6, 0.8); mouth.position.set(0, 0.012, 0.095); head.add(mouth);
  const jaw = new THREE.Group(); jaw.position.set(0, 0.02, 0.03); head.add(jaw);
  const jawM = part(new THREE.SphereGeometry(0.05, 20, 12, 0, Math.PI * 2, Math.PI * 0.45, Math.PI * 0.55), skin, 0.009); jawM.scale.set(0.95, 0.75, 1.25); jawM.position.set(0, 0.012, 0.045); jaw.add(jawM);
  const fangs = new THREE.Group(); head.add(fangs); const lowF = new THREE.Group(); jaw.add(lowF);
  for (const [x, l] of [[-0.03, 0.04], [0.03, 0.04], [-0.013, 0.022], [0.013, 0.022]]) {
    const f = new THREE.Mesh(new THREE.ConeGeometry(0.008 + l * 0.08, l, 8), fangM); f.rotation.x = Math.PI; f.position.set(x, 0.012 - l / 2, 0.112 - Math.abs(x) * 0.6); fangs.add(f); }
  for (const x of [-0.022, 0.022]) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.009, 0.03, 8), fangM); f.position.set(x, 0.01, 0.1); lowF.add(f); }
  // ojos grandes, oscuros y almendrados, con brillo rojo
  const eyeM = new THREE.MeshPhysicalMaterial({ color: 0x050306, roughness: 0.05, clearcoat: 1, clearcoatRoughness: 0.2, metalness: 0.0, envMapIntensity: 0.25 });
  const pupilM = new THREE.MeshBasicMaterial({ color: 0xff2a14 });
  const eyes = [], glows = [], pupils = [], brows = [];
  for (const s of [-1, 1]) {
    const eg = new THREE.Group(); eg.position.set(s * 0.06, 0.088, 0.083); eg.rotation.set(-0.15, s * 0.45, s * -0.48); head.add(eg);
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.064, 26, 16), eyeM); e.scale.set(1.0, 0.56, 0.4); eg.add(e);
    const rim = shell(e.geometry, 0.006); rim.scale.copy(e.scale); eg.add(rim);
    const p = new THREE.Mesh(new THREE.SphereGeometry(0.018, 14, 10), pupilM); p.scale.set(1.15, 0.6, 0.5); p.position.set(s * -0.006, -0.003, 0.02); eg.add(p); pupils.push(p);
    const hl = new THREE.Mesh(new THREE.SphereGeometry(0.0065, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff })); hl.position.set(s * 0.022, 0.013, 0.023); eg.add(hl);
    const gs = glowSprite(0xff2a10, 0.08, 0.9); gs.position.set(s * -0.006, 0, 0.034); eg.add(gs); glows.push(gs);
    // ceja ósea (se inclina en la versión tenebrosa)
    const b = part(new THREE.CapsuleGeometry(0.012, 0.06, 4, 8), skin, 0.006); b.rotation.z = Math.PI / 2; b.position.set(s * 0.062, 0.13, 0.09); head.add(b); brows.push({ b, s });
    eyes.push(eg);
  }
  // espinas a lo largo de la espalda (de la coronilla a la cadera)
  const spines = [];
  const addSpine = (parent, y, z, len, tilt) => {
    const pv = new THREE.Group(); pv.position.set(0, y, z); parent.add(pv);
    const c = new THREE.ConeGeometry(0.018 + len * 0.12, len, 10); c.translate(0, len / 2, 0);
    const sp = part(c, spineM, 0.006); pv.add(sp); spines.push({ pv, tilt, len }); };
  [[0.03, 0.05], [0.1, 0.07], [0.17, 0.085], [0.24, 0.095], [0.31, 0.085]].forEach(([y, l]) => addSpine(torso, y, -0.075, l, -1.05));
  addSpine(neck, 0.06, -0.03, 0.07, -1.0);
  [[0.2, -0.17, 0.085], [0.15, -0.24, 0.07], [0.09, -0.27, 0.05]].forEach(([y, z, l]) => addSpine(head, 0.1 + (y - 0.1) * 0.8, -0.07 + (z + 0.07) * 0.8, l, -1.5));
  // brazos largos, tres dedos con garras
  function arm(s) {
    const sh = new THREE.Group(); sh.position.set(s * 0.115, 0.3, 0); sh.rotation.order = 'ZXY'; torso.add(sh);
    sh.add(part(capsuleDown(0.27, 0.03), skin));
    const el = new THREE.Group(); el.position.y = -0.27; el.rotation.order = 'ZXY'; sh.add(el);
    el.add(part(capsuleDown(0.27, 0.025), skin));
    const hd = new THREE.Group(); hd.position.y = -0.285; el.add(hd);
    const palm = part(new THREE.SphereGeometry(0.03, 14, 10), skin, 0.008); palm.scale.set(1, 1.1, 0.75); hd.add(palm);
    const fingers = [];
    for (let k = -1; k <= 1; k++) { const fp = new THREE.Group(); fp.position.set(k * 0.018, -0.022, 0.006); fp.rotation.z = k * 0.22; hd.add(fp);
      fp.add(part(capsuleDown(0.075, 0.0095, 8), skin, 0.006));
      const cl = new THREE.Mesh(new THREE.ConeGeometry(0.008, 0.03, 8), clawM); cl.rotation.x = Math.PI; cl.position.y = -0.1; fp.add(cl); fingers.push(fp); }
    return { sh, el, hd, fingers };
  }
  const aL = arm(1), aR = arm(-1);
  // piernas de talón alto (como de ave)
  const LEG = { th: 0.27, sh: 0.31, ft: 0.25 };
  function leg(s) {
    const hp = new THREE.Group(); hp.position.set(s * 0.075, -0.02, 0); hp.rotation.order = 'ZXY'; hips.add(hp);
    const th = part(capsuleDown(LEG.th, 0.042), skin); th.scale.set(1.1, 1, 1); hp.add(th);
    const kn = new THREE.Group(); kn.position.y = -LEG.th; hp.add(kn);
    kn.add(part(capsuleDown(LEG.sh, 0.028), skin));
    const an = new THREE.Group(); an.position.y = -LEG.sh; kn.add(an);
    an.add(part(capsuleDown(LEG.ft, 0.021), skin));
    const toes = new THREE.Group(); toes.position.y = -LEG.ft; an.add(toes);
    for (let k = -1; k <= 1; k++) { const tg = new THREE.CapsuleGeometry(0.012, 0.055, 4, 8); tg.rotateX(Math.PI / 2); tg.translate(0, 0, 0.035);
      const t = part(tg, skin, 0.006); t.rotation.y = k * 0.38; toes.add(t);
      const cl = new THREE.Mesh(new THREE.ConeGeometry(0.009, 0.028, 8), clawM); cl.rotation.x = Math.PI / 2; cl.position.set(Math.sin(k * 0.38) * 0.075, -0.004, Math.cos(k * 0.38) * 0.075); toes.add(cl); }
    return { hp, kn, an, toes };
  }
  const lL = leg(1), lR = leg(-1);
  root.traverse(o => { if (o.isMesh && o.material.side !== THREE.BackSide && !o.isSprite) o.castShadow = true; });
  glows.forEach(g => (g.castShadow = false));

  const P0 = { lean: 0.28, twist: 0, side: 0, headX: -0.15, headY: 0, headZ: 0, jaw: 0, spines: 0, bob: 0,
    armL: [0.35, 0.18, 0.9], armR: [0.35, 0.18, 0.9], legL: [0.55, 1.45, 1.05, 0.06], legR: [0.55, 1.45, 1.05, 0.06], fingers: 0.2, plant: true, x: 0, z: 0 };
  const legH = v => LEG.th * Math.cos(v[0]) + LEG.sh * Math.cos(v[1] - v[0]) + LEG.ft * Math.cos(v[1] - v[0] - v[2]) + 0.012;
  function pose(P) {
    P = { ...P0, ...P };
    const h = P.plant ? Math.max(legH(P.legL), legH(P.legR)) : legH(P0.legL);
    hips.position.y = h + 0.02 + P.bob;
    hips.rotation.set(0, 0, 0);
    torso.rotation.set(P.lean, P.twist, P.side);
    neck.rotation.set(-P.lean * 0.65, 0, 0);
    head.rotation.set(P.headX, P.headY, P.headZ, 'YXZ');
    jaw.rotation.x = 0.55 * P.jaw;
    fangs.scale.setScalar(0.4 + 0.6 * Math.min(1, P.jaw * 1.5)); lowF.scale.setScalar(Math.min(1, P.jaw * 1.4) + 0.001);
    mouth.visible = P.jaw > 0.05;
    for (const { pv, tilt, len } of spines) { pv.rotation.x = tilt + (0.95) * P.spines; pv.scale.set(1, 0.75 + 0.6 * P.spines, 1); }
    for (const { b, s } of brows) { b.rotation.set(0, 0, Math.PI / 2 + s * (-0.35 * P.spines - 0.1)); b.position.y = 0.112 - 0.01 * P.spines; }
    const setArm = (a, v, s) => { a.sh.rotation.set(-v[0], 0, s * v[1]); a.el.rotation.set(-v[2], 0, 0); a.fingers.forEach(f => (f.rotation.x = -P.fingers)); };
    setArm(aL, P.armL, 1); setArm(aR, P.armR, -1);
    const setLeg = (l, v, s) => { l.hp.rotation.set(-v[0], 0, s * (v[3] ?? 0.06)); l.kn.rotation.x = v[1]; l.an.rotation.x = -v[2]; l.toes.rotation.x = v[0] - v[1] + v[2]; };
    setLeg(lL, P.legL, 1); setLeg(lR, P.legR, -1);
  }
  pose({});
  let coat = 0.7;
  // versión en sombra: k=1 silueta casi negra (sólo los ojos rojos); k=0 gomita normal
  function shadow(k) {
    mats.forEach((m, i) => { m.color.copy(base[i].c).lerp(new THREE.Color(0x070a08), k); m.emissiveIntensity = base[i].e * (1 - k);
      m.sheen = base[i].s * (1 - 0.85 * k); m.clearcoat = coat * (1 - 0.71 * k); });
    spineM.color.setHex(k > 0.5 ? 0x050605 : 0x2c3a30); spineM.emissiveIntensity = 0.2 * (1 - k);
  }
  // a plena luz: piel mate gris verdosa (sin brillo negro de plástico); así se lee su color original
  function day(k) { mats.forEach((m, i) => { m.roughness = lerp(i ? 0.42 : 0.36, 0.78, k); coat = lerp(0.7, 0.06, k); m.sheenRoughness = lerp(0.4, 0.8, k); base[i].c.setHex(i ? 0x86a088 : CHUPA_SKIN).lerp(new THREE.Color(i ? 0x93a684 : 0x66805f), k); }); }
  function eyeGlow(k, t = 0) { const f = k * (0.92 + 0.08 * Math.sin(t * 13));
    glows.forEach(g => { g.material.opacity = Math.min(1, f) * 0.5; g.scale.setScalar(0.04 + 0.05 * k); });
    pupilM.color.setRGB(0.75 + 0.25 * Math.min(1, k), 0.05 + 0.08 * k, 0.03 + 0.04 * k); pupils.forEach(p => p.scale.set(1.25 * (0.8 + 0.3 * k), 0.8 * (0.8 + 0.3 * k), 0.5)); }
  eyeGlow(0.8);
  return { root, hips, torso, neck, head, jaw, eyes, glows, pose, shadow, day, eyeGlow, P0, height: 1.36,
    headPos() { return head.getWorldPosition(new THREE.Vector3()); } };
}
// poses del Chupacabras
export function chupaWalk(ph, k = 1) {
  const s = Math.sin(ph), c = Math.cos(ph);
  const L = (o) => { const sw = Math.sin(ph + o); const lift = Math.max(0, Math.cos(ph + o));
    return [0.55 + 0.45 * sw * k, 1.45 + 0.4 * lift * k, 1.05 + 0.2 * lift * k, 0.06]; };
  return { legL: L(0), legR: L(Math.PI), bob: -0.025 * Math.abs(c) * k, lean: 0.36, twist: 0.08 * s * k, side: 0.03 * s * k, headX: -0.32,
    armL: [0.3 - 0.35 * s * k, 0.2, 1.0], armR: [0.3 + 0.35 * s * k, 0.2, 1.0] };
}
// mezcla dos poses del Chupacabras (rellena lo que falte con la pose neutra)
const CP0 = { lean: 0.28, twist: 0, side: 0, headX: -0.15, headY: 0, headZ: 0, jaw: 0, spines: 0, bob: 0, armL: [0.35, 0.18, 0.9], armR: [0.35, 0.18, 0.9], legL: [0.55, 1.45, 1.05, 0.06], legR: [0.55, 1.45, 1.05, 0.06], fingers: 0.2 };
export const cmix = (a, b, k) => { const o = {}; for (const q of Object.keys(CP0)) { const x = a[q] ?? CP0[q], y = b[q] ?? CP0[q]; o[q] = Array.isArray(x) ? x.map((v, i) => lerp(v, y[i] ?? v, k)) : lerp(x, y, k); } return o; };
export const CHUPA_ACECHO = { lean: 0.5, headX: -0.45, armL: [0.85, 0.32, 1.25], armR: [0.85, 0.32, 1.25], legL: [0.95, 1.95, 1.3, 0.16], legR: [0.8, 1.85, 1.25, 0.16], fingers: 0.5 };
export const CHUPA_TENEBROSO = { lean: 0.12, headX: -0.12, jaw: 1, spines: 1, armL: [0.95, 0.75, 0.7], armR: [0.95, 0.75, 0.7], fingers: -0.25,
  legL: [0.6, 1.5, 1.1, 0.14], legR: [0.6, 1.5, 1.1, 0.14] };

// =================================================================== utilería de ropa
export function plaid(c1 = '#c8302a', c2 = '#2a1a1e', c3 = '#f0e0c8') {
  const t = canvasTex(128, 128, (g, w, h) => {
    g.fillStyle = c1; g.fillRect(0, 0, w, h);
    g.globalAlpha = 0.55; g.fillStyle = c2; for (let x = 0; x < w; x += 32) { g.fillRect(x, 0, 12, h); g.fillRect(0, x, w, 12); }
    g.globalAlpha = 0.6; g.fillStyle = c3; for (let x = 20; x < w; x += 32) { g.fillRect(x, 0, 3, h); g.fillRect(0, x, w, 3); }
    g.globalAlpha = 1; });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); return t;
}
// aplica una textura a la tela que tenga cierto color (camisa / mangas)
function texCloth(g, hexCol, tex) {
  g.root.traverse(o => { if (o.isMesh && o.material?.color && !o.material.map && o.material.color.getHex() === new THREE.Color(hexCol).getHex()) {
    o.material = o.material.clone(); o.material.map = tex; o.material.color.setHex(0xffffff); } });
}
export function lentes(g, col = 0x1a1a22) {
  const m = new THREE.MeshStandardMaterial({ color: col, roughness: 0.3, metalness: 0.5 });
  const grp = new THREE.Group(); grp.position.set(0, 0.04, 0.225); g.head.add(grp);
  for (const s of [-1, 1]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.072, 0.009, 8, 28), m); r.position.x = s * 0.068; r.scale.y = 0.9; grp.add(r);
    const gl = new THREE.Mesh(new THREE.CircleGeometry(0.07, 24), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.12, roughness: 0.05, clearcoat: 1 }));
    gl.position.set(s * 0.068, 0, 0.002); grp.add(gl);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.008, 0.008, 0.22), m); arm.position.set(s * 0.14, 0.01, -0.11); grp.add(arm); }
  const br = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.01, 0.01), m); br.position.y = 0.01; grp.add(br);
  return grp;
}
export function bata(g, col = 0xf6f8fa) {                 // bata de laboratorio: faldón abierto al frente
  const m = new THREE.MeshStandardMaterial({ color: col, roughness: 0.8, side: THREE.DoubleSide });
  const geo = new THREE.CylinderGeometry(0.19, 0.25, 0.55, 28, 1, true, 0.35, Math.PI * 2 - 0.7); geo.translate(0, -0.22, 0);
  const sk = new THREE.Mesh(geo, m); sk.scale.z = 0.72; sk.castShadow = true; g.hips.add(sk);
  const sh = shell(geo, 0.008); sh.scale.copy(sk.scale); g.hips.add(sh);
  for (const s of [-1, 1]) { const lap = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 0.3), m); lap.position.set(s * 0.06, 0.32, 0.112); lap.rotation.set(0, s * 0.25, s * 0.18); g.torso.add(lap); }
  const pk = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.05), new THREE.MeshStandardMaterial({ color: 0xe0e4e8, roughness: 0.8 })); pk.position.set(0.09, 0.24, 0.113); g.torso.add(pk);
  const pen = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.07, 6), new THREE.MeshStandardMaterial({ color: 0x2a5ad8 })); pen.position.set(0.1, 0.27, 0.118); g.torso.add(pen);
  return sk;
}

// =================================================================== HUMANOS (gomitas)
// GRANJERO PUERTORRIQUEÑO: gomita café, sombrero de paja y camisa de cuadros
export const granjero = () => { const g = gomita({ color: 0x9a6238, hat: 'palma', hatColor: 0xead296, mustache: true, shoe: 0x4a3020,
  outfit: { shirt: 0xc8302b, sleeve: 0xc8302b, pants: 0x3a5a8a, belt: 0x5a3a20, torsoW: 0.34 } });
  texCloth(g, 0xc8302b, plaid('#c8302a', '#2a1a1e', '#f0e0c8')); return g; };
// MADELYNE (la testigo): mujer adulta, gomita durazno, pelo oscuro recogido, vestido turquesa. Sin vello facial.
export const madelyne = () => gomita({ color: 0xe0a070, shoe: 0x8a3a4a, hair: { color: 0x2a1810, style: 'bun' },
  outfit: { shirt: 0x3ab0b8, sleeve: 0x3ab0b8, torsoW: 0.31, necklace: 0xf0e0c0 }, dress: { color: 0x3ab0b8, len: 0.62, flare: 0.28 } });
export const MADE_MIEDO = { brow: 'worried', mouth: 'o', pupil: 0.55, look: [0.3, 0.05], lashes: true };
// RANCHERO DE TEXAS: sombrero vaquero, camisa de mezclilla, escopeta
export const ranchero = () => gomita({ color: 0xf0b48a, hat: 'vaquero', hatColor: 0x8a5a30, mustache: true, shoe: 0x5a3a20,
  outfit: { shirt: 0x5a7aa8, sleeve: 0x5a7aa8, pants: 0x2a3a5a, belt: 0x4a2a18, torsoW: 0.35 } });
// CIENTÍFICO: bata blanca y lentes
export const cientifico = () => { const g = gomita({ color: 0x8ad0e8, shoe: 0x2a2a30, tie: 0x2a5ab0, hair: { color: 0x4a3a30, style: 'short' },
  outfit: { shirt: 0xf6f8fa, sleeve: 0xf6f8fa, pants: 0x3a3a48, torsoW: 0.33 } }); lentes(g); bata(g); return g; };
// INVESTIGADOR: gomita naranja con lentes y suéter
export const investigador = () => { const g = gomita({ color: 0xffb05a, shoe: 0x3a2a20, mustache: false,
  outfit: { shirt: 0x6a5a8a, sleeve: 0x6a5a8a, pants: 0x4a3a2a, torsoW: 0.35, collar: false } }); lentes(g, 0x5a3a20); return g; };
// VECINOS del pueblo (con linternas y machetes) y gente que dice haberlo visto
export const vecino = (k = 0) => [
  () => gomita({ color: 0x6ac86a, hat: 'gorra', hatColor: 0x2a4a8a, shoe: 0x2a2a3a, outfit: { shirt: 0xf0d040, sleeve: 0xf0d040, pants: 0x3a3a4a, torsoW: 0.33 } }),
  () => gomita({ color: 0xff8a6a, hat: 'palma', hatColor: 0xe0c890, shoe: 0x4a2a1a, mustache: true, outfit: { shirt: 0xf4f0e8, sleeve: 0xf4f0e8, pants: 0x5a4a3a, torsoW: 0.34 } }),
  () => gomita({ color: 0xb08ae0, shoe: 0x3a2a3a, hair: { color: 0x1a1214, style: 'long', len: 0.45 }, outfit: { shirt: 0xe85a7a, sleeve: 0xe85a7a, pants: 0x2a3a5a, torsoW: 0.31 } }),
  () => gomita({ color: 0x5ab4ff, hat: 'gorro', hatColor: 0xd83a3a, shoe: 0x2a2a3a, outfit: { shirt: 0x3a8a5a, sleeve: 0x3a8a5a, pants: 0x4a4a5a, torsoW: 0.33 } }),
  () => gomita({ color: 0xffd23a, shoe: 0x6a3a2a, hair: { color: 0x3a2214, style: 'pigtails' }, outfit: { shirt: 0x8a5aff, sleeve: 0x8a5aff, torsoW: 0.31 }, dress: { color: 0x5a3aa0, len: 0.55, flare: 0.25 } }),
][k % 5]();
// RANCHERO MEXICANO (presente): sombrero ranchero, paliacate, linterna
export const rancheroMx = () => gomita({ color: 0xb8784a, hat: 'vaquero', hatColor: 0xe8dcb8, mustache: true, shoe: 0x4a2a1a,
  outfit: { shirt: 0xe8e2d4, sleeve: 0xe8e2d4, pants: 0x4a3e34, belt: 0x5a3a20, torsoW: 0.35, paliacate: true } });

export const MIEDO = { brow: 'worried', mouth: 'o', pupil: 0.55, look: [0, 0] };
export const SUSTO = { brow: 'raised', mouth: 'scream', pupil: 0.45, look: [0, 0.1] };
export const PREOCUPADO = { brow: 'worried', mouth: 'frown', look: [0, -0.2] };
export const CURIOSO = { brow: 'raised', mouth: 'flat', look: [0.2, -0.1] };
export const SORPRESA = { brow: 'raised', mouth: 'open', pupil: 0.7, look: [0, 0] };

// =================================================================== ANIMALES (gomitas tiernas)
// Todos miran a +z. dead(k): tirados de lado con OJOS EN X (caricatura); marks(k): tres puntitos pequeños, sin sangre.
function eyePair(parent, x, y, z, r, rotY = 0.35) {
  const eyeM = new THREE.MeshPhysicalMaterial({ color: 0x0c0a10, roughness: 0.08, clearcoat: 1 });
  const out = [];
  for (const s of [-1, 1]) {
    const g = new THREE.Group(); g.position.set(s * x, y, z); g.rotation.y = s * rotY; parent.add(g);
    const e = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 10), eyeM); e.scale.set(1, 1.15, 0.6); g.add(e);
    const hl = new THREE.Mesh(new THREE.SphereGeometry(r * 0.3, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff })); hl.position.set(r * 0.3, r * 0.4, r * 0.45); g.add(hl);
    const X = new THREE.Group(); X.position.z = r * 0.55; g.add(X);
    for (const a of [0.785, -0.785]) { const b = new THREE.Mesh(new THREE.BoxGeometry(r * 2.4, r * 0.55, r * 0.4), new THREE.MeshBasicMaterial({ color: INK })); b.rotation.z = a; X.add(b); }
    X.visible = false; out.push({ e, hl, X });
  }
  return { set(dead) { out.forEach(o => { o.e.visible = !dead; o.hl.visible = !dead; o.X.visible = dead; }); } };
}
function threeDots(parent, x, y, z, r = 0.012, gap = 0.028, rotY = 0) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = rotY; parent.add(g);
  const m = new THREE.MeshStandardMaterial({ color: 0x3a2a30, roughness: 0.7 });
  [[-gap, gap * 0.35], [0, 0], [gap, -gap * 0.35]].forEach(([a, b]) => { const d = new THREE.Mesh(new THREE.SphereGeometry(r, 10, 8), m); d.scale.z = 0.4; d.position.set(a, b, 0); g.add(d); });
  g.visible = false; return g;
}
function legsQuad(root, mat, pts, len, r) {
  const legs = [];
  for (const [x, z] of pts) { const hp = new THREE.Group(); hp.position.set(x, len, z); root.add(hp);
    hp.add(part(capsuleDown(len - r, r, 8), mat, 0.008)); legs.push(hp); }
  return legs;
}
// pone el animal tirado de lado (k 0..1), con las patas tiesas
function deadPose(A, k, radius) {           // radius: medio ancho del cuerpo (queda apoyado de lado sobre el suelo)
  A.body.rotation.z = (Math.PI / 2) * k;
  A.body.position.set(A.baseY * k, radius * k, 0);
  A.legs.forEach((l, i) => { l.rotation.x = (i % 2 ? 0.25 : -0.25) * k; });
  A.eyes.set(k > 0.5);
}
export function oveja() {
  const root = new THREE.Group(); const body = new THREE.Group(); root.add(body);
  const wool = gummy(0xf6f2ea, { roughness: 0.7, clearcoat: 0.2, sheen: 1, sheenColor: new THREE.Color(0xffffff), emissiveIntensity: 0.05 });
  const face = gummy(0x4a3a40, { roughness: 0.45 }); const legM = gummy(0x3a2e34, { roughness: 0.5 });
  const BY = 0.52;
  const puffs = [[0, 0, 0, 0.2], [0.13, 0.04, 0.12, 0.13], [-0.13, 0.04, 0.12, 0.13], [0.13, 0.04, -0.14, 0.13], [-0.13, 0.04, -0.14, 0.13],
    [0, 0.12, 0.12, 0.13], [0, 0.12, -0.12, 0.13], [0, -0.06, 0.22, 0.12], [0, -0.06, -0.22, 0.12], [0.15, -0.06, 0, 0.12], [-0.15, -0.06, 0, 0.12], [0, 0.15, 0, 0.13]];
  const wg = new THREE.Group(); wg.position.y = BY; body.add(wg);
  for (const [x, y, z, r] of puffs) { const p = part(new THREE.SphereGeometry(r, 18, 12), wool, 0.01); p.position.set(x, y, z); wg.add(p); }
  const head = new THREE.Group(); head.position.set(0, BY + 0.1, 0.3); body.add(head);
  const hg = new RoundedBoxGeometry(0.17, 0.19, 0.2, 4, 0.07); const hm = part(hg, face, 0.009); head.add(hm);
  const tuft = part(new THREE.SphereGeometry(0.075, 14, 10), wool, 0.008); tuft.position.set(0, 0.1, -0.02); head.add(tuft);
  for (const s of [-1, 1]) { const ear = part(new THREE.SphereGeometry(0.045, 12, 8), face, 0.007); ear.scale.set(1.5, 0.5, 0.8); ear.position.set(s * 0.115, 0.04, -0.03); ear.rotation.z = s * -0.3; head.add(ear); }
  const eyes = eyePair(head, 0.045, 0.02, 0.095, 0.022, 0.3);
  const legs = legsQuad(body, legM, [[-0.1, 0.17], [0.1, 0.17], [-0.1, -0.17], [0.1, -0.17]], 0.36, 0.032);
  const dots = threeDots(body, 0, BY - 0.1, 0.345, 0.011, 0.026);
  const A = { root, body, head, legs, eyes, baseY: 0.5, dots };
  return { ...A, dead(k) { deadPose(A, k, 0.25); head.rotation.set(0.15 * k, 0, 0.1 * k); }, marks(k) { dots.visible = k > 0.5; },
    anim(t) { head.rotation.set(Math.sin(t * 1.3) * 0.08, Math.sin(t * 0.7) * 0.2, 0); } };
}
export function cabra() {
  const root = new THREE.Group(); const body = new THREE.Group(); root.add(body);
  const tx = canvasTex(256, 128, (g, w, h) => { g.fillStyle = '#eee2cc'; g.fillRect(0, 0, w, h); g.fillStyle = '#8a5a34';
    for (const [x, y, r] of [[60, 50, 34], [170, 80, 40], [220, 30, 22]]) { g.beginPath(); g.ellipse(x, y, r * 1.3, r, 0.3, 0, 7); g.fill(); } });
  const skinM = gummy(0xffffff, { map: tx, roughness: 0.5 }); const plainM = gummy(0xeee2cc, { roughness: 0.5 });
  const hornM = new THREE.MeshStandardMaterial({ color: 0x7a6a58, roughness: 0.5 });
  const bodyM = part(new THREE.CapsuleGeometry(0.16, 0.34, 6, 16), skinM, 0.01); bodyM.rotation.x = Math.PI / 2; bodyM.position.y = 0.46; body.add(bodyM);
  const neck = part(new THREE.CapsuleGeometry(0.075, 0.08, 4, 10), plainM, 0.009); neck.position.set(0, 0.58, 0.27); neck.rotation.x = 0.6; body.add(neck);
  const head = new THREE.Group(); head.position.set(0, 0.66, 0.34); body.add(head);
  const hg = new RoundedBoxGeometry(0.17, 0.18, 0.25, 4, 0.06); const hm = part(hg, plainM, 0.009); hm.position.z = 0.05; hm.rotation.x = 0.35; head.add(hm);
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), gummy(0xd8a8a0)); nose.scale.set(1.2, 0.8, 0.8); nose.position.set(0, -0.05, 0.17); head.add(nose);
  const beard = part(new THREE.ConeGeometry(0.03, 0.09, 8), gummy(0xd8ccb8), 0.006); beard.rotation.x = Math.PI; beard.position.set(0, -0.12, 0.13); head.add(beard);
  for (const s of [-1, 1]) {
    const ear = part(new THREE.SphereGeometry(0.05, 12, 8), plainM, 0.007); ear.scale.set(1.7, 0.45, 0.7); ear.position.set(s * 0.12, 0.03, -0.02); ear.rotation.z = s * 0.35; head.add(ear);
    const hn = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.12, 8), hornM); hn.position.set(s * 0.04, 0.12, -0.04); hn.rotation.set(-0.6, 0, s * -0.15); head.add(hn); }
  const eyes = eyePair(head, 0.086, 0.04, 0.075, 0.025, 1.0);
  const tail = part(new THREE.ConeGeometry(0.03, 0.08, 8), plainM, 0.006); tail.position.set(0, 0.58, -0.3); tail.rotation.x = -0.6; body.add(tail);
  const legs = legsQuad(body, plainM, [[-0.08, 0.17], [0.08, 0.17], [-0.08, -0.19], [0.08, -0.19]], 0.34, 0.032);
  for (const l of legs) { const hoof = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.035, 0.04, 10), hornM); hoof.position.y = -0.32; l.add(hoof); }
  const dots = threeDots(body, 0, 0.42, 0.335, 0.011, 0.026);
  const A = { root, body, head, legs, eyes, baseY: 0.46, dots };
  return { ...A, dead(k) { deadPose(A, k, 0.17); head.rotation.set(0.25 * k, 0, 0); }, marks(k) { dots.visible = k > 0.5; },
    anim(t) { head.rotation.set(Math.sin(t * 1.1) * 0.06, Math.sin(t * 0.6) * 0.25, 0); } };
}
export function gallina() {
  const root = new THREE.Group(); const body = new THREE.Group(); root.add(body);
  const fM = gummy(0xf6eee2, { roughness: 0.6, sheen: 0.8 }); const redM = gummy(0xe0302a, { roughness: 0.4 }); const yM = gummy(0xf0b030, { roughness: 0.4 });
  const b = part(new THREE.SphereGeometry(0.13, 20, 14), fM, 0.009); b.scale.set(0.9, 0.95, 1.15); b.position.y = 0.24; body.add(b);
  for (let i = 0; i < 3; i++) { const t = part(new THREE.ConeGeometry(0.045, 0.14, 8), fM, 0.006); t.position.set((i - 1) * 0.04, 0.33, -0.12); t.rotation.x = -0.7; body.add(t); }
  const head = new THREE.Group(); head.position.set(0, 0.4, 0.1); body.add(head);
  head.add(part(new THREE.SphereGeometry(0.065, 16, 12), fM, 0.007));
  for (let i = 0; i < 3; i++) { const c = part(new THREE.SphereGeometry(0.022, 10, 8), redM, 0.005); c.position.set(0, 0.065 + (i === 1 ? 0.01 : 0), -0.025 + i * 0.025); head.add(c); }
  const beak = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.05, 8), yM); beak.rotation.x = Math.PI / 2; beak.position.set(0, -0.005, 0.075); head.add(beak);
  const wat = part(new THREE.SphereGeometry(0.016, 8, 6), redM, 0.004); wat.scale.y = 1.6; wat.position.set(0, -0.045, 0.055); head.add(wat);
  const eyes = eyePair(head, 0.04, 0.015, 0.045, 0.013, 0.7);
  for (const s of [-1, 1]) { const w = part(new THREE.SphereGeometry(0.07, 12, 8), fM, 0.006); w.scale.set(0.35, 0.8, 1.2); w.position.set(s * 0.11, 0.24, -0.01); body.add(w); }
  const legs = [];
  for (const s of [-1, 1]) { const hp = new THREE.Group(); hp.position.set(s * 0.045, 0.15, 0); body.add(hp);
    hp.add(part(capsuleDown(0.12, 0.009, 6), yM, 0.005));
    for (let k = -1; k <= 1; k++) { const toe = new THREE.Mesh(new THREE.CapsuleGeometry(0.006, 0.04, 3, 6), yM); toe.rotation.x = Math.PI / 2; toe.rotation.y = k * 0.5; toe.position.set(Math.sin(k * 0.5) * 0.02, -0.135, 0.02); hp.add(toe); }
    legs.push(hp); }
  const dots = threeDots(body, 0, 0.22, 0.152, 0.008, 0.018);
  const A = { root, body, head, legs, eyes, baseY: 0.24, dots };
  return { ...A, dead(k) { deadPose(A, k, 0.12); head.rotation.set(0.3 * k, 0, 0.2 * k); }, marks(k) { dots.visible = k > 0.5; },
    anim(t) { head.position.z = 0.1 + Math.max(0, Math.sin(t * 5)) * 0.02; head.rotation.y = Math.sin(t * 2.3) * 0.4; } };
}
export function conejo() {
  const root = new THREE.Group(); const body = new THREE.Group(); root.add(body);
  const fM = gummy(0xc0a890, { roughness: 0.55, sheen: 0.9 }); const inM = gummy(0xf0b0b0, { roughness: 0.5 }); const wM = gummy(0xfaf6f0, { roughness: 0.6 });
  const b = part(new THREE.SphereGeometry(0.12, 20, 14), fM, 0.009); b.scale.set(0.95, 0.9, 1.25); b.position.y = 0.13; body.add(b);
  const head = new THREE.Group(); head.position.set(0, 0.25, 0.11); body.add(head);
  head.add(part(new THREE.SphereGeometry(0.085, 18, 12), fM, 0.008));
  for (const s of [-1, 1]) { const ear = new THREE.Group(); ear.position.set(s * 0.035, 0.06, -0.02); ear.rotation.set(-0.25, 0, s * -0.18); head.add(ear);
    const e = part(new THREE.CapsuleGeometry(0.025, 0.13, 4, 10), fM, 0.006); e.position.y = 0.08; e.scale.z = 0.55; ear.add(e);
    const ei = new THREE.Mesh(new THREE.CapsuleGeometry(0.014, 0.1, 4, 8), inM); ei.position.set(0, 0.08, 0.012); ei.scale.z = 0.4; ear.add(ei); }
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.013, 8, 6), inM); nose.position.set(0, -0.005, 0.085); head.add(nose);
  const eyes = eyePair(head, 0.045, 0.02, 0.065, 0.016, 0.55);
  const tail = part(new THREE.SphereGeometry(0.04, 10, 8), wM, 0.006); tail.position.set(0, 0.15, -0.15); body.add(tail);
  const legs = [];
  for (const [x, z, l] of [[-0.06, 0.08, 0.06], [0.06, 0.08, 0.06], [-0.07, -0.06, 0.05], [0.07, -0.06, 0.05]]) {
    const hp = new THREE.Group(); hp.position.set(x, 0.07, z); body.add(hp); const f = part(new THREE.SphereGeometry(0.035, 10, 8), fM, 0.006); f.scale.set(0.8, 0.7, 1.4); f.position.set(0, -0.04, 0.02); hp.add(f); legs.push(hp); }
  const dots = threeDots(body, 0, 0.12, 0.152, 0.008, 0.018);
  const A = { root, body, head, legs, eyes, baseY: 0.13, dots };
  return { ...A, dead(k) { deadPose(A, k, 0.115); head.rotation.set(0.2 * k, 0, 0); }, marks(k) { dots.visible = k > 0.5; },
    anim(t) { head.rotation.set(0, Math.sin(t * 0.8) * 0.2, 0); } };
}

// =================================================================== EL COYOTE CON SARNA (3D realista-caricaturesco)
// Sin pelo, delgado, piel rosada-grisácea arrugada con algunos mechones; ojos grandes y tristes. Nada grotesco.
export function coyote() {
  const root = new THREE.Group(); const body = new THREE.Group(); root.add(body);
  const R = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  const skinTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#c0a29a'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(120,74,74,${0.05 + R() * 0.08})`; g.lineWidth = 1 + R() * 1.5; const x = R() * w, y = R() * h;
      g.beginPath(); g.arc(x, y, 6 + R() * 10, Math.PI * (0.1 + R() * 0.2), Math.PI * (0.7 + R() * 0.2)); g.stroke(); }
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '210,140,140' : '150,120,110'},0.25)`; g.beginPath(); g.ellipse(R() * w, R() * h, 10 + R() * 30, 8 + R() * 20, R() * 3, 0, 7); g.fill(); }
    for (let i = 0; i < 1600; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '150,110,100' : '200,170,160'},${R() * 0.35})`; g.fillRect(R() * w, R() * h, 2, 2); }
    for (let i = 0; i < 40; i++) { g.fillStyle = 'rgba(120,96,70,0.45)'; const x = R() * w, y = R() * h; for (let k = 0; k < 14; k++) g.fillRect(x + (R() - 0.5) * 18, y + (R() - 0.5) * 18, 1.5, 5); } });
  skinTex.wrapS = skinTex.wrapT = THREE.RepeatWrapping;
  const bump = skinTex;
  const sk = new THREE.MeshStandardMaterial({ color: 0xffffff, map: skinTex, bumpMap: bump, bumpScale: 1.2, roughness: 0.68 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x2a1a18, roughness: 0.4 });
  const tooth = new THREE.MeshPhysicalMaterial({ color: 0xf4eedc, roughness: 0.25, clearcoat: 0.6 });
  const furM = new THREE.MeshStandardMaterial({ color: 0x8a7258, roughness: 0.9 });
  const mk = (geo, m = sk, grow = 0.006) => part(geo, m, grow);
  const prof = [[0.0, -0.3], [0.045, -0.28], [0.07, -0.22], [0.075, -0.14], [0.062, -0.04], [0.066, 0.05], [0.085, 0.14], [0.095, 0.21], [0.08, 0.27], [0.04, 0.31], [0.0, 0.32]];
  const tgeo = new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 24); const torso = mk(tgeo); torso.rotation.x = Math.PI / 2; torso.scale.set(0.82, 1, 1.15); torso.position.y = 0.4; body.add(torso);
  const chest = mk(new THREE.SphereGeometry(0.085, 18, 14)); chest.scale.set(0.8, 1.15, 1.1); chest.position.set(0, 0.37, 0.17); body.add(chest);
  for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.006, 4, 18, Math.PI), new THREE.MeshStandardMaterial({ color: 0x8a6a66, roughness: 0.8 }));
    r.position.set(0, 0.39, 0.12 - i * 0.05); r.rotation.set(0, Math.PI / 2, Math.PI); r.scale.set(1, 0.95, 0.9); body.add(r); }
  const neck = new THREE.Group(); neck.position.set(0, 0.46, 0.25); body.add(neck);
  const nm = mk(new THREE.CapsuleGeometry(0.055, 0.14, 4, 10)); nm.rotation.x = 1.0; nm.position.set(0, 0.05, 0.05); neck.add(nm);
  const head = new THREE.Group(); head.position.set(0, 0.12, 0.12); neck.add(head);
  const skull = mk(new THREE.SphereGeometry(0.09, 20, 16)); skull.scale.set(1, 0.9, 1.05); head.add(skull);
  const snG = new THREE.CylinderGeometry(0.03, 0.055, 0.17, 14); snG.rotateX(Math.PI / 2); const snout = mk(snG); snout.position.set(0, -0.03, 0.12); head.add(snout);
  const nose = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 8), dark); nose.position.set(0, -0.022, 0.21); head.add(nose);
  const jaw = new THREE.Group(); jaw.position.set(0, -0.055, 0.05); head.add(jaw);
  const jG = new THREE.CylinderGeometry(0.022, 0.04, 0.15, 12); jG.rotateX(Math.PI / 2); const jm = mk(jG); jm.position.set(0, -0.01, 0.07); jaw.add(jm);
  const fangs = [];
  for (const s of [-1, 1]) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.007, 0.032, 8), tooth); f.rotation.x = Math.PI; f.position.set(s * 0.02, -0.06, 0.17); head.add(f); fangs.push(f);
    const f2 = new THREE.Mesh(new THREE.ConeGeometry(0.006, 0.024, 8), tooth); f2.position.set(s * 0.016, 0.005, 0.12); jaw.add(f2); fangs.push(f2); }
  const ears = [];
  for (const s of [-1, 1]) { const e = new THREE.Group(); e.position.set(s * 0.045, 0.055, -0.015); head.add(e);
    const eg = new THREE.ConeGeometry(0.042, 0.12, 4); eg.translate(0, 0.06, 0); const em = mk(eg); em.scale.z = 0.35; em.rotation.y = Math.PI / 4; e.add(em);
    const ei = new THREE.Mesh(new THREE.ConeGeometry(0.026, 0.08, 4), new THREE.MeshStandardMaterial({ color: 0xd88a8a, roughness: 0.8 })); ei.position.set(0, 0.045, 0.012); ei.scale.z = 0.2; ei.rotation.y = Math.PI / 4; e.add(ei); ears.push(e);
  }
  // ojos grandes y tristes (párpado caído)
  const eyeM = new THREE.MeshPhysicalMaterial({ color: 0x1a100a, roughness: 0.15, clearcoat: 0.6, envMapIntensity: 0.2 });
  const lids = [];
  for (const s of [-1, 1]) { const g = new THREE.Group(); g.position.set(s * 0.042, 0.02, 0.071); g.rotation.y = s * 0.45; head.add(g);
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.028, 14, 10), eyeM); e.scale.z = 0.75; g.add(e);
    const hl = new THREE.Mesh(new THREE.SphereGeometry(0.006, 6, 4), new THREE.MeshBasicMaterial({ color: 0xffffff })); hl.position.set(0.008, 0.012, 0.021); g.add(hl);
    const lid = new THREE.Mesh(new THREE.SphereGeometry(0.03, 14, 10, 0, Math.PI * 2, 0, Math.PI * 0.3), sk); g.add(lid); lids.push({ lid, s }); }
  const legs = [];
  for (const [x, z] of [[-0.06, 0.2], [0.06, 0.2], [-0.065, -0.22], [0.065, -0.22]]) {
    const hp = new THREE.Group(); hp.position.set(x, 0.36, z); body.add(hp);
    hp.add(mk(capsuleDown(0.17, 0.024, 8)));
    const kn = new THREE.Group(); kn.position.y = -0.17; hp.add(kn); kn.add(mk(capsuleDown(0.16, 0.016, 8)));
    const paw = mk(new THREE.SphereGeometry(0.024, 10, 8)); paw.scale.set(1, 0.6, 1.4); paw.position.set(0, -0.178, 0.012); kn.add(paw);
    legs.push({ hp, kn }); }
  const tailP = new THREE.Group(); tailP.position.set(0, 0.42, -0.27); body.add(tailP);
  const tg = capsuleDown(0.3, 0.014, 8); const tl = mk(tg); tailP.add(tl); tailP.rotation.x = -0.4;
  const tuft = new THREE.Mesh(new THREE.SphereGeometry(0.025, 8, 6), furM); tuft.scale.set(0.8, 1.6, 0.8); tuft.position.y = -0.3; tailP.add(tuft);
  root.traverse(o => { if (o.isMesh && o.material.side !== THREE.BackSide) o.castShadow = true; });
  function pose({ t = 0, tremble = 0, sad = 1, lying = 0, jaw: jw = 0.15, headUp = 0, lid = 0.1 } = {}) {
    const j = tremble * 0.006;
    body.position.set(Math.sin(t * 47) * j, Math.sin(t * 61) * j * 0.6, 0);
    neck.rotation.set(0.35 * sad - headUp + Math.sin(t * 53) * tremble * 0.015, Math.sin(t * 0.7) * 0.1 * (1 - lying), 0);
    head.rotation.set(0.15 * sad, 0, Math.sin(t * 0.9) * 0.05);
    jaw.rotation.x = jw * 0.5;
    ears.forEach((e, i) => { e.rotation.set(-0.25 - 0.2 * sad, 0, (i ? -1 : 1) * (0.25 + 0.4 * sad)); });
    lids.forEach(({ lid: L, s }) => { L.rotation.set(-0.1 + lid * 1.3, 0, s * 0.35); });
    tailP.rotation.x = -0.4 + 0.25 * sad;
    legs.forEach((l, i) => { l.hp.rotation.x = i < 2 ? 0.08 : -0.38; l.kn.rotation.x = i < 2 ? -0.1 : 0.62; });
    if (lying > 0) {                                   // tirado de lado, quieto (sin heridas)
      body.rotation.z = Math.PI / 2 * lying; body.position.set(0.4 * lying, 0.09 * lying, 0);
      legs.forEach((l, i) => { l.hp.rotation.x = (i < 2 ? -0.5 : 0.5) * lying; l.kn.rotation.x = (i < 2 ? 0.3 : -0.3) * lying; });
      neck.rotation.set(-0.1 * lying, 0, 0); tailP.rotation.x = -1.2 * lying;
    } else body.rotation.z = 0;
  }
  pose({});
  const setDark = (k) => { sk.color.setScalar(1 - 0.92 * k); };
  return { root, body, head, neck, jaw, legs, pose, fangs, dark: setDark };
}

// =================================================================== PÁJAROS (bandada que sale volando del árbol)
export function bandada(n = 26, seed = 3) {
  const R = (() => { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  const group = new THREE.Group(); const birds = [];
  const m = new THREE.MeshStandardMaterial({ color: 0x14121a, roughness: 0.6, side: THREE.DoubleSide });
  for (let i = 0; i < n; i++) {
    const b = new THREE.Group(); group.add(b);
    const body = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), m); body.scale.set(0.8, 0.8, 1.6); b.add(body);
    const wings = [];
    for (const s of [-1, 1]) { const wg = new THREE.Group(); b.add(wg);
      const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(s * 0.2, 0.02); sh.lineTo(s * 0.14, -0.08); sh.lineTo(0, -0.06);
      const w = new THREE.Mesh(new THREE.ShapeGeometry(sh), m); w.rotation.x = -Math.PI / 2; wg.add(w); wings.push({ wg, s }); }
    birds.push({ b, wings, perch: V((R() - 0.5) * 2.4, 2.4 + R() * 1.4, (R() - 0.5) * 1.6), dir: V((R() - 0.5) * 2.2, 1.1 + R() * 0.8, -0.5 - R() * 1.5).normalize(),
      sp: 3.5 + R() * 2.5, ph: R() * 6, delay: R() * 0.25 });
  }
  function update(t, t0) {
    for (const B of birds) {
      const dt = Math.max(0, t - t0 - B.delay);
      const up = Math.min(1, dt * 3);
      B.b.position.copy(B.perch).addScaledVector(B.dir, B.sp * dt + 0.8 * dt * dt);
      B.b.lookAt(B.b.position.clone().add(B.dir));
      const f = dt > 0 ? Math.sin(t * 34 + B.ph) * 1.1 : -1.2;
      B.wings.forEach(({ wg, s }) => (wg.rotation.z = s * f * up + s * (1 - up) * -1.2));
    }
  }
  update(0, 1e9);
  return { group, update };
}

// =================================================================== UTILERÍA
export function linterna() {                    // linterna de mano: haz real + cono de luz visible
  const root = new THREE.Group();
  const m = new THREE.MeshStandardMaterial({ color: 0x2a2c34, metalness: 0.6, roughness: 0.35 });
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.2, 12), m); b.rotation.x = Math.PI / 2; root.add(b);
  const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.026, 0.06, 14), m); hd.rotation.x = Math.PI / 2; hd.position.z = 0.12; root.add(hd);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.035, 16), new THREE.MeshBasicMaterial({ color: 0xfff4d8 })); lens.position.z = 0.151; root.add(lens);
  const spot = new THREE.SpotLight(0xfff0d0, 18, 16, 0.38, 0.55, 1.4); spot.position.z = 0.15; spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024);
  spot.shadow.bias = -0.0004; root.add(spot); const tgt = new THREE.Object3D(); tgt.position.z = 3; root.add(tgt); spot.target = tgt;
  const cg = new THREE.ConeGeometry(0.9, 4.2, 24, 1, true); cg.translate(0, -2.1, 0); cg.rotateX(-Math.PI / 2);
  const cone = new THREE.Mesh(cg, new THREE.MeshBasicMaterial({ color: 0xfff0c8, transparent: true, opacity: 0.05, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
  cone.position.z = 0.15; root.add(cone);
  const gl = glowSprite(0xfff0d0, 0.3, 0.9); gl.position.z = 0.16; root.add(gl);
  root.traverse(o => { if (o.isMesh) o.castShadow = false; });
  return { root, spot, cone, glow: gl };
}
export function machete() {
  const root = new THREE.Group();
  const bl = new THREE.Shape(); bl.moveTo(0, 0); bl.lineTo(0.03, 0); bl.lineTo(0.045, -0.42); bl.quadraticCurveTo(0.02, -0.5, -0.01, -0.46); bl.lineTo(0, 0);
  const g = new THREE.ExtrudeGeometry(bl, { depth: 0.004, bevelEnabled: false });
  const blade = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0xc8ccd4, metalness: 0.9, roughness: 0.3 })); blade.position.set(-0.015, -0.06, -0.002); root.add(blade);
  const h = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.018, 0.12, 8), new THREE.MeshStandardMaterial({ color: 0x3a2214, roughness: 0.7 })); root.add(h);
  return { root };
}
export function escopeta() {                     // escopeta de rancho (se ve de perfil; nunca apunta a cámara)
  const root = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: 0x6a3a1e, roughness: 0.55 }); const metal = new THREE.MeshStandardMaterial({ color: 0x2a2a30, metalness: 0.8, roughness: 0.35 });
  const stock = new THREE.Mesh(new RoundedBoxGeometry(0.05, 0.11, 0.34, 2, 0.02), wood); stock.position.set(0, -0.03, -0.17); stock.rotation.x = 0.12; root.add(stock);
  const recv = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.06, 0.16), metal); recv.position.set(0, 0, 0.06); root.add(recv);
  for (const y of [0.012, -0.014]) { const br = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, 0.62, 10), metal); br.rotation.x = Math.PI / 2; br.position.set(0, y, 0.45); root.add(br); }
  const fore = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.035, 0.18), wood); fore.position.set(0, -0.03, 0.3); root.add(fore);
  root.traverse(o => { if (o.isMesh) { o.castShadow = true; } });
  // fogonazo: destello breve en la boca del cañón (sin mostrar impacto)
  const flash = new THREE.Group(); flash.position.z = 0.78; root.add(flash);
  const fl = glowSprite(0xffd890, 0.9, 0); flash.add(fl);
  const fl2 = glowSprite(0xff8a30, 1.6, 0); flash.add(fl2);
  const star = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.32, 6, 1, true), new THREE.MeshBasicMaterial({ color: 0xffe0a0, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
  star.rotation.x = Math.PI / 2; star.position.z = 0.16; flash.add(star);
  const light = new THREE.PointLight(0xffc070, 0, 14, 1.4); flash.add(light);
  function fire(k) { fl.material.opacity = k; fl2.material.opacity = 0.8 * k; star.material.opacity = 0.9 * k; light.intensity = 60 * k; flash.scale.setScalar(0.6 + 0.6 * k); }
  return { root, fire };
}
