// Gomitas en 3D real: nuestros personajes (hoja_personajes.png) convertidos en modelos three.js con esqueleto
// procedural. Cabeza de gomita brillante (caja redondeada con clearcoat) y contorno negro (casco invertido),
// cara dibujada en un canvas (ojos grandes, cejas, boca, bigote) que cambia de expresión y parpadea,
// cuerpo de palitos (cápsulas) con articulaciones, manos de bolita y zapatos del color del personaje.
// Todo proyecta y recibe sombras reales.
//
//   const g = gomita({ color: 0xff9a3a, shoe: 0x6a3a1a, hat: 'vaquero', mustache: true });
//   scene.add(g.root);
//   g.pose(POSE);            // ángulos de articulaciones (ver NEUTRAL)
//   g.face({ look:[x,y], blink, brow, mouth });
//   walkPose(phase), wavePose(t) ... devuelven poses; mix(a, b, k) las mezcla.
import { THREE } from '/engine3d/lib/kit.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const INK = 0x16131f;            // color de los palitos y el contorno
const HEAD = { w: 0.5, h: 0.46, d: 0.42, r: 0.19 };
export const DIM = { hip: 0.8, spine: 0.44, neck: 0.03, upper: 0.29, fore: 0.27, thigh: 0.4, shin: 0.37, limbR: 0.028 };

const hex = c => '#' + new THREE.Color(c).getHexString();
const shade = (c, k) => new THREE.Color(c).multiplyScalar(k);

function capsule(len, r, material) {
  const g = new THREE.CapsuleGeometry(r, len, 4, 10);
  g.translate(0, -len / 2, 0);                       // cuelga del pivote hacia -y
  const m = new THREE.Mesh(g, material); m.castShadow = true; m.receiveShadow = true;
  return m;
}
function outlined(geo, material, k = 1.06) {
  const g = new THREE.Group();
  const m = new THREE.Mesh(geo, material); m.castShadow = true; m.receiveShadow = true;
  const o = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide }));
  o.scale.setScalar(k);
  g.add(m, o); g.mesh = m; g.outline = o;
  return g;
}
function gummy(color, o = {}) {
  return new THREE.MeshPhysicalMaterial({ color, roughness: 0.32, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.12,
    sheen: 0.4, sheenColor: shade(color, 1.2), sheenRoughness: 0.5, ...o });
}

// ------------------------------------------------------------------ cara (canvas)
const FW = 512, FH = 472;
function drawFace(g, color, f) {
  g.fillStyle = hex(color); g.fillRect(0, 0, FW, FH);
  // la mitad de abajo un poco más oscura, como en los dibujos 2D
  const gr = g.createLinearGradient(0, FH * 0.45, 0, FH);
  gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(60,20,40,0.22)');
  g.fillStyle = gr; g.fillRect(0, 0, FW, FH);
  const cx = FW / 2, ey = FH * (0.40 + (f.eyeY || 0)), dx = 68, rx = 60, ry = 76;
  const blink = Math.min(1, Math.max(0, f.blink || 0));
  g.lineWidth = 11; g.strokeStyle = '#16131f'; g.lineCap = 'round'; g.lineJoin = 'round';
  for (const s of [-1, 1]) {
    const x = cx + s * dx, sy = ry * (1 - blink * 0.94) * (f.eyeK || 1);
    g.save();
    g.beginPath(); g.ellipse(x, ey, rx * (f.eyeK || 1), Math.max(3, sy), 0, 0, Math.PI * 2);
    g.fillStyle = f.eyeCol || '#ffffff'; g.fill(); g.stroke();
    if (blink < 0.75) {
      g.clip();
      const px = x + (f.look?.[0] || 0) * 22, py = ey - (f.look?.[1] || 0) * 26 + 6;
      const pr = (f.pupil || 1);
      g.beginPath(); g.ellipse(px, py, 28 * pr, 37 * pr, 0, 0, Math.PI * 2); g.fillStyle = f.pupilCol || '#16131f'; g.fill();
      g.beginPath(); g.ellipse(px + 8, py - 12, 8, 9, 0, 0, Math.PI * 2); g.fillStyle = '#ffffff'; g.fill();
    }
    g.restore();
    // párpado (parpadeo / cansancio)
    const lid = Math.max(blink, f.lid || 0);
    if (lid > 0.02) {
      g.save(); g.beginPath(); g.ellipse(x, ey, rx + 6, ry + 6, 0, 0, Math.PI * 2); g.clip();
      g.fillStyle = hex(shade(color, 0.92)); g.fillRect(x - rx - 10, ey - ry - 10, rx * 2 + 20, (ry * 2 + 10) * lid);
      g.beginPath(); g.moveTo(x - rx, ey - ry - 4 + (ry * 2 + 10) * lid); g.lineTo(x + rx, ey - ry - 4 + (ry * 2 + 10) * lid); g.stroke();
      g.restore();
    }
    // ceja
    const by = ey - ry - 24, b = f.brow || 'neutral';
    const tilt = { neutral: 0, angry: 0.42, worried: -0.38, raised: 0, sad: -0.3 }[b] ?? 0;
    const lift = { raised: -22, worried: -8, angry: 10, sad: -4 }[b] || 0;
    g.lineWidth = 15;
    g.beginPath();
    const ix = x - s * 30, ox = x + s * 36;        // interior / exterior
    g.moveTo(ix, by + lift + tilt * 26); g.lineTo(ox, by + lift - tilt * 18);
    g.stroke();
  }
  // boca
  const my = FH * 0.76, m = f.mouth || 'smile';
  g.lineWidth = 11; g.strokeStyle = '#16131f';
  if (f.mustache) {
    g.fillStyle = '#3a2416';
    for (const s of [-1, 1]) { g.beginPath(); g.ellipse(cx + s * 34, my - 34, 40, 15, s * -0.25, 0, Math.PI * 2); g.fill(); g.stroke(); }
  }
  g.beginPath();
  if (m === 'smile') { g.arc(cx, my - 40, 46, 0.25 * Math.PI, 0.75 * Math.PI); g.stroke(); }
  else if (m === 'flat') { g.moveTo(cx - 26, my); g.lineTo(cx + 26, my); g.stroke(); }
  else if (m === 'frown') { g.arc(cx, my + 34, 36, 1.25 * Math.PI, 1.75 * Math.PI); g.stroke(); }
  else if (m === 'o') { g.ellipse(cx, my + 2, 17, 24, 0, 0, Math.PI * 2); g.fillStyle = '#5a1a2a'; g.fill(); g.stroke();
    g.beginPath(); g.ellipse(cx, my + 14, 9, 7, 0, 0, Math.PI * 2); g.fillStyle = '#e8506a'; g.fill(); }
  else if (m === 'open') { g.moveTo(cx - 44, my - 14); g.quadraticCurveTo(cx, my - 10, cx + 44, my - 14); g.quadraticCurveTo(cx, my + 50, cx - 44, my - 14);
    g.fillStyle = '#5a1a2a'; g.fill(); g.stroke(); g.beginPath(); g.ellipse(cx, my + 18, 18, 9, 0, 0, Math.PI * 2); g.fillStyle = '#e8506a'; g.fill();
    g.fillStyle = '#ffffff'; g.fillRect(cx - 30, my - 12, 60, 10); }
  else if (m === 'grit') { g.beginPath(); g.roundRect(cx - 40, my - 18, 80, 34, 10); g.fillStyle = '#ffffff'; g.fill(); g.stroke();
    g.lineWidth = 6; for (let i = -1; i <= 1; i++) { g.beginPath(); g.moveTo(cx + i * 20, my - 18); g.lineTo(cx + i * 20, my + 16); g.stroke(); }
    g.beginPath(); g.moveTo(cx - 40, my - 1); g.lineTo(cx + 40, my - 1); g.stroke(); }
  else if (m === 'wavy') { g.moveTo(cx - 34, my); for (let i = 0; i <= 8; i++) g.lineTo(cx - 34 + i * 8.5, my + (i % 2 ? -9 : 7)); g.stroke(); }
}

// UV plano desde el frente: la cara sólo existe en la mitad delantera; atrás, color liso (esquina del canvas)
function faceUV(geo, w, h) {
  const p = geo.attributes.position, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    if (z > -0.02) uv.setXY(i, x / w + 0.5, y / h + 0.5);
    else uv.setXY(i, 0.01, 0.01);
  }
  uv.needsUpdate = true;
}

// ------------------------------------------------------------------ sombreros y accesorios
function hatMesh(kind, col) {
  const g = new THREE.Group();
  const M = (c, o) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.75, ...o });
  const add = (geo, m, y = 0, rx = 0) => { const k = new THREE.Mesh(geo, m); k.position.y = y; k.rotation.x = rx; k.castShadow = true; g.add(k); return k; };
  if (kind === 'vaquero') {
    const m = M(col ?? 0x8a5530), band = M(0x3a2214);
    const brim = add(new THREE.CylinderGeometry(0.35, 0.37, 0.025, 40), m, 0.0);
    brim.scale.set(1, 1, 0.92);
    const crown = add(new THREE.CylinderGeometry(0.18, 0.215, 0.2, 28), m, 0.11);
    crown.scale.set(1, 1, 0.86);
    const dent = add(new THREE.SphereGeometry(0.18, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), m, 0.19); dent.scale.set(1, 0.32, 0.84);
    add(new THREE.CylinderGeometry(0.22, 0.22, 0.04, 28), band, 0.035).scale.set(1, 1, 0.87);
    // ala levantada a los lados
    const p = brim.geometry.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i); p.setY(i, p.getY(i) + Math.pow(Math.abs(x) / 0.37, 3) * 0.08); }
    brim.geometry.computeVertexNormals();
  } else if (kind === 'policia') {
    const m = M(col ?? 0x1e2a58, { roughness: 0.5 }), black = M(0x101018, { roughness: 0.3 });
    const top = add(new THREE.CylinderGeometry(0.3, 0.24, 0.17, 32), m, 0.09);
    top.scale.set(1, 1, 0.95);
    add(new THREE.CylinderGeometry(0.245, 0.245, 0.05, 32), black, 0.025);
    const visor = add(new THREE.CylinderGeometry(0.2, 0.2, 0.018, 24, 1, false, -Math.PI / 2, Math.PI), black, 0.0);
    visor.position.z = 0.17; visor.rotation.x = 0.25; visor.scale.set(1.15, 1, 0.75);
    const star = new THREE.Mesh(new THREE.CircleGeometry(0.045, 5), new THREE.MeshStandardMaterial({ color: 0xf0c040, metalness: 0.7, roughness: 0.3 }));
    star.position.set(0, 0.1, 0.268); star.rotation.x = -0.32; star.rotation.z = Math.PI / 2; g.add(star);
  } else if (kind === 'copa') {
    const m = M(col ?? 0x221e2a, { roughness: 0.45 }), band = M(0xd83a4a);
    add(new THREE.CylinderGeometry(0.36, 0.36, 0.03, 36), m, 0.0);
    add(new THREE.CylinderGeometry(0.22, 0.22, 0.42, 30), m, 0.22);
    add(new THREE.CylinderGeometry(0.225, 0.225, 0.07, 30), band, 0.06);
  } else if (kind === 'casco') {
    const m = M(col ?? 0xf0b830, { roughness: 0.35 });
    const d = add(new THREE.SphereGeometry(0.29, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), m, -0.02); d.scale.set(1, 0.85, 0.95);
    add(new THREE.CylinderGeometry(0.34, 0.34, 0.025, 32), m, -0.02).scale.set(1, 1, 0.95);
    const lamp = add(new THREE.CylinderGeometry(0.05, 0.05, 0.04, 16), new THREE.MeshStandardMaterial({ color: 0xfff4c0, emissive: 0xfff0b0, emissiveIntensity: 1.5 }), 0.12);
    lamp.rotation.x = Math.PI / 2; lamp.position.z = 0.27;
  } else if (kind === 'gorro') {
    const m = M(col ?? 0xd83a4a, { roughness: 0.95 });
    const d = add(new THREE.SphereGeometry(0.27, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), m, -0.02); d.scale.set(1, 1.0, 0.95);
    add(new THREE.CylinderGeometry(0.275, 0.275, 0.08, 28), M(shade(col ?? 0xd83a4a, 1.15), { roughness: 0.95 }), 0.01);
    add(new THREE.SphereGeometry(0.06, 14, 10), M(0xf4f0e8, { roughness: 1 }), 0.28);
  }
  return g;
}

// ------------------------------------------------------------------ modelo
export const NEUTRAL = {
  bob: 0, lean: 0, side: 0, turn: 0,           // cadera: altura extra, inclinación adelante, lateral, giro del torso
  headX: 0, headY: 0, headZ: 0,                 // cabeza: asentir, voltear, ladear
  armL: [0.05, 0.12, 0.1, 0], armR: [0.05, 0.12, 0.1, 0],   // [adelante, afuera, codo adelante, codo afuera]
  legL: [0, 0.03, 0], legR: [0, 0.03, 0],       // [adelante, afuera, rodilla]
};

export function gomita({ color = 0xff6a50, shoe, hand, hat = null, hatColor, mustache = false, tie = null, scale = 1 } = {}) {
  shoe = shoe ?? shade(color, 0.45).getHex();
  hand = hand ?? color;
  const D = DIM;
  const ink = new THREE.MeshStandardMaterial({ color: INK, roughness: 0.55 });
  const root = new THREE.Group(); root.scale.setScalar(scale);
  const hips = new THREE.Group(); hips.position.y = D.hip; root.add(hips);
  const torso = new THREE.Group(); hips.add(torso);
  const spine = capsule(D.spine, D.limbR * 1.15, ink); spine.rotation.x = Math.PI; torso.add(spine);   // hacia arriba
  const neck = new THREE.Group(); neck.position.y = D.spine; torso.add(neck);

  // cabeza
  const headG = new THREE.Group(); headG.position.y = D.neck + HEAD.h / 2 - 0.02; neck.add(headG);
  const geo = new RoundedBoxGeometry(HEAD.w, HEAD.h, HEAD.d, 7, HEAD.r);
  faceUV(geo, HEAD.w, HEAD.h);
  const cv = document.createElement('canvas'); cv.width = FW; cv.height = FH;
  const cg = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const headMat = gummy(0xffffff, { map: tex });
  const head = outlined(geo, headMat, 1.045); headG.add(head);
  let hatG = null;
  if (hat) { hatG = hatMesh(hat, hatColor); hatG.position.y = HEAD.h / 2 - 0.035; headG.add(hatG); }
  // corbata / moño
  if (tie) {
    const tm = new THREE.MeshStandardMaterial({ color: tie, roughness: 0.6 });
    const t = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.16, 0.025), tm); t.position.set(0, -0.09, 0.035); t.castShadow = true; neck.add(t);
    const k = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.04, 0.03), tm); k.position.set(0, -0.005, 0.035); neck.add(k);
  }

  // brazos
  const handMat = gummy(hand);
  function arm(side) {
    const sh = new THREE.Group(); sh.position.set(side * 0.025, -0.02, 0); neck.add(sh);
    sh.rotation.order = 'ZXY';
    sh.add(capsule(D.upper, D.limbR, ink));
    const el = new THREE.Group(); el.position.y = -D.upper; el.rotation.order = 'ZXY'; sh.add(el);
    el.add(capsule(D.fore, D.limbR, ink));
    const h = outlined(new THREE.SphereGeometry(0.052, 20, 14), handMat, 1.12); h.position.y = -D.fore - 0.02; el.add(h);
    return { sh, el, hand: h };
  }
  const aL = arm(1), aR = arm(-1);
  // piernas
  const shoeMat = gummy(shoe, { roughness: 0.4 });
  function leg(side) {
    const hp = new THREE.Group(); hp.position.set(side * 0.055, 0, 0); hp.rotation.order = 'ZXY'; hips.add(hp);
    hp.add(capsule(D.thigh, D.limbR, ink));
    const kn = new THREE.Group(); kn.position.y = -D.thigh; hp.add(kn);
    kn.add(capsule(D.shin, D.limbR, ink));
    const ft = new THREE.Group(); ft.position.y = -D.shin; kn.add(ft);
    const sg = new THREE.CapsuleGeometry(0.05, 0.1, 4, 12); sg.rotateX(Math.PI / 2); sg.scale(1.05, 0.7, 1);
    const s = outlined(sg, shoeMat, 1.08); s.position.set(0, 0.005, 0.045); ft.add(s);
    return { hp, kn, ft };
  }
  const lL = leg(1), lR = leg(-1);
  root.traverse(o => { if (o.isMesh && o.material !== undefined && !(o.material.side === THREE.BackSide)) o.castShadow = true; });

  // ---- cara
  let faceKey = '';
  const F = { look: [0, 0], blink: 0, brow: 'neutral', mouth: 'smile', mustache };
  function face(f = {}) {
    Object.assign(F, f);
    const key = JSON.stringify(F);
    if (key === faceKey) return;
    faceKey = key; drawFace(cg, color, F); tex.needsUpdate = true;
  }
  face({});

  // ---- pose
  function pose(P) {
    P = { ...NEUTRAL, ...P };
    hips.position.y = D.hip + P.bob;
    torso.rotation.set(P.lean, P.turn, P.side);
    headG.rotation.set(P.headX, P.headY, P.headZ, 'YXZ');
    const setArm = (a, v, s) => { a.sh.rotation.set(-v[0], 0, s * v[1]); a.el.rotation.set(-v[2], 0, s * (v[3] || 0)); };
    setArm(aL, P.armL, 1); setArm(aR, P.armR, -1);
    const setLeg = (l, v, s) => { l.hp.rotation.set(-v[0], 0, s * v[1]); l.kn.rotation.set(v[2], 0, 0); l.ft.rotation.set(v[0] - v[2], 0, 0); };
    setLeg(lL, P.legL, 1); setLeg(lR, P.legR, -1);
  }
  pose({});
  const headWorld = new THREE.Vector3();
  return { root, hips, torso, neck, head: headG, hat: hatG, armL: aL, armR: aR, legL: lL, legR: lR, face, pose, F,
    headPos() { headG.getWorldPosition(headWorld); return headWorld; },
    // alto aproximado (pies → copa del sombrero) para encuadres
    height: (D.hip + D.spine + D.neck + HEAD.h + (hat ? 0.12 : 0)) * scale };
}

// ------------------------------------------------------------------ poses y ciclos
export const mix = (a, b, k) => {
  const o = {};
  for (const key of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const x = a[key] ?? NEUTRAL[key], y = b[key] ?? NEUTRAL[key];
    o[key] = Array.isArray(x) ? x.map((v, i) => v + ((y[i] ?? 0) - v) * k) : x + (y - x) * k;
  }
  return o;
};
export const blendAll = (...pairs) => pairs.reduce((acc, [p, k]) => mix(acc, p, k), { ...NEUTRAL });

// respiración / balanceo en reposo
export function idlePose(t, k = 1) {
  const b = Math.sin(t * 2.1);
  return { bob: b * 0.006 * k, lean: 0.02 + b * 0.012 * k, side: Math.sin(t * 0.9) * 0.02 * k, headZ: Math.sin(t * 0.8 + 1) * 0.04 * k,
    headX: Math.sin(t * 1.3) * 0.02 * k,
    armL: [0.04 + b * 0.03, 0.13 + b * 0.02, 0.12, 0], armR: [0.04 - b * 0.03, 0.13 - b * 0.02, 0.12, 0],
    legL: [0, 0.03, 0], legR: [0, 0.03, 0] };
}
// ciclo de caminata; phase en radianes (2π = dos pasos). Devuelve también la distancia avanzada por radian
export const STRIDE = 0.55;                         // metros por paso
export function walkPose(ph, k = 1) {
  const s = Math.sin(ph), c = Math.cos(ph);
  const A = 0.42 * k;
  const kneeL = Math.max(0, Math.sin(ph + Math.PI * 0.5)) * 0.75 * k + 0.05;
  const kneeR = Math.max(0, Math.sin(ph + Math.PI * 1.5)) * 0.75 * k + 0.05;
  return { bob: (Math.abs(c) - 0.6) * 0.035 * k, lean: 0.07 * k, side: s * 0.03 * k, turn: s * 0.08 * k,
    headX: -0.03 * k, headZ: -s * 0.03 * k,
    armL: [-s * 0.5 * k, 0.1, 0.25 + Math.max(0, -s) * 0.35 * k, 0], armR: [s * 0.5 * k, 0.1, 0.25 + Math.max(0, s) * 0.35 * k, 0],
    legL: [s * A, 0.02, kneeL], legR: [-s * A, 0.02, kneeR] };
}
export const walkSpeed = (freq) => freq * 2 * STRIDE * 0.5 * 2;   // m/s para freq ciclos por segundo (2 pasos por ciclo)
// saludo con la mano derecha (side=-1) o izquierda (side=1)
export function wavePose(t, side = -1, k = 1) {
  const w = Math.sin(t * 9) * 0.38;
  const a = [0.45 * k, 2.1 * k, 0.2, (0.4 + w) * k];
  return side < 0 ? { armR: a, headZ: 0.08 * k } : { armL: a, headZ: -0.08 * k };
}
// señalar al frente con un brazo
export function pointPose(side = -1, k = 1, dir = 0.35) {
  const a = [1.45 * k, dir * k, 0.05, 0];
  return side < 0 ? { armR: a } : { armL: a };
}
// manos a la cara (susto)
export const scaredPose = k => ({ lean: -0.06 * k, armL: [0.9 * k, 0.45 * k, 2.25 * k, -0.2 * k], armR: [0.9 * k, 0.45 * k, 2.25 * k, -0.2 * k], bob: -0.02 * k });
// brazos abiertos (sorpresa / "¿qué?")
export const shrugPose = k => ({ armL: [0.3 * k, 0.95 * k, 0.3 * k, 0.9 * k], armR: [0.3 * k, 0.95 * k, 0.3 * k, 0.9 * k], headZ: 0.1 * k });
// parpadeo automático: devuelve 0..1
export function blinkAt(t, seed = 0) {
  const period = 2.9 + (seed % 3) * 0.6, ph = ((t + seed * 0.77) % period) / period;
  const d = Math.abs(ph - 0.5) * period;            // segundos al centro del parpadeo
  return Math.max(0, 1 - d / 0.07);
}
