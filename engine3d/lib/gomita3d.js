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
// caras a medida de un video: FACES.nombre = (g, e, f, color, w, h) => {...}; se activan con face({ custom: 'nombre' })
export const FACES = {};
function drawFace(g, color, f, e) {
  color = f.skin ?? color;
  if (f.custom && FACES[f.custom]) { FACES[f.custom](g, e, f, color, FW, FH); return; }
  g.fillStyle = hex(color); g.fillRect(0, 0, FW, FH);
  // mapa de emisión: brillo interno tenue del color + pupilas que brillan (ojos rojos)
  e.fillStyle = '#000'; e.fillRect(0, 0, FW, FH);
  if (f.blush) for (const s of [-1, 1]) { const bg = g.createRadialGradient(FW / 2 + s * 150, FH * 0.63, 4, FW / 2 + s * 150, FH * 0.63, 52);
    bg.addColorStop(0, `rgba(255,90,130,${0.45 * f.blush})`); bg.addColorStop(1, 'rgba(255,90,130,0)'); g.fillStyle = bg; g.fillRect(0, 0, FW, FH); }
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
  if (f.hollow) for (const s of [-1, 1]) {            // ojeras hundidas alrededor de los ojos huecos
    const x = cx + s * dx, hg = g.createRadialGradient(x, ey, 30, x, ey, 118);
    hg.addColorStop(0, 'rgba(10,6,24,0.75)'); hg.addColorStop(1, 'rgba(10,6,24,0)'); g.fillStyle = hg; g.fillRect(x - 130, ey - 130, 260, 260); }
  for (const s of [-1, 1]) {
    const x = cx + s * dx, sy = ry * (1 - blink * 0.94) * (f.eyeK || 1);
    if (f.hollow) {                                   // ojos completamente negros y huecos con un brillo blanco pequeño
      const hx = rx * 0.95, hy = ry * 1.02, ey0 = ey - 14;
      g.save(); g.beginPath(); g.ellipse(x, ey0, hx, hy, s * 0.12, 0, Math.PI * 2);
      const eg = g.createRadialGradient(x, ey0 + 4, 4, x, ey0, hy); eg.addColorStop(0, '#000000'); eg.addColorStop(1, '#0c0818');
      g.fillStyle = eg; g.fill(); g.stroke(); g.restore();
      g.beginPath(); g.ellipse(x + s * 14 - 8, ey0 - 22, 9, 11, 0, 0, Math.PI * 2); g.fillStyle = '#ffffff'; g.fill();
      e.beginPath(); e.ellipse(x, ey0, hx, hy, 0, 0, Math.PI * 2); e.fillStyle = '#000'; e.fill();
      e.beginPath(); e.ellipse(x + s * 14 - 8, ey0 - 22, 9, 11, 0, 0, Math.PI * 2); e.fillStyle = '#ffffff'; e.fill();
      if (f.brow) { const by = ey - ry - 34, tilt = f.brow === 'sad' || f.brow === 'worried' ? -0.45 : 0.3;
        g.lineWidth = 15; g.beginPath(); g.moveTo(x - s * 30, by + tilt * 26); g.lineTo(x + s * 40, by - tilt * 18); g.stroke(); }
      continue;
    }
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
    if (f.lashes && blink < 0.6) { g.lineWidth = 8;
      for (let k = 0; k < 3; k++) { const a = -Math.PI / 2 + s * (0.55 + k * 0.32), x0 = x + Math.cos(a) * rx * 0.98, y0 = ey + Math.sin(a) * sy * 0.98;
        g.beginPath(); g.moveTo(x0, y0); g.lineTo(x0 + Math.cos(a) * 22 + s * 6, y0 + Math.sin(a) * 22 - 4); g.stroke(); }
      g.lineWidth = f.eyeLine || 13; }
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
  if (f.age) {                                       // arrugas y ojeras (hombre mayor, cansado)
    const a = f.age; g.save(); g.lineWidth = 6; g.strokeStyle = `rgba(60,30,20,${0.35 + 0.4 * a})`;
    for (const s of [-1, 1]) { const x = cx + s * dx;
      g.beginPath(); g.arc(x, ey + ry * 0.55, rx * 0.8, 0.2 * Math.PI, 0.8 * Math.PI); g.stroke();                  // bolsas bajo los ojos
      if (a > 0.4) { g.beginPath(); g.arc(x, ey + ry * 0.75, rx * 0.7, 0.28 * Math.PI, 0.72 * Math.PI); g.stroke(); }
      for (let k = -1; k <= 1; k++) { g.beginPath(); g.moveTo(x + s * (rx + 14), ey + k * 16); g.lineTo(x + s * (rx + 34), ey + k * 24); g.stroke(); } }  // patas de gallo
    for (let k = 0; k < 1 + Math.round(a * 2); k++) { const y = ey - ry - 58 - k * 16; g.beginPath(); g.moveTo(cx - 70, y); g.quadraticCurveTo(cx, y - 8, cx + 70, y); g.stroke(); }
    for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx + s * 70, FH * 0.6); g.quadraticCurveTo(cx + s * 86, FH * 0.7, cx + s * 74, FH * 0.8); g.stroke(); }  // surcos nasogenianos
    g.restore(); }
  // boca
  const my = FH * 0.76, m = f.mouth || 'smile';
  g.lineWidth = 11; g.strokeStyle = INKC;
  if (f.mustache) {
    g.fillStyle = f.mustacheCol || '#3a2416';
    if (f.mustacheBig) {                              // bigote grande y caído (hombre mayor)
      for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx, my - 52); g.bezierCurveTo(cx + s * 40, my - 66, cx + s * 78, my - 50, cx + s * 84, my - 6);
        g.bezierCurveTo(cx + s * 70, my - 22, cx + s * 40, my - 28, cx, my - 26); g.closePath(); g.fill(); g.stroke();
        g.save(); g.lineWidth = 3; g.strokeStyle = 'rgba(120,110,100,0.5)';
        for (let k = 0; k < 5; k++) { g.beginPath(); g.moveTo(cx + s * (10 + k * 12), my - 50 + k * 2); g.lineTo(cx + s * (18 + k * 13), my - 30 + k * 3); g.stroke(); }
        g.restore(); }
    } else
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
  else if (m === 'scream') {                         // grito: boca muy abierta y alargada hacia abajo
    const o = f.open ?? 1, hw = 40 + o * 16, top = my - 92, bot = Math.min(FH - 14, my + 10 + o * 62);
    const path = () => { g.beginPath(); g.moveTo(cx, top); g.bezierCurveTo(cx + hw * 1.25, top + 6, cx + hw * 0.95, bot, cx, bot);
      g.bezierCurveTo(cx - hw * 0.95, bot, cx - hw * 1.25, top + 6, cx, top); g.closePath(); };
    path(); const mg = g.createLinearGradient(0, top, 0, bot); mg.addColorStop(0, '#000000'); mg.addColorStop(1, '#1a0814');
    g.fillStyle = mg; g.fill(); g.lineWidth = 13; g.stroke(); }
  else if (m === 'cry') {                            // llanto: boca abierta hacia abajo
    const o = f.open ?? 0.7;
    g.moveTo(cx - 52, my + 14); g.quadraticCurveTo(cx, my - 36 - o * 10, cx + 52, my + 14); g.quadraticCurveTo(cx, my + 20 + o * 34, cx - 52, my + 14);
    g.fillStyle = '#4a1020'; g.fill(); g.stroke(); g.beginPath(); g.ellipse(cx, my + 14 + o * 8, 20, 8, 0, 0, Math.PI * 2); g.fillStyle = '#e8506a'; g.fill(); }
  if (f.tears) {                                     // lágrimas (negras en la Llorona, transparentes en vida)
    const k = f.tears.k ?? 1, black = f.tears.col === 'black';
    for (const s of [-1, 1]) for (const off of [-14, 16]) {
      const x0 = cx + s * dx + off * s * 0.6, y0 = ey + ry * (f.hollow ? 0.8 : 0.9), L = (off < 0 ? 170 : 120) * k;
      if (L < 4) continue;
      g.save(); g.beginPath(); g.moveTo(x0 - 7, y0);
      g.bezierCurveTo(x0 - 9, y0 + L * 0.4, x0 + 6, y0 + L * 0.7, x0 - 3, y0 + L);
      g.lineTo(x0 + 6, y0 + L); g.bezierCurveTo(x0 + 12, y0 + L * 0.7, x0 - 2, y0 + L * 0.4, x0 + 7, y0); g.closePath();
      g.fillStyle = black ? '#05030a' : 'rgba(170,220,255,0.9)'; g.fill();
      g.beginPath(); g.ellipse(x0 + 1, y0 + L + 4, black ? 11 : 9, black ? 14 : 12, 0, 0, Math.PI * 2); g.fill();
      if (!black) { g.strokeStyle = 'rgba(255,255,255,0.8)'; g.lineWidth = 3; g.beginPath(); g.moveTo(x0 - 1, y0 + 8); g.lineTo(x0 - 2, y0 + L * 0.8); g.stroke(); }
      else { e.fillStyle = '#000'; e.fillRect(x0 - 9, y0, 20, L + 18); }
      g.restore(); }
    g.strokeStyle = INKC; }
  if (f.hairCover) {                                  // mechones de cabello que tapan parte de la cara (afilados, con brillo)
    const hc = f.hairCol || '#08070e', k = f.hairCover;
    const strand = (x0, w, L, bend, ctx, col) => { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(x0 - w / 2, -12);
      ctx.bezierCurveTo(x0 - w / 2 + bend, L * 0.35, x0 - w * 0.3 - bend * 0.5, L * 0.7, x0 + bend * 0.3, L);
      ctx.bezierCurveTo(x0 + w * 0.3 - bend * 0.5, L * 0.7, x0 + w / 2 + bend, L * 0.35, x0 + w / 2, -12); ctx.closePath(); ctx.fill(); };
    for (let i = 0; i < 16; i++) { const x0 = FW * (0.0 + i * 0.026), w = 30 + (i % 4) * 7, L = FH * (0.4 + 0.52 * k) * (0.82 + 0.18 * Math.sin(i * 2.3)), bend = 18 + (i % 3) * 10;
      strand(x0, w, L, bend, g, hc); strand(x0, w, L, bend, e, '#000'); }
    for (let i = 0; i < 6; i++) { const x0 = FW * (0.9 + i * 0.022), L = FH * (0.42 + 0.3 * k) * (0.85 + 0.15 * Math.sin(i * 1.7));
      strand(x0, 30, L, -14, g, hc); strand(x0, 30, L, -14, e, '#000'); }
    g.lineCap = 'round'; g.lineWidth = 3; g.strokeStyle = 'rgba(150,160,210,0.4)';
    for (let i = 0; i < 9; i++) { const x0 = FW * (0.02 + i * 0.045); g.beginPath(); g.moveTo(x0, 4); g.bezierCurveTo(x0 + 22, FH * 0.2, x0 - 8, FH * 0.38, x0 + 12, FH * (0.3 + 0.35 * k)); g.stroke(); }
    g.strokeStyle = INKC; }
  // sombra del ala del sombrero sobre la parte de arriba de la cara
  if (f.shade) { const sg = g.createLinearGradient(0, 0, 0, FH * 0.62); sg.addColorStop(0, `rgba(8,2,14,${0.85 * f.shade})`); sg.addColorStop(1, 'rgba(8,2,14,0)');
    g.fillStyle = sg; g.fillRect(0, 0, FW, FH); }
  if (f.blackout) { g.fillStyle = '#000'; g.fillRect(0, 0, FW, FH); }
  else { e.save(); e.globalCompositeOperation = 'lighter'; e.globalAlpha = f.emis ?? 0.05; e.drawImage(g.canvas, 0, 0); e.restore(); }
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
  } else if (kind === 'bombin') {                  // sombrero elegante de época (bombín de fieltro con cinta)
    const m = M(col ?? 0x2a2018, { roughness: 0.5 }), band = M(0x120c08, { roughness: 0.4 });
    const crown = add(new THREE.SphereGeometry(0.215, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), m, 0.04); crown.scale.set(1, 1.15, 0.92);
    add(new THREE.CylinderGeometry(0.217, 0.217, 0.05, 32), m, 0.02).scale.set(1, 1, 0.92);
    add(new THREE.CylinderGeometry(0.221, 0.221, 0.045, 32), band, 0.045).scale.set(1, 1, 0.93);
    const brim = add(new THREE.CylinderGeometry(0.32, 0.32, 0.018, 48, 2), m, 0.0); brim.scale.set(1, 1, 0.9);
    const p = brim.geometry.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), r = Math.hypot(x, z), a = Math.atan2(z, x);
      p.setY(i, p.getY(i) + Math.max(0, r - 0.24) * (0.55 * Math.abs(Math.cos(a)) - 0.12)); }
    brim.geometry.computeVertexNormals();
    const roll = add(new THREE.TorusGeometry(0.32, 0.014, 6, 48), m, 0.0); roll.rotation.x = Math.PI / 2; roll.scale.set(1, 0.9, 1);
    { const q = roll.geometry.attributes.position; for (let i = 0; i < q.count; i++) { const x = q.getX(i), y = q.getY(i), r = Math.hypot(x, y), a = Math.atan2(y, x);
      q.setZ(i, q.getZ(i) - Math.max(0, r - 0.24) * (0.55 * Math.abs(Math.cos(a)) - 0.12)); } roll.geometry.computeVertexNormals(); }
  } else if (kind === 'penacho') {                 // tocado mexica: banda con disco de oro y abanico de plumas
    const bandM = M(col ?? 0xc8302a, { roughness: 0.6 }), gold = new THREE.MeshStandardMaterial({ color: 0xffc040, metalness: 1, roughness: 0.3, emissive: 0x402000, emissiveIntensity: 0.4 });
    const b = add(new THREE.CylinderGeometry(0.265, 0.265, 0.07, 36, 1, true), bandM, -0.06); b.scale.set(1, 1, 0.86); b.material.side = THREE.DoubleSide;
    const disc = add(new THREE.CylinderGeometry(0.05, 0.05, 0.015, 20), gold, -0.06); disc.rotation.x = Math.PI / 2; disc.position.z = 0.235;
    const cols = [0x1f8a4a, 0x2aa85a, 0x1a6ab8, 0x1f8a4a, 0xe8c040, 0x1f8a4a, 0x2aa85a, 0x1a6ab8, 0x1f8a4a];
    cols.forEach((c, i) => { const a = (i - 4) * 0.2, L = 0.42 - Math.abs(i - 4) * 0.035;
      const fg = new THREE.Group(); fg.position.set(Math.sin(a) * 0.12, -0.02, -0.12); fg.rotation.set(-0.35, 0, -a * 1.6); g.add(fg);
      const f = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 10), M(c, { roughness: 0.5 })); f.scale.set(0.9, L / 0.1, 0.22); f.position.y = L / 2; f.castShadow = true; fg.add(f);
      const tip = new THREE.Mesh(new THREE.SphereGeometry(0.03, 10, 8), M(0x123a8a)); tip.scale.set(1, 1.6, 0.3); tip.position.y = L * 0.92; fg.add(tip); });
  } else if (kind === 'banda') {                   // banda sencilla de algodón (macehual)
    const b = add(new THREE.CylinderGeometry(0.262, 0.262, 0.055, 36, 1, true), M(col ?? 0xe8e0cc, { roughness: 0.9, side: THREE.DoubleSide }), -0.06); b.scale.set(1, 1, 0.86);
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
// contorno negro que sigue a una geometría animada (empuja los vértices por la normal en el shader)
function inkMatDyn(grow = 0.012) {
  const m = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });
  m.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = position + normal * ${grow.toFixed(4)};`); };
  return m;
}
// malla con vértices animables: guarda la posición base
function animMesh(geo, mat, outline = 0.012) {
  const base = geo.attributes.position.array.slice();
  const g = new THREE.Group(); const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; g.add(m);
  if (outline) { const sh = new THREE.Mesh(geo, inkMatDyn(outline)); g.add(sh); g.shell = sh; }
  g.mesh = m; g.base = base; return g;
}
// cabello largo y lacio (casquete + cortina por la espalda + mechones que enmarcan la cara), o chongo / coletas
function makeHair({ color = 0x0c0a12, len = 0.8, style = 'long', front = true } = {}, headG) {
  const hm = new THREE.MeshPhysicalMaterial({ color, roughness: 0.42, metalness: 0, clearcoat: 0.3, clearcoatRoughness: 0.4, sheen: 1, sheenColor: new THREE.Color(0x5a6090), sheenRoughness: 0.35, side: THREE.DoubleSide });
  const grp = new THREE.Group(); headG.add(grp);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.3, 36, 18, 0, Math.PI * 2, 0, 1.05), hm);
  cap.scale.set(0.9, 0.8, 0.82); cap.position.set(0, 0.06, -0.035); cap.rotation.x = -0.62; cap.castShadow = true; grp.add(cap);
  { const sh = inkShell(cap.geometry, 1, 0.012); sh.scale.copy(cap.scale); sh.position.copy(cap.position); sh.rotation.copy(cap.rotation); grp.add(sh); }
  const parts = [];
  if (style === 'long') {
    const cg = new THREE.CylinderGeometry(0.268, 0.36, len, 44, 14, true, Math.PI / 2 - 0.62, Math.PI + 1.24);
    cg.translate(0, -len / 2 + 0.16, 0);
    const c = animMesh(cg, hm, 0.012); c.scale.set(1, 1, 0.86); c.position.z = -0.01; grp.add(c); parts.push({ o: c, top: 0.16, len });
    if (front) for (const s of [-1, 1]) {                // mechones al frente, a los lados de la cara
      const L = len * 0.62, fg = new THREE.CylinderGeometry(0.05, 0.075, L, 14, 8, false); fg.translate(0, -L / 2 + 0.12, 0);
      const f = animMesh(fg, hm, 0.01); f.position.set(s * 0.245, 0, 0.07); f.scale.z = 0.75; grp.add(f); parts.push({ o: f, top: 0.12, len: L });
    }
  } else if (style === 'bun') {
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.11, 18, 14), hm); b.position.set(0, 0.2, -0.2); b.castShadow = true; grp.add(b);
    { const sh = inkShell(b.geometry, 1, 0.01); sh.position.copy(b.position); grp.add(sh); }
    const r = new THREE.Mesh(new THREE.TorusGeometry(0.08, 0.02, 8, 20), new THREE.MeshStandardMaterial({ color: 0xc8a040, metalness: 0.8, roughness: 0.3 })); r.position.set(0, 0.17, -0.15); r.rotation.x = 0.9; grp.add(r);
  } else if (style === 'pigtails') {
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const k = new THREE.Mesh(new THREE.SphereGeometry(0.055 - i * 0.006, 12, 8), hm); k.scale.set(1, 1.3, 1);
      k.position.set(s * (0.27 + i * 0.01), 0.02 - i * 0.07, -0.05); k.castShadow = true; grp.add(k); }
  }
  function flow(t, amp = 1) {
    for (const { o, top, len: L } of parts) { const p = o.mesh.geometry.attributes.position, b = o.base;
      for (let i = 0; i < p.count; i++) { const x = b[i * 3], y = b[i * 3 + 1], z = b[i * 3 + 2], v = Math.max(0, (top - y) / L), a = Math.atan2(x, z);
        const w = amp * v * v * 0.07;
        p.setXYZ(i, x + Math.sin(t * 1.7 + y * 5 + a * 2) * w, y + Math.sin(t * 1.3 + a * 3) * w * 0.3, z - v * v * amp * 0.06 + Math.cos(t * 1.4 + y * 4) * w); }
      p.needsUpdate = true; o.mesh.geometry.computeVertexNormals(); }
  }
  return { group: grp, flow, mat: hm };
}
// vestido largo que ondea (fantasma: translúcido, más largo, bastilla irregular)
function makeDress({ color = 0xf0f4ff, len = 0.82, flare = 0.34, ghost = false } = {}, TW, hips, D) {
  const mat = new THREE.MeshPhysicalMaterial({ color, roughness: 0.75, sheen: 1, sheenColor: new THREE.Color(color).multiplyScalar(1.2), sheenRoughness: 0.6,
    side: THREE.DoubleSide, emissive: color, emissiveIntensity: 0.02 });
  const geo = new THREE.CylinderGeometry(TW * 0.5, flare, len, 56, 16, true); geo.translate(0, -len / 2 + 0.07, 0);
  const d = animMesh(geo, mat, 0.012); d.scale.z = 0.82; hips.add(d);
  const top = 0.07;
  function flow(t, amp = 1) {
    const p = d.mesh.geometry.attributes.position, b = d.base;
    for (let i = 0; i < p.count; i++) { const x = b[i * 3], y = b[i * 3 + 1], z = b[i * 3 + 2], v = Math.max(0, (top - y) / len), a = Math.atan2(x, z);
      const w = amp * v * v;
      const r = 1 + w * (0.1 * Math.sin(a * 5 + t * 2.2) + 0.06 * Math.sin(a * 9 - t * 3.1));
      const hem = ghost ? w * 0.09 * Math.sin(a * 7 + t * 2.5) : 0;
      p.setXYZ(i, x * r + Math.sin(t * 1.3 + y * 3) * w * 0.05, y + hem, z * r - w * 0.12 + Math.cos(t * 1.1 + a) * w * 0.04); }
    p.needsUpdate = true; d.mesh.geometry.computeVertexNormals();
  }
  function ghostK(k) { mat.transparent = k > 0.01; mat.opacity = 1 - 0.22 * k; mat.emissiveIntensity = 0.02 + 0.3 * k; d.shell.visible = k < 0.5; }
  flow(0, ghost ? 1 : 0.3);
  return { obj: d, mat, flow, ghost: ghostK };
}
function patternTex(w, h, draw) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

// v3 (La Llorona): hair = { color, len, style: 'long'|'bun'|'pigtails'|'short' }, dress = { color, len, flare, ghost },
//   noLegs (fantasma: el vestido cubre todo y no toca el suelo), outfit.bare (torso y brazos de gomita), outfit.cape (tilma),
//   outfit.loin (máxtlatl), outfit.earplugs, outfit.collar (cuello bordado), outfit.necklace, outfit.apron.
export function gomita({ color = 0xff6a50, shoe, hand, hat = null, hatColor, mustache = false, tie = null, scale = 1, outfit = null, finger = false,
  hair = null, dress = null, noLegs = false, dim = null } = {}) {
  shoe = shoe ?? shade(color, 0.45).getHex();
  hand = hand ?? color;
  const D = dim ? { ...DIM, ...dim } : DIM, O = outfit;   // dim: proporciones propias (p. ej. un espanto de piernas larguísimas)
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
    const tm = O.bare ? gummy(color) : cloth(O.jacket ?? O.shirt ?? 0xe8dcc0, O.jacket ? { roughness: 0.6 } : {});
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
  let dressObj = null;
  if (dress) dressObj = makeDress(dress, TW, hips, D);
  if (O?.collar) {                                    // cuello bordado de blusa de pueblo (flores de colores)
    const ct = patternTex(256, 64, (g, w, h) => { g.fillStyle = '#f4ecdc'; g.fillRect(0, 0, w, h);
      const cs = ['#d83a4a', '#2a8a5a', '#e8a030', '#3a5ac8', '#c83a9a'];
      for (let i = 0; i < 16; i++) { const x = 8 + i * 16, y = h * 0.5; g.fillStyle = cs[i % 5];
        for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI * 2; g.beginPath(); g.arc(x + Math.cos(a) * 4, y + Math.sin(a) * 4, 3.4, 0, 7); g.fill(); }
        g.fillStyle = '#f8e070'; g.beginPath(); g.arc(x, y, 2.4, 0, 7); g.fill(); } });
    const cg2 = new THREE.CylinderGeometry(0.12, TW * 0.5 + 0.015, 0.09, 28, 1, true);
    const c = new THREE.Mesh(cg2, cloth(0xffffff, { map: ct, side: THREE.DoubleSide })); c.scale.z = 0.66; c.position.y = D.spine - 0.03; torso.add(c);
  }
  if (O?.necklace) {                                  // collar de perlas
    const pm = new THREE.MeshStandardMaterial({ color: O.necklace === true ? 0xf8f4ec : O.necklace, roughness: 0.2, metalness: 0.1, emissive: 0x302820, emissiveIntensity: 0.3 });
    for (let i = 0; i < 15; i++) { const a = Math.PI * (0.15 + i / 14 * 0.7); const b = new THREE.Mesh(new THREE.SphereGeometry(0.013, 8, 6), pm);
      b.position.set(Math.cos(a) * 0.1, D.spine - 0.03 - Math.sin(a) * 0.06, 0.07 + Math.sin(a) * 0.04); torso.add(b); }
  }
  if (O?.apron) {                                     // delantal
    const ap = new THREE.Mesh(new THREE.PlaneGeometry(0.24, 0.42), cloth(O.apron, { side: THREE.DoubleSide })); ap.position.set(0, -0.2, 0.135); ap.rotation.x = -0.12; hips.add(ap);
  }
  if (O?.loin) {                                      // máxtlatl: cinturón y paños al frente y atrás
    const lm = cloth(O.loin, { side: THREE.DoubleSide });
    const bt = new THREE.Mesh(new THREE.CylinderGeometry(0.155, 0.16, 0.07, 24), lm); bt.scale.z = 0.72; bt.position.y = 0.0; hips.add(bt);
    for (const z of [1, -1]) { const f = new THREE.Mesh(new THREE.PlaneGeometry(0.14, 0.3), lm); f.position.set(0, -0.16, z * 0.12); f.rotation.x = z * -0.08; hips.add(f);
      const br = new THREE.Mesh(new THREE.PlaneGeometry(0.14, 0.04), cloth(O.loinTrim ?? 0xc8302a, { side: THREE.DoubleSide })); br.position.set(0, -0.29, z * 0.125); br.rotation.x = z * -0.08; hips.add(br); }
  }
  if (O?.cape) {                                      // tilma: manta anudada en el hombro, cae por la espalda
    const ct = patternTex(256, 256, (g, w, h) => { g.fillStyle = hex(O.cape); g.fillRect(0, 0, w, h);
      g.fillStyle = hex(O.capeTrim ?? 0x1a1a1a); g.fillRect(0, h - 26, w, 26); g.fillRect(0, 0, 14, h); g.fillRect(w - 14, 0, 14, h);
      g.fillStyle = '#f0e8d0'; for (let x = 8; x < w; x += 22) { g.beginPath(); g.moveTo(x, h - 20); g.lineTo(x + 8, h - 6); g.lineTo(x + 16, h - 20); g.fill(); } });
    const cg3 = new THREE.CylinderGeometry(0.19, 0.27, 0.8, 32, 6, true, Math.PI / 2 - 0.45, Math.PI + 0.9);
    cg3.translate(0, -0.4, 0);
    const c = new THREE.Mesh(cg3, cloth(0xffffff, { map: ct, side: THREE.DoubleSide })); c.scale.z = 0.72; c.position.set(0, D.spine + 0.02, -0.01); c.castShadow = true; torso.add(c);
    const knot = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), cloth(O.cape)); knot.position.set(-TW * 0.42, D.spine - 0.02, 0.08); torso.add(knot);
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
  if (O?.earplugs) { const gm = new THREE.MeshStandardMaterial({ color: 0xffc040, metalness: 1, roughness: 0.3, emissive: 0x402000, emissiveIntensity: 0.4 });
    for (const s of [-1, 1]) { const d = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.02, 18), gm); d.rotation.z = Math.PI / 2; d.position.set(s * (HEAD.w / 2 + 0.008), -0.02, -0.02); headG.add(d); } }
  let hairObj = null;
  if (hair) hairObj = makeHair(hair, headG);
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
  const sleeveM = O ? (O.bare ? gummy(color) : cloth(O.sleeve ?? O.jacket ?? O.shirt ?? 0xe8dcc0, O.jacket ? { roughness: 0.6 } : {})) : null;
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
  const pantM = O ? (O.bare ? gummy(color) : cloth(O.pants ?? 0x4a4238)) : null;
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
  if (noLegs) { lL.hp.visible = false; lR.hp.visible = false; }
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
  // color de la gomita en tiempo real (transformación) y fantasma translúcido
  const skinMats = [handMat]; root.traverse(o => { if (o.isMesh && o.material?.isMeshPhysicalMaterial && o.material !== headMat && o.material !== handMat && O?.bare) skinMats.push(o.material); });
  function setSkin(c, emis = 0.06) { const col = new THREE.Color(c);
    for (const m of skinMats) { m.color.copy(col); m.emissive.copy(col); m.emissiveIntensity = emis; m.sheenColor?.copy(col).multiplyScalar(1.4); }
    face({ skin: col.getHex() }); }
  function ghost(k) { handMat.transparent = k > 0.01; handMat.opacity = 1 - 0.12 * k; headMat.sheen = 0.6 + 0.6 * k; headMat.sheenColor.setHex(k > 0.5 ? 0x9ab8ff : 0xffffff);
    if (dressObj) dressObj.ghost(k); if (hairObj) hairObj.ghost?.(k); }
  function flow(t, amp = 1) { if (dressObj) dressObj.flow(t, amp); if (hairObj) hairObj.flow(t, amp); }
  return { root, hips, torso, neck, head: headG, headMesh: head, headMat, hat: hatG, armL: aL, armR: aR, legL: lL, legR: lR, face, pose, F,
    setSkin, ghost, flow, dress: dressObj, hair: hairObj,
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
export function caballo({ color = 0x24102e, eye = 0xff2010, saddle = true, harness = false, mane = 0x0c0612 } = {}) {
  const root = new THREE.Group();
  const m = gummy(color, { roughness: 0.4, clearcoat: 0.55, emissiveIntensity: 0.14, sheen: 0.9 });
  const dark = new THREE.MeshStandardMaterial({ color: mane, roughness: 0.6 });
  const hoofM = new THREE.MeshStandardMaterial({ color: 0x1a1410, roughness: 0.5 });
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
    if (eye) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.042, 14, 10), new THREE.MeshStandardMaterial({ color: 0x200000, emissive: eye, emissiveIntensity: 4 }));
      e.position.set(s * 0.118, -0.02, 0.07); e.scale.set(0.55, 1, 1.25); headP.add(e); e.name = 'eye'; }
    else {                                           // ojo normal: negro brillante con reflejo y párpado
      const e = new THREE.Mesh(new THREE.SphereGeometry(0.045, 16, 12), new THREE.MeshStandardMaterial({ color: 0x0a0604, roughness: 0.08, metalness: 0.2 }));
      e.position.set(s * 0.118, -0.02, 0.07); e.scale.set(0.55, 1, 1.25); headP.add(e);
      const hl = new THREE.Mesh(new THREE.SphereGeometry(0.011, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff })); hl.position.set(s * 0.138, 0.0, 0.09); headP.add(hl);
      const lidM = new THREE.Mesh(new THREE.TorusGeometry(0.04, 0.008, 6, 16, Math.PI), dark); lidM.position.set(s * 0.12, 0.0, 0.07); lidM.rotation.set(0, s * Math.PI / 2, 0); headP.add(lidM);
      const muzzle = new THREE.Mesh(new THREE.SphereGeometry(0.1, 14, 10), new THREE.MeshStandardMaterial({ color: new THREE.Color(color).multiplyScalar(0.55), roughness: 0.6 }));
      if (s > 0) { muzzle.scale.set(1.05, 0.85, 0.9); muzzle.position.set(0, -0.3, 0.37); headP.add(muzzle); }
      const blaze = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.3), new THREE.MeshStandardMaterial({ color: 0xf4ece0, roughness: 0.7 }));
      if (s > 0) { blaze.position.set(0, -0.1, 0.24); blaze.rotation.x = -0.95; headP.add(blaze); } }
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
    const hoof = part(new THREE.CylinderGeometry(0.07, 0.085, 0.08, 12), hoofM); hoof.position.y = -0.5; kn.add(hoof);
    const fet = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), dark); fet.scale.set(1, 0.8, 1); fet.position.y = -0.43; kn.add(fet);
    legs.push({ hp, kn });
  }
  const tailP = new THREE.Group(); tailP.position.set(0, 1.2, -0.7); root.add(tailP);
  let prev = tailP; const tail = [];
  for (let i = 0; i < 6; i++) { const seg = new THREE.Group(); seg.position.y = i ? -0.11 : 0; prev.add(seg);
    const c = new THREE.Mesh(new THREE.CapsuleGeometry(0.065 - i * 0.006, 0.08, 4, 8), dark); c.position.y = -0.05; c.castShadow = true; seg.add(c);
    tail.push(seg); prev = seg; }
  if (harness) {                                    // collera y correas de tiro (carruaje)
    const lM = new THREE.MeshStandardMaterial({ color: 0x1a120c, roughness: 0.5 }), brass = new THREE.MeshStandardMaterial({ color: 0xd8a840, metalness: 0.9, roughness: 0.3 });
    const col = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.05, 10, 24), lM); col.position.set(0, 1.42, 0.62); col.rotation.x = 1.0; root.add(col);
    for (const s of [-1, 1]) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.06, 1.1), lM); st.position.set(s * 0.3, 1.05, 0.05); root.add(st);
      const b = new THREE.Mesh(new THREE.SphereGeometry(0.025, 8, 6), brass); b.position.set(s * 0.31, 1.05, 0.5); root.add(b); }
    const band = new THREE.Mesh(new THREE.TorusGeometry(0.325, 0.03, 8, 32), lM); band.position.set(0, 1.06, 0.15); root.add(band);
    const bri = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.012, 6, 20), lM); bri.position.set(0, -0.2, 0.3); bri.rotation.y = Math.PI / 2; headP.add(bri);
  }
  // silla charra con plata
  const silverM = new THREE.MeshStandardMaterial({ color: 0xe8e8f0, metalness: 1, roughness: 0.2, envMapIntensity: 1.5, emissive: 0x303040, emissiveIntensity: 0.4 });
  const saddleM = new THREE.MeshStandardMaterial({ color: 0x2a1810, roughness: 0.55 });
  const sadG = new THREE.Group(); root.add(sadG); sadG.visible = saddle;
  const seat = part(new RoundedBoxGeometry(0.46, 0.08, 0.5, 3, 0.03), saddleM); seat.position.set(0, 1.39, -0.02); sadG.add(seat);
  for (const s of [-1, 1]) { const flap = new THREE.Mesh(new RoundedBoxGeometry(0.03, 0.34, 0.4, 2, 0.012), saddleM); flap.position.set(s * 0.32, 1.2, -0.02); flap.rotation.z = s * 0.12; sadG.add(flap);
    for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.017, 8, 6), silverM); b.position.set(s * 0.34, 1.3 - i * 0.1, -0.12 + i * 0.1); sadG.add(b); } }
  const horn = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.03, 0.14, 12), saddleM); horn.position.set(0, 1.48, 0.2); sadG.add(horn);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.065, 0.02, 14), silverM); cap.position.set(0, 1.56, 0.2); sadG.add(cap);
  root.traverse(o => { if (o.isMesh && o.material.side !== THREE.BackSide) o.castShadow = true; });
  const eyes = []; root.traverse(o => { if (o.name === 'eye') eyes.push(o); });
  return { root, neck: neckP, head: headP, tail, legs, eyes, seatY: 1.43,
    walk(ph, k = 1) {                                 // paso (trote suave) para el carruaje
      legs.forEach((l, i) => { const o = (i === 0 || i === 3) ? 0 : Math.PI; l.hp.rotation.x = Math.sin(ph + o) * 0.35 * k; l.kn.rotation.x = Math.max(0, -Math.sin(ph + o + 0.6)) * 0.7 * k; });
      body.position.y = 1.06 + Math.abs(Math.sin(ph)) * 0.02 * k; },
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
