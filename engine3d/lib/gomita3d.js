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
// v2 (Charro Negro): brillo especular suave (sin rayas sobre la cara); el reflejo pequeño va pintado a un lado.
// Translucidez de gomita: un poco de luz propia del color del cuerpo + sheen en los bordes.
export function gummy(color, o = {}) {
  return new THREE.MeshPhysicalMaterial({ color, roughness: 0.5, metalness: 0, clearcoat: 0.45, clearcoatRoughness: 0.5,
    envMapIntensity: 0.45, sheen: 0.6, sheenColor: shade(color, 1.4), sheenRoughness: 0.45,
    emissive: color, emissiveIntensity: 0.06, ...o });
}

// ------------------------------------------------------------------ cara (canvas)
const FW = 512, FH = 472;
function drawFace(g, color, f, e) {
  g.fillStyle = hex(color); g.fillRect(0, 0, FW, FH);
  // mapa de emisión: brillo interno tenue del color + pupilas que brillan (ojos rojos)
  e.fillStyle = hex(shade(color, f.blackout ? 0 : 0.05)); e.fillRect(0, 0, FW, FH);
  // la mitad de abajo un poco más oscura, como en los dibujos 2D
  const gr = g.createLinearGradient(0, FH * 0.45, 0, FH);
  gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(60,20,40,0.22)');
  g.fillStyle = gr; g.fillRect(0, 0, FW, FH);
  // reflejo pequeño, a un lado (arriba a la izquierda), sin tapar los ojos
  if (!f.noShine) { const hg = g.createRadialGradient(FW * 0.17, FH * 0.13, 2, FW * 0.17, FH * 0.13, 46);
    hg.addColorStop(0, 'rgba(255,255,255,0.75)'); hg.addColorStop(0.45, 'rgba(255,255,255,0.25)'); hg.addColorStop(1, 'rgba(255,255,255,0)');
    g.save(); g.translate(FW * 0.17, FH * 0.13); g.scale(1, 0.55); g.rotate(-0.4); g.translate(-FW * 0.17, -FH * 0.13);
    g.fillStyle = hg; g.fillRect(0, 0, FW, FH); g.restore(); }
  const INKC = f.ink || '#16131f';
  const cx = FW / 2, ey = FH * (0.40 + (f.eyeY || 0)), dx = 68, rx = 60, ry = 76;
  const blink = Math.min(1, Math.max(0, f.blink || 0));
  g.lineWidth = f.eyeLine || 13; g.strokeStyle = INKC; g.lineCap = 'round'; g.lineJoin = 'round';
  for (const s of [-1, 1]) {
    const x = cx + s * dx, sy = ry * (1 - blink * 0.94) * (f.eyeK || 1);
    g.save();
    g.beginPath(); g.ellipse(x, ey, rx * (f.eyeK || 1), Math.max(3, sy), 0, 0, Math.PI * 2);
    g.fillStyle = f.eyeCol || '#ffffff'; g.fill(); g.stroke();
    if (blink < 0.75) {
      g.clip();
      const px = x + (f.look?.[0] || 0) * 22, py = ey - (f.look?.[1] || 0) * 26 + 6;
      const pr = (f.pupil || 1);
      g.beginPath(); g.ellipse(px, py, 28 * pr, 37 * pr, 0, 0, Math.PI * 2); g.fillStyle = f.glow ? '#ff2a14' : (f.pupilCol || '#16131f'); g.fill();
      if (f.glow) {                                   // pupilas rojas brillantes (también en el mapa de emisión)
        e.save(); e.beginPath(); e.ellipse(x, ey, rx * (f.eyeK || 1), Math.max(3, sy), 0, 0, Math.PI * 2); e.clip();
        const rg = e.createRadialGradient(px, py, 2, px, py, 40 * pr);
        rg.addColorStop(0, '#ffd0a0'); rg.addColorStop(0.35, '#ff3010'); rg.addColorStop(1, 'rgba(255,20,0,0)');
        e.fillStyle = rg; e.fillRect(px - 60, py - 60, 120, 120); e.restore();
        g.beginPath(); g.ellipse(px, py, 11 * pr, 15 * pr, 0, 0, Math.PI * 2); g.fillStyle = '#ffc080'; g.fill();
      }
      if (f.shineCol) {                               // reflejo de color en el ojo (oro)
        g.beginPath(); g.ellipse(px - 6, py + 8, 16 * pr, 10 * pr, 0, 0, Math.PI * 2); g.fillStyle = f.shineCol; g.fill();
        e.beginPath(); e.ellipse(px - 6, py + 8, 16 * pr, 10 * pr, 0, 0, Math.PI * 2); e.fillStyle = '#806010'; e.fill();
      }
      if (!f.blackout) { g.beginPath(); g.ellipse(px + 8, py - 12, 8, 9, 0, 0, Math.PI * 2); g.fillStyle = '#ffffff'; g.fill(); }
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
    if (f.evil) {                                     // párpado en diagonal: mirada en V
      g.save(); g.beginPath(); g.ellipse(x, ey, rx + 8, ry + 8, 0, 0, Math.PI * 2); g.clip();
      const ix = x - s * (rx + 10), ox = x + s * (rx + 10), yi = ey - ry * 0.05, yo = ey - ry * 0.95;
      g.beginPath(); g.moveTo(ix, yi); g.lineTo(ox, yo); g.lineTo(ox, ey - ry - 20); g.lineTo(ix, ey - ry - 20); g.closePath();
      g.fillStyle = hex(shade(color, 0.9)); g.fill();
      g.beginPath(); g.moveTo(ix, yi); g.lineTo(ox, yo); g.stroke(); g.restore();
    }
    // ceja
    const by = ey - ry - 24, b = f.brow || 'neutral';
    const tilt = { neutral: 0, angry: 0.42, worried: -0.38, raised: 0, sad: -0.3, evil: 0.95, smug: -0.12, kind: -0.12, stern: 0.25 }[b] ?? 0;
    const lift = { raised: -22, worried: -8, angry: 10, sad: -4, evil: 26, smug: -12, kind: -6, stern: 6 }[b] || 0;
    g.lineWidth = b === 'evil' ? 22 : 15;
    g.beginPath();
    const ix = x - s * 30, ox = x + s * 36;        // interior / exterior
    g.moveTo(ix, by + lift + tilt * 26); g.lineTo(ox, by + lift - tilt * 18);
    g.stroke();
  }
  // boca
  const my = FH * 0.76, m = f.mouth || 'smile';
  g.lineWidth = 11; g.strokeStyle = INKC;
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
  else if (m === 'salesman') {                        // sonrisa amplia y amable de vendedor (enseña los dientes de arriba)
    g.moveTo(cx - 78, my - 30); g.quadraticCurveTo(cx, my - 14, cx + 78, my - 30); g.quadraticCurveTo(cx, my + 42, cx - 78, my - 30);
    g.fillStyle = '#4a1020'; g.fill();
    g.save(); g.clip(); g.fillStyle = '#fffaf0'; g.fillRect(cx - 80, my - 34, 160, 26); g.restore();
    g.beginPath(); g.moveTo(cx - 78, my - 30); g.quadraticCurveTo(cx, my - 14, cx + 78, my - 30); g.quadraticCurveTo(cx, my + 42, cx - 78, my - 30); g.stroke();
    g.beginPath(); g.arc(cx - 86, my - 36, 12, 0.2, 1.6); g.stroke(); g.beginPath(); g.arc(cx + 86, my - 36, 12, Math.PI - 1.6, Math.PI - 0.2); g.stroke(); }
  else if (m === 'grin') {                            // sonrisa enorme de oreja a oreja con dientes (cara tenebrosa)
    const o = f.open ?? 0.35, hw = 168, top = my - 62, bot = my + 20 + o * 70;
    const path = () => { g.beginPath(); g.moveTo(cx - hw, top - 30); g.quadraticCurveTo(cx, top + 30, cx + hw, top - 30); g.quadraticCurveTo(cx + hw * 0.7, bot, cx, bot); g.quadraticCurveTo(cx - hw * 0.7, bot, cx - hw, top - 30); g.closePath(); };
    path(); g.fillStyle = '#2a0408'; g.fill();
    g.save(); path(); g.clip();
    g.fillStyle = '#fff6e0';                          // dientes de arriba (puntiagudos) y de abajo
    for (let i = -7; i <= 7; i++) { const x = cx + i * 22, yb = top + 6 + (1 - Math.cos(i / 7 * 1.2)) * -40 + 26;
      g.beginPath(); g.moveTo(x - 11, top - 60); g.lineTo(x + 11, top - 60); g.lineTo(x + 9, yb); g.lineTo(x, yb + 14); g.lineTo(x - 9, yb); g.closePath(); g.fill(); }
    for (let i = -6; i <= 6; i++) { const x = cx + i * 22, yt = bot - 26 - o * 6;
      g.beginPath(); g.moveTo(x - 10, bot + 10); g.lineTo(x + 10, bot + 10); g.lineTo(x + 8, yt); g.lineTo(x, yt - 12); g.lineTo(x - 8, yt); g.closePath(); g.fill(); }
    g.lineWidth = 4; g.strokeStyle = 'rgba(80,40,30,0.6)';
    for (let i = -7; i <= 7; i++) { g.beginPath(); g.moveTo(cx + i * 22 + 11, top - 40); g.lineTo(cx + i * 22 + 11, top + 30); g.stroke(); }
    g.restore(); g.lineWidth = 13; g.strokeStyle = INKC; path(); g.stroke(); }
  else if (m === 'talk') { const o = f.open ?? 0.5; g.ellipse(cx, my - 6, 40, 8 + o * 26, 0, 0, Math.PI * 2); g.fillStyle = '#5a1a2a'; g.fill(); g.stroke(); }
  else if (m === 'kind') { g.arc(cx, my - 30, 30, 0.3 * Math.PI, 0.7 * Math.PI); g.stroke(); }
  else if (m === 'wavy') { g.moveTo(cx - 34, my); for (let i = 0; i <= 8; i++) g.lineTo(cx - 34 + i * 8.5, my + (i % 2 ? -9 : 7)); g.stroke(); }
  // sombra del ala del sombrero sobre la parte de arriba de la cara
  if (f.shade) { const sg = g.createLinearGradient(0, 0, 0, FH * 0.62); sg.addColorStop(0, `rgba(8,2,14,${0.85 * f.shade})`); sg.addColorStop(1, 'rgba(8,2,14,0)');
    g.fillStyle = sg; g.fillRect(0, 0, FW, FH); }
  if (f.blackout) { g.fillStyle = '#000'; g.fillRect(0, 0, FW, FH); }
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
  } else if (kind === 'palma') {                    // sombrero de palma tejida (campesino)
    const wt = (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 256; const c = cv.getContext('2d');
      c.fillStyle = '#d8b46a'; c.fillRect(0, 0, 256, 256);
      for (let y = 0; y < 256; y += 8) for (let x = 0; x < 256; x += 8) { const o = ((x + y) / 8) % 2;
        c.fillStyle = o ? 'rgba(120,80,30,0.35)' : 'rgba(255,240,190,0.35)'; c.fillRect(x, y, o ? 8 : 3, o ? 3 : 8); }
      const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 4); return t; })();
    const m = M(col ?? 0xffffff, { map: wt, roughness: 0.95, side: THREE.DoubleSide }), band = M(0x5a3a20);
    const brim = add(new THREE.CylinderGeometry(0.42, 0.44, 0.02, 48, 2), m, 0.0);
    const p = brim.geometry.attributes.position;          // ala ondulada que cae un poco al frente y atrás
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), r = Math.hypot(x, z), a = Math.atan2(z, x);
      p.setY(i, p.getY(i) - Math.max(0, r - 0.22) * (0.18 * Math.abs(Math.sin(a)) - 0.05) + Math.sin(a * 7) * 0.006 * (r > 0.38)); }
    brim.geometry.computeVertexNormals();
    const crown = add(new THREE.SphereGeometry(0.2, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), m, 0.0); crown.scale.set(1, 1.05, 0.92);
    add(new THREE.CylinderGeometry(0.205, 0.205, 0.045, 28), band, 0.03).scale.set(1, 1, 0.92);
    const rim = add(new THREE.TorusGeometry(0.43, 0.012, 6, 48), m, -0.005); rim.rotation.x = Math.PI / 2;
  } else if (kind === 'charro') {                   // sombrero de charro: ala muy ancha con borde enrollado, copa alta, greca de plata
    const felt = M(col ?? 0x141018, { roughness: 0.62 });
    const silverM = new THREE.MeshStandardMaterial({ color: 0xe8e8f0, metalness: 1, roughness: 0.2, envMapIntensity: 1.6, emissive: 0x303040, emissiveIntensity: 0.4 });
    const et = (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 512; const c = cv.getContext('2d');
      c.fillStyle = '#141018'; c.fillRect(0, 0, 512, 512); c.strokeStyle = '#d8d8e4'; c.lineWidth = 5; c.lineCap = 'round';
      for (let k = 0; k < 22; k++) { const a = k / 22 * Math.PI * 2; c.save(); c.translate(256 + Math.cos(a) * 200, 256 + Math.sin(a) * 200); c.rotate(a);
        c.beginPath(); c.arc(0, -10, 14, Math.PI * 0.2, Math.PI * 1.6); c.stroke(); c.beginPath(); c.arc(0, 12, 9, Math.PI * 1.2, Math.PI * 2.6); c.stroke(); c.restore(); }
      c.beginPath(); c.arc(256, 256, 226, 0, 7); c.stroke(); c.beginPath(); c.arc(256, 256, 166, 0, 7); c.stroke();
      const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; })();
    const brimM = M(0xffffff, { map: et, roughness: 0.55, metalness: 0.25 });
    const brim = add(new THREE.CylinderGeometry(0.5, 0.5, 0.02, 64, 3), [felt, brimM, felt], 0.0);
    const p = brim.geometry.attributes.position;           // ala cóncava que sube hacia el borde
    for (let i = 0; i < p.count; i++) { const r = Math.hypot(p.getX(i), p.getZ(i)); p.setY(i, p.getY(i) + Math.pow(Math.max(0, r - 0.2) / 0.3, 2.2) * 0.065); }
    brim.geometry.computeVertexNormals();
    const roll = add(new THREE.TorusGeometry(0.5, 0.026, 8, 64), felt, 0.07); roll.rotation.x = Math.PI / 2;
    const crown = add(new THREE.CylinderGeometry(0.13, 0.215, 0.3, 32), felt, 0.15);
    const top = add(new THREE.SphereGeometry(0.13, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), felt, 0.3); top.scale.set(1, 0.5, 1);
    for (let k = 0; k < 4; k++) { const d = add(new THREE.SphereGeometry(0.05, 10, 8), felt, 0.31); const a = k * Math.PI / 2 + Math.PI / 4; d.position.x = Math.cos(a) * 0.09; d.position.z = Math.sin(a) * 0.09; d.scale.set(0.7, 0.5, 0.7); }
    add(new THREE.CylinderGeometry(0.215, 0.222, 0.05, 32), silverM, 0.04);
    add(new THREE.TorusGeometry(0.205, 0.008, 6, 32), silverM, 0.075).rotation.x = Math.PI / 2;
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

// ropa (v2): outfit = { shirt, sleeve, pants, torsoW, jacket, shirtFront, bow, buttons, paliacate, skirt, rebozo, braid, belt }
const cloth = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.88, ...o });
const SILVER = () => new THREE.MeshStandardMaterial({ color: 0xf0f0f8, metalness: 1.0, roughness: 0.16, envMapIntensity: 1.6, emissive: 0x30303a, emissiveIntensity: 0.4 });
function inkShell(geo, k = 1.0, grow = 0.012) {
  const g = geo.clone(); const p = g.attributes.position, n = g.attributes.normal;
  for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + n.getX(i) * grow, p.getY(i) + n.getY(i) * grow, p.getZ(i) + n.getZ(i) * grow);
  return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide }));
}
function limb(len, r, material, outline = true) {
  const g = new THREE.CapsuleGeometry(r, len, 4, 12); g.translate(0, -len / 2, 0);
  const grp = new THREE.Group();
  const m = new THREE.Mesh(g, material); m.castShadow = true; m.receiveShadow = true; grp.add(m);
  if (outline) grp.add(inkShell(g, 1, 0.011));
  return grp;
}
function patternTex(w, h, draw) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

export function gomita({ color = 0xff6a50, shoe, hand, hat = null, hatColor, mustache = false, tie = null, scale = 1, outfit = null, finger = false } = {}) {
  shoe = shoe ?? shade(color, 0.45).getHex();
  hand = hand ?? color;
  const D = DIM, O = outfit;
  const ink = new THREE.MeshStandardMaterial({ color: INK, roughness: 0.55 });
  const root = new THREE.Group(); root.scale.setScalar(scale);
  const hips = new THREE.Group(); hips.position.y = D.hip; root.add(hips);
  const torso = new THREE.Group(); hips.add(torso);
  const neck = new THREE.Group(); neck.position.y = D.spine; torso.add(neck);
  const silver = O?.buttons ? SILVER() : null;
  const stud = (parent, x, y, z, r = 0.014) => { const b = new THREE.Mesh(new THREE.SphereGeometry(r, 12, 8), silver); b.position.set(x, y, z); b.castShadow = true; parent.add(b); return b; };
  let TW = 0.05;
  if (!O) {
    const spine = capsule(D.spine, D.limbR * 1.15, ink); spine.rotation.x = Math.PI; torso.add(spine);   // hacia arriba
  } else {
    TW = O.torsoW ?? 0.34;
    const tg = new RoundedBoxGeometry(TW, D.spine + 0.06, 0.21, 4, 0.08);
    { const p = tg.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), k = 0.84 + 0.16 * Math.min(1, Math.max(0, (y + 0.1) / 0.3)); p.setX(i, p.getX(i) * k); } tg.computeVertexNormals(); }
    const tm = cloth(O.jacket ?? O.shirt ?? 0xe8dcc0, O.jacket ? { roughness: 0.6 } : {});
    const tmesh = new THREE.Mesh(tg, tm); tmesh.position.y = D.spine / 2 - 0.01; tmesh.castShadow = tmesh.receiveShadow = true; torso.add(tmesh);
    const sh = inkShell(tg, 1, 0.012); sh.position.copy(tmesh.position); torso.add(sh);
    if (O.shirtFront) {                               // pechera blanca (traje de charro)
      const f = new THREE.Mesh(new THREE.PlaneGeometry(0.11, 0.3), cloth(O.shirtFront)); f.position.set(0, D.spine - 0.17, 0.1065); torso.add(f);
      if (O.bow) { const bm = cloth(O.bow, { roughness: 0.5 });
        for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.1, 4), bm); w.rotation.z = s * Math.PI / 2; w.position.set(s * 0.05, D.spine - 0.04, 0.12); w.scale.set(1, 1, 0.4); torso.add(w); }
        const k = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 8), bm); k.position.set(0, D.spine - 0.04, 0.125); torso.add(k); }
    }
    if (O.buttons) {                                  // botonadura de plata: dos filas al frente + greca
      for (const s of [-1, 1]) for (let i = 0; i < 3; i++) stud(torso, s * 0.085, D.spine - 0.1 - i * 0.085, 0.108, 0.013);
      for (const s of [-1, 1]) { const tr = new THREE.Mesh(new THREE.TorusGeometry(0.04, 0.006, 6, 18, Math.PI), silver);
        tr.position.set(s * 0.1, D.spine * 0.32, 0.107); tr.rotation.z = s > 0 ? 0 : Math.PI; torso.add(tr); }
    }
    if (O.belt) { const bt = new THREE.Mesh(new THREE.CylinderGeometry(TW * 0.43, TW * 0.43, 0.045, 24), cloth(O.belt, { roughness: 0.5 })); bt.scale.z = 0.66; bt.position.y = 0.02; torso.add(bt);
      const bk = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.04, 0.01), silver || new THREE.MeshStandardMaterial({ color: 0xc8a050, metalness: 0.9, roughness: 0.3 })); bk.position.set(0, 0.02, 0.1); torso.add(bk); }
    if (O.paliacate) {                                // paliacate rojo anudado al cuello
      const pt = patternTex(128, 128, (g, w, h) => { g.fillStyle = '#c81e28'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff4e8';
        for (let y = 6; y < h; y += 16) for (let x = (y / 16 % 2) * 8 + 4; x < w; x += 16) { g.beginPath(); g.arc(x, y, 2.6, 0, 7); g.fill(); } });
      const pm = cloth(O.paliacate === true ? 0xffffff : O.paliacate, { map: pt, side: THREE.DoubleSide });
      const tri = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.17, 3), pm); tri.rotation.x = Math.PI; tri.rotation.y = Math.PI; tri.scale.z = 0.35;
      tri.position.set(0, D.spine - 0.08, 0.1); torso.add(tri);
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.022, 8, 20), pm); ring.rotation.x = Math.PI / 2; ring.scale.y = 0.7; ring.position.y = D.spine + 0.005; torso.add(ring);
    }
    if (O.rebozo) {                                   // rebozo sobre los hombros, rayado y con flecos
      const rt = patternTex(256, 128, (g, w, h) => { g.fillStyle = O.rebozo; g.fillRect(0, 0, w, h);
        for (let x = 0; x < w; x += 6) { g.fillStyle = x % 12 ? 'rgba(255,255,255,0.10)' : 'rgba(0,0,0,0.18)'; g.fillRect(x, 0, 2, h * 0.86); }
        g.fillStyle = 'rgba(255,240,220,0.35)'; g.fillRect(0, h * 0.7, w, 4);
        g.clearRect(0, h * 0.86, w, h * 0.14); g.fillStyle = O.rebozo; for (let x = 0; x < w; x += 5) g.fillRect(x, h * 0.86, 2, h * 0.14); });
      const rm = cloth(0xffffff, { map: rt, side: THREE.DoubleSide, alphaTest: 0.5, transparent: false });
      rt.format = THREE.RGBAFormat;
      const rg = new THREE.SphereGeometry(0.27, 28, 12, 0, Math.PI * 2, 0.5, 1.15);
      const r = new THREE.Mesh(rg, rm); r.scale.set(1.0, 1.05, 0.78); r.position.y = D.spine - 0.06; r.castShadow = true; torso.add(r);
    }
  }
  if (O?.skirt) {                                     // falda larga
    const sk = new THREE.Mesh(new THREE.CylinderGeometry(TW * 0.5, 0.31, D.hip - 0.06, 28, 1, true), cloth(O.skirt, { side: THREE.DoubleSide }));
    sk.scale.z = 0.8; sk.position.y = -(D.hip - 0.06) / 2 + 0.06; sk.castShadow = true; hips.add(sk);
    const sh = inkShell(sk.geometry, 1, 0.01); sh.scale.copy(sk.scale); sh.position.copy(sk.position); hips.add(sh);
  }

  // cabeza
  const headG = new THREE.Group(); headG.position.y = D.neck + HEAD.h / 2 - 0.02 + (O ? 0.03 : 0); neck.add(headG);
  const geo = new RoundedBoxGeometry(HEAD.w, HEAD.h, HEAD.d, 7, HEAD.r);
  faceUV(geo, HEAD.w, HEAD.h);
  const cv = document.createElement('canvas'); cv.width = FW; cv.height = FH;
  const cg = cv.getContext('2d');
  const ecv = document.createElement('canvas'); ecv.width = FW; ecv.height = FH;
  const eg = ecv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const etex = new THREE.CanvasTexture(ecv); etex.colorSpace = THREE.SRGBColorSpace;
  const headMat = gummy(0xffffff, { map: tex, emissive: 0xffffff, emissiveMap: etex, emissiveIntensity: 3.0 });
  const head = outlined(geo, headMat, 1.045); headG.add(head);
  let hatG = null;
  if (hat) { hatG = hatMesh(hat, hatColor); hatG.position.y = HEAD.h / 2 - 0.035; headG.add(hatG); }
  if (O?.braid) {                                     // trenza gris que cae por el hombro
    const bm = new THREE.MeshStandardMaterial({ color: O.braid, roughness: 0.8 });
    const bun = new THREE.Mesh(new THREE.SphereGeometry(0.075, 14, 10), bm); bun.position.set(0.17, 0.12, -0.17); headG.add(bun);
    for (let i = 0; i < 9; i++) { const k = new THREE.Mesh(new THREE.SphereGeometry(0.048 - i * 0.003, 12, 8), bm); k.scale.set(1, 1.35, 1);
      k.position.set(0.24 + Math.min(i, 3) * 0.012, -0.03 - i * 0.052, -0.12 + i * 0.036); k.rotation.z = (i % 2 ? 0.4 : -0.4); k.castShadow = true; headG.add(k); }
    const tie = new THREE.Mesh(new THREE.SphereGeometry(0.03, 10, 8), cloth(0xc83a3a)); tie.position.set(0.276, -0.47, 0.18); headG.add(tie);
  }
  // corbata / moño
  if (tie) {
    const tm = new THREE.MeshStandardMaterial({ color: tie, roughness: 0.6 });
    const t = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.16, 0.025), tm); t.position.set(0, -0.09, 0.035); t.castShadow = true; neck.add(t);
    const k = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.04, 0.03), tm); k.position.set(0, -0.005, 0.035); neck.add(k);
  }

  // brazos
  const handMat = gummy(hand);
  const sleeveM = O ? cloth(O.sleeve ?? O.jacket ?? O.shirt ?? 0xe8dcc0, O.jacket ? { roughness: 0.6 } : {}) : null;
  function arm(side) {
    const sh = new THREE.Group(); sh.position.set(side * (O ? TW / 2 - 0.02 : 0.025), O ? -0.07 : -0.02, 0); neck.add(sh);
    sh.rotation.order = 'ZXY';
    sh.add(O ? limb(D.upper, 0.046, sleeveM) : capsule(D.upper, D.limbR, ink));
    const el = new THREE.Group(); el.position.y = -D.upper; el.rotation.order = 'ZXY'; sh.add(el);
    el.add(O ? limb(D.fore, 0.041, sleeveM) : capsule(D.fore, D.limbR, ink));
    if (O?.buttons) for (let i = 0; i < 3; i++) stud(el, side * 0.03, -D.fore + 0.04 + i * 0.045, 0.02, 0.011);
    const h = outlined(new THREE.SphereGeometry(O ? 0.058 : 0.052, 20, 14), handMat, 1.12); h.position.y = -D.fore - 0.03; el.add(h);
    let fg = null;
    if (finger && side < 0) {                         // índice levantado (advertencia) + pulgar doblado: se lee como «no, no»
      fg = new THREE.Group(); fg.visible = false; el.add(fg);
      const ix = outlined(new THREE.CapsuleGeometry(0.014, 0.075, 4, 8), handMat, 1.25); ix.position.set(0.025, -D.fore - 0.115, 0.015); ix.rotation.z = -0.12; fg.add(ix);
      const th = outlined(new THREE.CapsuleGeometry(0.014, 0.035, 4, 8), handMat, 1.25); th.position.set(0.05, -D.fore - 0.03, 0.035); th.rotation.set(0.4, 0, 1.3); fg.add(th); }
    return { sh, el, hand: h, finger: fg };
  }
  const aL = arm(1), aR = arm(-1);
  // piernas
  const shoeMat = gummy(shoe, { roughness: 0.4 });
  const pantM = O ? cloth(O.pants ?? 0x4a4238) : null;
  function leg(side) {
    const hp = new THREE.Group(); hp.position.set(side * (O ? 0.08 : 0.055), 0, 0); hp.rotation.order = 'ZXY'; hips.add(hp);
    hp.add(O ? limb(D.thigh, 0.057, pantM) : capsule(D.thigh, D.limbR, ink));
    const kn = new THREE.Group(); kn.position.y = -D.thigh; hp.add(kn);
    kn.add(O ? limb(D.shin, 0.05, pantM) : capsule(D.shin, D.limbR, ink));
    if (O?.buttons) { for (let i = 0; i < 4; i++) stud(hp, side * 0.056, -0.06 - i * 0.09, 0, 0.012); for (let i = 0; i < 3; i++) stud(kn, side * 0.05, -0.05 - i * 0.09, 0, 0.012); }
    const ft = new THREE.Group(); ft.position.y = -D.shin; kn.add(ft);
    const sg = new THREE.CapsuleGeometry(0.05, 0.1, 4, 12); sg.rotateX(Math.PI / 2); sg.scale(O ? 1.25 : 1.05, 0.7, 1.1);
    const s = outlined(sg, shoeMat, 1.08); s.position.set(0, O ? -0.02 : 0.005, 0.045); ft.add(s);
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
    faceKey = key; drawFace(cg, color, F, eg); tex.needsUpdate = true; etex.needsUpdate = true;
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
  const tmpV = new THREE.Vector3();
  return { root, hips, torso, neck, head: headG, headMesh: head, headMat, hat: hatG, armL: aL, armR: aR, legL: lL, legR: lR, face, pose, F,
    headPos() { headG.getWorldPosition(headWorld); return headWorld; },
    handPos(side = -1) { return (side < 0 ? aR : aL).hand.getWorldPosition(tmpV).clone(); },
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

// ------------------------------------------------------------------ v2: más poses
// correr: zancada amplia, inclinado, brazos doblados
export function runPose(ph, k = 1) {
  const s = Math.sin(ph), c = Math.cos(ph);
  const kneeL = Math.max(0, Math.sin(ph + Math.PI * 0.5)) * 1.3 * k + 0.15;
  const kneeR = Math.max(0, Math.sin(ph + Math.PI * 1.5)) * 1.3 * k + 0.15;
  return { bob: (Math.abs(c) - 0.5) * 0.07 * k - 0.03, lean: 0.24 * k, side: s * 0.04 * k, turn: s * 0.14 * k,
    headX: -0.12 * k, headZ: -s * 0.04 * k,
    armL: [-s * 0.95 * k, 0.12, 1.3, 0], armR: [s * 0.95 * k, 0.12, 1.3, 0],
    legL: [s * 0.75 * k, 0.03, kneeL], legR: [-s * 0.75 * k, 0.03, kneeR] };
}
// montado a caballo (piernas abiertas a los lados del lomo)
export const ridePose = (t = 0) => ({ bob: 0, lean: 0.04 + Math.sin(t * 1.7) * 0.01, legL: [1.05, 0.62, 1.25], legR: [1.05, 0.62, 1.25],
  armL: [0.55, 0.12, 0.9, 0], armR: [0.55, 0.12, 0.9, 0] });
// ofrecer algo con una mano hacia adelante (side -1 derecha, 1 izquierda); k = cuánto estira
export function offerPose(side = -1, k = 1, inward = 0.1) {
  const a = [1.05 * k + 0.05, -inward * k, 0.45 - 0.25 * k, 0];
  return side < 0 ? { armR: a } : { armL: a };
}
// dedo levantado (advertencia), con meneo
export function fingerPose(t, k = 1, wag = 1) {
  return { armR: [0.55 * k, 0.35 * k, 2.15 * k, Math.sin(t * 8) * 0.25 * wag * k], headZ: -0.06 * k, headX: 0.05 * k };
}
// levantar la linterna para ver mejor
export const lanternUpPose = (k = 1) => ({ armR: [1.15 * k + 0.1, 0.25 * k, 0.9 * k, 0] });
// carcajada: cabeza hacia atrás, hombros que rebotan
export function laughPose(t, k = 1) {
  const b = Math.abs(Math.sin(t * 7.5));
  return { headX: -0.28 * k - b * 0.06 * k, lean: -0.1 * k, bob: b * 0.012 * k, side: Math.sin(t * 3) * 0.03 * k,
    armL: [0.25, 0.25 + b * 0.05, 0.9, 0], armR: [0.25, 0.25 + b * 0.05, 0.9, 0] };
}

// ------------------------------------------------------------------ v2: caballo negro de gomita (ojos rojos)
export function caballo({ color = 0x24102e, eye = 0xff2010 } = {}) {
  const root = new THREE.Group();
  const m = gummy(color, { roughness: 0.4, clearcoat: 0.55, emissiveIntensity: 0.14, sheen: 0.9 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x0c0612, roughness: 0.6 });
  const part = (geo, mat = m, out = true) => { const g = new THREE.Group(); const x = new THREE.Mesh(geo, mat); x.castShadow = x.receiveShadow = true; g.add(x); if (out) g.add(inkShell(geo, 1, 0.016)); return g; };
  const between = (obj, a, b) => { const d = new THREE.Vector3().subVectors(b, a); obj.position.copy(a).addScaledVector(d, 0.5); obj.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); };
  const body = part(new THREE.CapsuleGeometry(0.31, 0.78, 6, 16)); body.rotation.x = Math.PI / 2; body.position.set(0, 1.06, 0); root.add(body);
  // cuello y cabeza (pivote en la cruz para mover la cabeza)
  const neckP = new THREE.Group(); neckP.position.set(0, 1.2, 0.5); root.add(neckP);
  const neckM = part(new THREE.CapsuleGeometry(0.15, 0.42, 6, 12)); between(neckM, new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 0.55, 0.3)); neckP.add(neckM);
  const headP = new THREE.Group(); headP.position.set(0, 0.62, 0.36); neckP.add(headP);
  const hg = new RoundedBoxGeometry(0.25, 0.27, 0.58, 5, 0.11);
  { const p = hg.attributes.position; for (let i = 0; i < p.count; i++) { const z = p.getZ(i); const k = 1 - Math.max(0, z) * 0.3; p.setX(i, p.getX(i) * k); } hg.computeVertexNormals(); }
  const head = part(hg); head.position.set(0, -0.1, 0.2); head.rotation.x = 0.55; headP.add(head);
  for (const s of [-1, 1]) {
    const ear = part(new THREE.ConeGeometry(0.045, 0.15, 8)); ear.position.set(s * 0.08, 0.1, -0.04); ear.rotation.set(-0.2, 0, s * -0.25); headP.add(ear);
    const e = new THREE.Mesh(new THREE.SphereGeometry(0.042, 14, 10), new THREE.MeshStandardMaterial({ color: 0x200000, emissive: eye, emissiveIntensity: 4 }));
    e.position.set(s * 0.118, -0.02, 0.07); e.scale.set(0.55, 1, 1.25); headP.add(e); e.name = 'eye';
    const nos = new THREE.Mesh(new THREE.SphereGeometry(0.02, 8, 6), dark); nos.position.set(s * 0.055, -0.33, 0.4); headP.add(nos);
  }
  for (let i = 0; i < 9; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), dark); c.scale.set(0.55, 1.1, 0.9);
    c.position.set(0, 0.1 + i * 0.062, -0.08 + i * 0.038); neckP.add(c); }
  const legs = [];
  for (const [x, z] of [[-0.16, 0.42], [0.16, 0.42], [-0.16, -0.45], [0.16, -0.45]]) {
    const hp = new THREE.Group(); hp.position.set(x, 0.98, z); root.add(hp);
    const up = part(new THREE.CapsuleGeometry(0.085, 0.36, 4, 10)); up.position.y = -0.2; hp.add(up);
    const kn = new THREE.Group(); kn.position.y = -0.44; hp.add(kn);
    const lo = part(new THREE.CapsuleGeometry(0.055, 0.34, 4, 10)); lo.position.y = -0.2; kn.add(lo);
    const hoof = part(new THREE.CylinderGeometry(0.07, 0.085, 0.08, 12), dark); hoof.position.y = -0.5; kn.add(hoof);
    legs.push({ hp, kn });
  }
  const tailP = new THREE.Group(); tailP.position.set(0, 1.2, -0.7); root.add(tailP);
  let prev = tailP; const tail = [];
  for (let i = 0; i < 6; i++) { const seg = new THREE.Group(); seg.position.y = i ? -0.11 : 0; prev.add(seg);
    const c = new THREE.Mesh(new THREE.CapsuleGeometry(0.065 - i * 0.006, 0.08, 4, 8), dark); c.position.y = -0.05; c.castShadow = true; seg.add(c);
    tail.push(seg); prev = seg; }
  // silla charra con plata
  const silverM = new THREE.MeshStandardMaterial({ color: 0xe8e8f0, metalness: 1, roughness: 0.2, envMapIntensity: 1.5, emissive: 0x303040, emissiveIntensity: 0.4 });
  const saddleM = new THREE.MeshStandardMaterial({ color: 0x2a1810, roughness: 0.55 });
  const seat = part(new RoundedBoxGeometry(0.46, 0.08, 0.5, 3, 0.03), saddleM); seat.position.set(0, 1.39, -0.02); root.add(seat);
  for (const s of [-1, 1]) { const flap = new THREE.Mesh(new RoundedBoxGeometry(0.03, 0.34, 0.4, 2, 0.012), saddleM); flap.position.set(s * 0.32, 1.2, -0.02); flap.rotation.z = s * 0.12; root.add(flap);
    for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.017, 8, 6), silverM); b.position.set(s * 0.34, 1.3 - i * 0.1, -0.12 + i * 0.1); root.add(b); } }
  const horn = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.03, 0.14, 12), saddleM); horn.position.set(0, 1.48, 0.2); root.add(horn);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.065, 0.02, 14), silverM); cap.position.set(0, 1.56, 0.2); root.add(cap);
  root.traverse(o => { if (o.isMesh && o.material.side !== THREE.BackSide) o.castShadow = true; });
  const eyes = []; root.traverse(o => { if (o.name === 'eye') eyes.push(o); });
  return { root, neck: neckP, head: headP, tail, legs, eyes, seatY: 1.43,
    anim(t, { headUp = 0, turn = 0, eyes: ek = 1 } = {}) {
      neckP.rotation.set(-0.02 - headUp * 0.3 + Math.sin(t * 0.9) * 0.03, turn, 0);
      headP.rotation.set(Math.sin(t * 1.3 + 1) * 0.04 + headUp * 0.15, 0, Math.sin(t * 0.7) * 0.04);
      tailP.rotation.set(-0.35 + Math.sin(t * 1.1) * 0.06, Math.sin(t * 1.7) * 0.3, 0);
      tail.forEach((s, i) => { s.rotation.z = Math.sin(t * 1.7 - i * 0.6) * 0.12; });
      for (const e of eyes) { e.material.emissiveIntensity = 4 * ek; e.material.color.setHex(ek > 0.05 ? 0x200000 : 0x08040c); }
    } };
}

// ------------------------------------------------------------------ v2: utilería
// bolsa de cuero con monedas de oro; setOpen(k) abre la boca y enciende el brillo dorado
export function bolsaOro() {
  const root = new THREE.Group();
  const lm = new THREE.MeshStandardMaterial({ color: 0x5e3a1e, roughness: 0.8 });
  const prof = [[0.005, 0], [0.07, 0.008], [0.115, 0.04], [0.135, 0.09], [0.128, 0.14], [0.1, 0.19], [0.06, 0.225], [0.042, 0.24], [0.05, 0.255], [0.075, 0.28], [0.085, 0.3]];
  const pts = prof.map(([r, y]) => new THREE.Vector2(r, y));
  const lg = new THREE.LatheGeometry(pts, 32);
  { const p = lg.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.atan2(z, x);
      const k = 1 + 0.07 * Math.sin(a * 9 + y * 20) * Math.min(1, y / 0.12) + (y > 0.22 ? 0.18 * Math.sin(a * 11) : 0) + 0.06 * Math.sin(a * 2);
      p.setX(i, x * k); p.setZ(i, z * k * 0.92); }
    lg.computeVertexNormals(); }
  const body = new THREE.Mesh(lg, lm); body.castShadow = true; root.add(body);
  root.add(inkShell(body.geometry, 1, 0.01));
  const cord = new THREE.Mesh(new THREE.TorusGeometry(0.055, 0.009, 6, 20), new THREE.MeshStandardMaterial({ color: 0xc89a40, roughness: 0.5 })); cord.rotation.x = Math.PI / 2; cord.position.y = 0.242; root.add(cord);
  const gold = new THREE.MeshStandardMaterial({ color: 0xffc030, metalness: 1, roughness: 0.25, emissive: 0xffa010, emissiveIntensity: 0 });
  const coins = new THREE.Group(); coins.position.y = 0.255; root.add(coins);
  for (let i = 0; i < 16; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.006, 16), gold);
    const a = i * 2.4, r = Math.sqrt(i / 16) * 0.07; c.position.set(Math.cos(a) * r, 0.01 + (1 - r / 0.07) * 0.03 + (i % 3) * 0.006, Math.sin(a) * r); c.rotation.set(0.4 * Math.sin(i), 0, 0.4 * Math.cos(i * 1.7)); coins.add(c); }
  const glowT = (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 128; const c = cv.getContext('2d');
    const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,220,120,1)'); g.addColorStop(0.3, 'rgba(255,170,40,0.45)'); g.addColorStop(1, 'rgba(255,140,0,0)');
    c.fillStyle = g; c.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowT, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 }));
  glow.scale.setScalar(0.5); glow.position.y = 0.3; root.add(glow);
  const light = new THREE.PointLight(0xffb030, 0, 2.5, 1.8); light.position.y = 0.42; root.add(light);
  root.scale.setScalar(0.8);
  function setOpen(k, t = 0) {
    coins.visible = k > 0.02; cord.position.y = 0.242 + k * 0.02; cord.scale.setScalar(1 + k * 0.5);
    gold.emissiveIntensity = 1.1 * k; glow.material.opacity = 0.9 * k * (0.9 + 0.1 * Math.sin(t * 9)); light.intensity = 0.9 * k * (0.92 + 0.08 * Math.sin(t * 11));
    coins.rotation.y = t * 0.3;
  }
  setOpen(0);
  return { root, setOpen, light };
}
// farol de mano (linterna de petróleo) con luz cálida
export function farol() {
  const root = new THREE.Group();
  const metal = new THREE.MeshStandardMaterial({ color: 0x3a2e24, metalness: 0.6, roughness: 0.45 });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.075, 0.05, 16), metal); base.position.y = -0.22; root.add(base);
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.06, 0.15, 16), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffb050, emissiveIntensity: 2.2, transparent: true, opacity: 0.85 }));
  glass.position.y = -0.12; root.add(glass);
  const top = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.07, 16), metal); top.position.y = -0.01; root.add(top);
  for (let i = 0; i < 4; i++) { const r = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.16, 4), metal); const a = i * Math.PI / 2; r.position.set(Math.cos(a) * 0.062, -0.12, Math.sin(a) * 0.062); root.add(r); }
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.005, 4, 16, Math.PI), metal); handle.position.y = 0.0; root.add(handle);
  const light = new THREE.PointLight(0xffa040, 2.6, 7, 1.5); light.position.y = -0.12; root.add(light);
  root.traverse(o => { if (o.isMesh) o.castShadow = false; });
  return { root, light, glass };
}
// coloca un objeto en la mano (posición del mundo) sin heredar la rotación del antebrazo
export function holdAt(obj, g, side = -1, off = [0, 0, 0]) {
  const p = g.handPos(side);
  obj.position.set(p.x + off[0], p.y + off[1], p.z + off[2]);
}
