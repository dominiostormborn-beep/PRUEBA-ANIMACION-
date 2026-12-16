// Utilería común de La Mataviejitas (CDMX, 1998–2006). Low-poly con texturas de canvas.
import { THREE, rng, clamp, lerp, mat, emis, box, canvasTex, volumeCone } from '/engine3d/lib/kit.js';
export { glowTex, hand3d, scribble } from '/projects/jack3d/sets/jlib.js';
import { glowTex } from '/projects/jack3d/sets/jlib.js';

export const ROSA = '#e8489a';                    // rosa: SOLO la máscara y el ring

// ------------------------------------------------------------------ texturas
export function terrazoTex(seed = 3, base = [196, 184, 162], rep = [3, 3]) {
  const R = rng(seed);
  const t = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = `rgb(${base})`; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) { const k = R(); g.fillStyle = k < 0.4 ? 'rgba(90,80,70,0.55)' : k < 0.7 ? 'rgba(240,236,226,0.6)' : k < 0.85 ? 'rgba(150,110,80,0.5)' : 'rgba(60,70,60,0.45)';
      const r = 1 + R() * 3.5; g.beginPath(); g.ellipse(R() * w, R() * h, r, r * (0.5 + R() * 0.5), R() * 3, 0, 7); g.fill(); }
    g.strokeStyle = 'rgba(70,60,50,0.35)'; g.lineWidth = 3; for (let x = 0; x <= w; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); g.beginPath(); g.moveTo(0, x); g.lineTo(w, x); g.stroke(); }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t;
}
// pared de vecindad: abajo verde (lambrín) y arriba crema, con desgaste
export function wallTex(seed = 4, low = '#4f7a62', high = '#e2d6b8', rep = [2, 1], split = 0.42) {
  const R = rng(seed);
  const t = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = high; g.fillRect(0, 0, w, h);
    g.fillStyle = low; g.fillRect(0, h * (1 - split), w, h * split);
    g.fillStyle = 'rgba(30,24,16,0.5)'; g.fillRect(0, h * (1 - split) - 4, w, 6);
    for (let i = 0; i < 90; i++) { const x = R() * w, y = R() * h, r = 10 + R() * 60; const gr = g.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, `rgba(${R() < 0.5 ? '80,60,40' : '255,250,235'},${0.05 + R() * 0.08})`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
    g.fillStyle = 'rgba(40,30,20,0.25)'; g.fillRect(0, h - 18, w, 18);                         // zoclo sucio
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t;
}
export function wallpaperTex(seed = 5, base = '#c8b48a', ink = 'rgba(110,80,50,0.35)') {
  const R = rng(seed);
  const t = canvasTex(256, 256, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); g.fillStyle = ink;
    for (let y = 0; y < h; y += 64) for (let x = (y / 64) % 2 ? 32 : 0; x < w; x += 64) { g.beginPath(); g.ellipse(x + 16, y + 20, 7, 12, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(x + 16, y + 34, 12, 4, 0, 0, 7); g.fill(); }
    for (let x = 0; x < w; x += 32) { g.fillStyle = 'rgba(255,250,235,0.08)'; g.fillRect(x, 0, 3, h); }
    for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(60,40,20,${R() * 0.06})`; g.fillRect(R() * w, R() * h, 3, 3); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(4, 2); return t;
}

// ------------------------------------------------------------------ puerta de departamento (bisagra en x=0, abre hacia -Z local)
// grupo con origen en la bisagra, a nivel del piso; la hoja mide 0.9 x 2.05 y crece hacia +X
export function door({ color = 0x6a4028, number = null, chain = false, peephole = true, seed = 1 } = {}) {
  const R = rng(seed);
  const g = new THREE.Group(), leaf = new THREE.Group(); g.add(leaf);
  const wood = new THREE.MeshStandardMaterial({ color, roughness: 0.55, map: canvasTex(128, 256, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) { c.strokeStyle = `rgba(80,50,30,${0.05 + R() * 0.1})`; c.lineWidth = 1 + R() * 2; c.beginPath(); const x = R() * w; c.moveTo(x, 0); c.bezierCurveTo(x + 6, h * 0.3, x - 6, h * 0.6, x + 3, h); c.stroke(); }
    c.strokeStyle = 'rgba(30,18,10,0.55)'; c.lineWidth = 5; c.strokeRect(16, 18, w - 32, h * 0.42); c.strokeRect(16, h * 0.5, w - 32, h * 0.46); }) });
  leaf.add(box(0.9, 2.05, 0.045, wood, 0.45, 1.025, 0));
  const brass = mat(0xc8a04a, { roughness: 0.25, metalness: 0.9 });
  const knob = new THREE.Mesh(new THREE.SphereGeometry(0.032, 14, 10), brass); knob.position.set(0.8, 0.98, 0.06); leaf.add(knob);
  const knobI = knob.clone(); knobI.position.z = -0.06; leaf.add(knobI);
  const rose = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.012, 16), brass); rose.rotation.x = Math.PI / 2; rose.position.set(0.8, 0.98, 0.028); leaf.add(rose);
  // cerradura de cilindro (intacta) sobre la perilla
  const lockP = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.02, 20), brass); lockP.rotation.x = Math.PI / 2; lockP.position.set(0.8, 1.16, 0.03); leaf.add(lockP);
  const slot = box(0.004, 0.022, 0.004, mat(0x1a1410), 0.8, 1.16, 0.041, false); leaf.add(slot);
  const lockI = box(0.07, 0.1, 0.03, brass, 0.8, 1.16, -0.035); leaf.add(lockI);
  if (peephole) { const ph = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.06, 12), brass); ph.rotation.x = Math.PI / 2; ph.position.set(0.45, 1.55, 0); leaf.add(ph); }
  if (number) {
    const nt = canvasTex(128, 128, (c, w, h) => { c.fillStyle = '#c8a04a'; c.fillRect(0, 0, w, h); c.fillStyle = '#2a1a0a'; c.font = 'bold 80px Georgia, serif'; c.textAlign = 'center'; c.fillText(number, w / 2, 96); });
    const np = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.1), new THREE.MeshStandardMaterial({ map: nt, roughness: 0.3, metalness: 0.6 })); np.position.set(0.45, 1.75, 0.025); leaf.add(np);
  }
  const self = { group: g, leaf, knob, lockP, setOpen(a) { leaf.rotation.y = a; } };
  if (chain) {                                                  // cadena de seguridad del lado de adentro (-Z local)
    const track = box(0.12, 0.022, 0.012, brass, 0.74, 1.42, -0.03); leaf.add(track);
    const links = []; const lm = mat(0xd0b060, { roughness: 0.25, metalness: 0.9 });
    for (let i = 0; i < 9; i++) { const l = new THREE.Mesh(new THREE.TorusGeometry(0.011, 0.0035, 6, 10), lm); l.castShadow = true; g.add(l); links.push(l); }
    const anchor = box(0.03, 0.06, 0.02, brass, 0.97, 1.42, -0.04); g.add(anchor);     // en el marco
    // k: 0 = puesta (extremo en el riel) · 1 = suelta y colgando
    self.setChain = (k, slide = 0) => {
      leaf.updateMatrix();
      const B = new THREE.Vector3(0.69 + slide * 0.1, 1.42, -0.045).applyMatrix4(leaf.matrix);
      const A = new THREE.Vector3(0.96, 1.42, -0.05);
      const hang = new THREE.Vector3(0.96, 1.21, -0.06);
      const P = B.clone().lerp(hang, clamp(k));
      for (let i = 0; i < links.length; i++) { const s = (i + 0.5) / links.length; const p = A.clone().lerp(P, s); p.y -= Math.sin(s * Math.PI) * (0.035 + 0.02 * k);
        links[i].position.copy(p); links[i].rotation.set(0, i % 2 ? Math.PI / 2 : 0, Math.atan2(P.y - A.y, P.x - A.x)); }
      return B;
    };
    self.setChain(0);
  }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return self;
}
// marco de puerta para una pared (en el plano z=0 del grupo; el hueco va de x=0 a 0.9)
export function doorFrame(color = 0x3a2416) {
  const g = new THREE.Group(), m = mat(color, { roughness: 0.6 });
  g.add(box(0.07, 2.12, 0.12, m, -0.035, 1.06, 0), box(0.07, 2.12, 0.12, m, 0.935, 1.06, 0), box(1.04, 0.07, 0.12, m, 0.45, 2.085, 0));
  return g;
}

// cinta policial amarilla (texto genérico)
let _tape = null;
export function tapeTex() {
  if (_tape) return _tape;
  _tape = canvasTex(512, 48, (g, w, h) => { g.fillStyle = '#f2c81a'; g.fillRect(0, 0, w, h); g.fillStyle = '#141008'; g.font = 'bold 30px Arial'; g.textBaseline = 'middle';
    for (let x = 6; x < w; x += 250) g.fillText('PRECAUCIÓN', x, h / 2 + 1); g.fillRect(0, 0, w, 4); g.fillRect(0, h - 4, w, 4); });
  _tape.wrapS = THREE.RepeatWrapping; return _tape;
}
export function tape(a, b, width = 0.075) {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), L = d.length();
  const t = tapeTex().clone(); t.needsUpdate = true; t.repeat.set(L / 1.4, 1);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(L, width), new THREE.MeshStandardMaterial({ map: t, roughness: 0.4, side: THREE.DoubleSide }));
  m.position.copy(A).add(B).multiplyScalar(0.5); m.lookAt(m.position.clone().add(new THREE.Vector3(0, 0, 1)));
  m.rotation.z = Math.atan2(d.y, Math.hypot(d.x, d.z)) * Math.sign(d.x || 1); return m;
}

// ------------------------------------------------------------------ la máscara de luchadora (diseño original): rosa con detalles negros
// Esfera deformada; el frente mira a +Z. flat: aplastada (caída sobre la lona).
export function maskTex() {
  return canvasTex(1024, 512, (g, w, h) => {
    const cx = w * 0.25, cb = w * 0.75;                 // frente y nuca en el mapeo de la esfera
    g.fillStyle = ROSA; g.fillRect(0, 0, w, h);
    // brillo satinado del lycra
    const sh = g.createLinearGradient(0, 0, 0, h); sh.addColorStop(0, 'rgba(255,255,255,0.12)'); sh.addColorStop(0.5, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.12)'); g.fillStyle = sh; g.fillRect(0, 0, w, h);
    g.fillStyle = '#121016'; g.strokeStyle = '#121016';
    // franja central de la frente a la nuca
    g.fillRect(cx - 9, 0, 18, h * 0.3); g.fillRect(cb - 14, 0, 28, h * 0.86);
    // flamas negras con varias lenguas que nacen de los ojos y corren hacia la nuca (ribete blanco fino)
    const flame = (sgn) => { g.beginPath(); g.moveTo(cx + sgn * 30, h * 0.5);
      g.bezierCurveTo(cx + sgn * 60, h * 0.3, cx + sgn * 110, h * 0.3, cx + sgn * 120, h * 0.14);
      g.bezierCurveTo(cx + sgn * 135, h * 0.26, cx + sgn * 150, h * 0.28, cx + sgn * 175, h * 0.12);
      g.bezierCurveTo(cx + sgn * 185, h * 0.27, cx + sgn * 205, h * 0.3, cx + sgn * 240, h * 0.2);
      g.bezierCurveTo(cx + sgn * 236, h * 0.33, cx + sgn * 250, h * 0.38, cx + sgn * 290, h * 0.34);
      g.bezierCurveTo(cx + sgn * 262, h * 0.45, cx + sgn * 270, h * 0.5, cx + sgn * 300, h * 0.52);
      g.bezierCurveTo(cx + sgn * 240, h * 0.6, cx + sgn * 160, h * 0.6, cx + sgn * 100, h * 0.57);
      g.bezierCurveTo(cx + sgn * 70, h * 0.56, cx + sgn * 40, h * 0.56, cx + sgn * 30, h * 0.5); g.closePath(); };
    for (const sgn of [-1, 1]) { flame(sgn); g.lineWidth = 12; g.strokeStyle = '#f4f0ea'; g.stroke(); g.fillStyle = '#121016'; g.fill(); }
    // rombo en la frente con un punto rosa
    g.fillStyle = '#121016'; g.beginPath(); g.moveTo(cx, h * 0.1); g.lineTo(cx + 30, h * 0.2); g.lineTo(cx, h * 0.3); g.lineTo(cx - 30, h * 0.2); g.closePath(); g.fill();
    g.fillStyle = ROSA; g.beginPath(); g.arc(cx, h * 0.2, 8, 0, 7); g.fill();
    // ojos almendrados y boca: huecos negros con ribete blanco fino
    const eye = (sgn) => { g.save(); g.translate(cx + sgn * 58, h * 0.46); g.scale(sgn, 1);
      g.beginPath(); g.moveTo(-34, 6); g.quadraticCurveTo(-6, -26, 36, -6); g.quadraticCurveTo(8, 22, -34, 6); g.closePath();
      g.lineWidth = 7; g.strokeStyle = '#f4f0ea'; g.stroke(); g.fillStyle = '#050406'; g.fill(); g.restore(); };
    eye(-1); eye(1);
    g.save(); g.translate(cx, h * 0.69); g.beginPath(); g.ellipse(0, 0, 30, 12, 0, 0, 7); g.lineWidth = 6; g.strokeStyle = '#f4f0ea'; g.stroke(); g.fillStyle = '#050406'; g.fill(); g.restore();
    // líneas negras finas que enmarcan ojos y boca
    g.strokeStyle = '#121016'; g.lineWidth = 6; g.beginPath(); g.moveTo(cx - 40, h * 0.62); g.quadraticCurveTo(cx, h * 0.58, cx + 40, h * 0.62); g.stroke();
    // borde negro del cuello y agujetas en la nuca
    g.fillStyle = '#121016'; g.fillRect(0, h * 0.84, w, h * 0.16);
    g.strokeStyle = ROSA; g.lineWidth = 5; for (let y = h * 0.2; y < h * 0.8; y += 26) { g.beginPath(); g.moveTo(cb - 12, y); g.lineTo(cb + 12, y + 14); g.moveTo(cb + 12, y); g.lineTo(cb - 12, y + 14); g.stroke(); }
    // costuras
    g.strokeStyle = 'rgba(20,10,20,0.35)'; g.lineWidth = 2; for (const x of [cx - 110, cx + 110]) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h * 0.84); g.stroke(); }
  });
}
export function mascara({ flat = false } = {}) {
  const g = new THREE.Group();
  const tex = maskTex();
  const m = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.38, metalness: 0.05 });
  const geo = new THREE.SphereGeometry(0.12, 64, 40);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {                 // forma de cabeza: mandíbula más angosta, nariz suave
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    let sx = 1, sz = 1;
    if (y < 0) { sx = 1 - (-y / 0.12) * 0.22; sz = 1 - (-y / 0.12) * 0.1; }
    let zz = z * sz; if (z > 0.09 && Math.abs(x) < 0.03 && y > -0.04 && y < 0.03) zz += 0.012 * (1 - Math.abs(x) / 0.03);
    pos.setXYZ(i, x * sx, y * 1.12, zz * 1.05);
  }
  geo.computeVertexNormals();
  const head = new THREE.Mesh(geo, m); head.castShadow = true; head.receiveShadow = true; g.add(head);
  if (flat) { head.scale.set(1.12, 1.05, 0.32); head.rotation.x = -Math.PI / 2; head.position.y = 0.035; }
  g.head = head; g.mat = m;
  return g;
}

// ------------------------------------------------------------------ retrato hablado genérico (dibujado a lápiz; no es nadie real)
let _ret = null;
export function retratoTex() {
  if (_ret) return _ret;
  const R = rng(77);
  _ret = canvasTex(512, 700, (g, w, h) => {
    g.fillStyle = '#efebe0'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#141414'; g.font = 'bold 74px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('SE BUSCA', w / 2, 86);
    g.fillRect(40, 104, w - 80, 6);
    const pencil = (pts, a = 0.75, lw = 2) => { g.strokeStyle = `rgba(40,40,44,${a})`; g.lineWidth = lw; g.lineCap = 'round';
      for (let k = 0; k < 3; k++) { g.beginPath(); pts.forEach(([x, y], i) => { const jx = (R() - 0.5) * 3, jy = (R() - 0.5) * 3; i ? g.lineTo(x + jx, y + jy) : g.moveTo(x + jx, y + jy); }); g.stroke(); } };
    const cx = w / 2, cy = 330;
    // peluca: melena ondulada hasta los hombros con raya al medio
    g.fillStyle = 'rgba(60,60,64,0.28)';
    g.beginPath(); g.moveTo(cx, cy - 150); g.bezierCurveTo(cx - 150, cy - 160, cx - 175, cy - 20, cx - 160, cy + 120); g.bezierCurveTo(cx - 140, cy + 140, cx - 120, cy + 120, cx - 100, cy + 40);
    g.lineTo(cx + 100, cy + 40); g.bezierCurveTo(cx + 120, cy + 120, cx + 140, cy + 140, cx + 160, cy + 120); g.bezierCurveTo(cx + 175, cy - 20, cx + 150, cy - 160, cx, cy - 150); g.fill();
    for (let i = 0; i < 70; i++) { const s = R() < 0.5 ? -1 : 1, x0 = cx + s * (10 + R() * 40), y0 = cy - 140 + R() * 20;
      pencil([[x0, y0], [cx + s * (90 + R() * 40), cy - 90 + R() * 30], [cx + s * (130 + R() * 30), cy + R() * 60], [cx + s * (120 + R() * 40), cy + 90 + R() * 40]], 0.22, 1.5); }
    // cara
    g.fillStyle = '#efebe0'; g.beginPath(); g.ellipse(cx, cy + 10, 92, 122, 0, 0, 7); g.fill();
    pencil([[cx - 92, cy - 20], [cx - 88, cy + 60], [cx - 60, cy + 115], [cx, cy + 134], [cx + 60, cy + 115], [cx + 88, cy + 60], [cx + 92, cy - 20]], 0.7, 2.2);
    // flequillo
    for (let i = 0; i < 26; i++) { const x0 = cx + (R() - 0.5) * 30; pencil([[x0, cy - 140], [x0 + (x0 < cx ? -1 : 1) * (40 + R() * 40), cy - 90 + R() * 20]], 0.3, 1.5); }
    // cejas gruesas, ojos, nariz, boca y sombreado de mandíbula
    for (const s of [-1, 1]) {
      for (let k = 0; k < 6; k++) pencil([[cx + s * 22, cy - 38 + k], [cx + s * 50, cy - 46 + k], [cx + s * 74, cy - 40 + k]], 0.45, 2);
      pencil([[cx + s * 26, cy - 14], [cx + s * 46, cy - 24], [cx + s * 66, cy - 14], [cx + s * 46, cy - 6], [cx + s * 26, cy - 14]], 0.8, 2);
      g.fillStyle = 'rgba(30,30,34,0.85)'; g.beginPath(); g.arc(cx + s * 46, cy - 15, 6, 0, 7); g.fill();
      for (let k = 0; k < 14; k++) { const y = cy + 40 + k * 5; pencil([[cx + s * (70 - k * 0.5), y], [cx + s * (84 - k * 1.2), y + 8]], 0.25, 1.4); }
    }
    pencil([[cx - 4, cy - 10], [cx - 10, cy + 40], [cx - 20, cy + 52], [cx, cy + 58], [cx + 20, cy + 52]], 0.7, 2);
    pencil([[cx - 36, cy + 84], [cx - 10, cy + 80], [cx + 10, cy + 80], [cx + 36, cy + 84]], 0.8, 2.4);
    pencil([[cx - 26, cy + 96], [cx + 26, cy + 96]], 0.3, 1.6);
    // cuello y hombros
    pencil([[cx - 40, cy + 124], [cx - 44, cy + 170], [cx - 150, cy + 210], [cx - 190, cy + 270]], 0.6, 2);
    pencil([[cx + 40, cy + 124], [cx + 44, cy + 170], [cx + 150, cy + 210], [cx + 190, cy + 270]], 0.6, 2);
    // renglones genéricos (ilegibles) al pie
    g.fillStyle = 'rgba(30,30,30,0.55)'; for (let k = 0; k < 3; k++) g.fillRect(70, 640 + k * 18 - 40, w - 140 - k * 60, 7);
  });
  return _ret;
}
// cartel pegado (con cinta adhesiva en las esquinas)
export function poster(tex, w = 0.42, h = 0.575) {
  const g = new THREE.Group();
  const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 })); g.add(p);
  const tm = new THREE.MeshStandardMaterial({ color: 0xe8e0c0, roughness: 0.5, transparent: true, opacity: 0.8 });
  for (const [x, y] of [[-1, 1], [1, 1], [-1, -1], [1, -1]]) { const t = new THREE.Mesh(new THREE.PlaneGeometry(0.07, 0.025), tm); t.position.set(x * w / 2, y * h / 2, 0.002); t.rotation.z = x * y * 0.7; g.add(t); }
  return g;
}

// ------------------------------------------------------------------ patrulla de la época (genérica): blanca y azul con torreta roja/azul
export function patrulla({ lights = true, headlights = false } = {}) {
  const g = new THREE.Group();
  const white = new THREE.MeshStandardMaterial({ color: 0xe8ecf0, roughness: 0.3, metalness: 0.3 });
  const blue = new THREE.MeshStandardMaterial({ color: 0x1c3a8a, roughness: 0.35, metalness: 0.3 });
  const glass = new THREE.MeshStandardMaterial({ color: 0x0a1018, roughness: 0.05, metalness: 0.85 });
  const dark = mat(0x101012, { roughness: 0.7 });
  const L = 4.7, Wd = 1.8;
  g.add(box(Wd, 0.55, L, white, 0, 0.6, 0));
  g.add(box(Wd + 0.01, 0.2, 2.2, blue, 0, 0.66, 0.1));                       // franja azul de las puertas
  const cab = new THREE.Shape(); cab.moveTo(-1.15, 0); cab.lineTo(-0.7, 0.55); cab.lineTo(0.85, 0.55); cab.lineTo(1.25, 0); cab.lineTo(-1.15, 0);
  const cg = new THREE.ExtrudeGeometry(cab, { depth: Wd - 0.16, bevelEnabled: false }); cg.translate(0, 0, -(Wd - 0.16) / 2);
  const cabin = new THREE.Mesh(cg, glass); cabin.rotation.y = -Math.PI / 2; cabin.position.set(0, 0.87, -0.15); g.add(cabin);
  g.add(box(Wd - 0.2, 0.06, 1.55, white, 0, 1.44, -0.1));
  for (const s of [-1, 1]) g.add(box(0.06, 0.55, 0.08, white, s * (Wd / 2 - 0.1), 1.15, 0.1));
  g.add(box(Wd + 0.06, 0.16, 0.14, dark, 0, 0.42, L / 2 + 0.03), box(Wd + 0.06, 0.16, 0.14, dark, 0, 0.42, -L / 2 - 0.03));
  const tire = mat(0x0c0c0e, { roughness: 0.9 }), hubM = mat(0xb8bcc4, { roughness: 0.3, metalness: 0.8 });
  for (const [x, z] of [[-0.86, 1.45], [0.86, 1.45], [-0.86, -1.45], [0.86, -1.45]]) {
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.33, 0.33, 0.24, 18), tire); t.rotation.z = Math.PI / 2; t.position.set(x, 0.33, z); g.add(t);
    const hb = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.25, 12), hubM); hb.rotation.z = Math.PI / 2; hb.position.set(x, 0.33, z); g.add(hb);
  }
  const headM = emis(0xfff2d8, headlights ? 2.4 : 0.4), tailM = emis(0xff2a1a, 1.2);
  for (const s of [-1, 1]) { const h = new THREE.Mesh(new THREE.CircleGeometry(0.12, 14), headM); h.position.set(s * 0.62, 0.66, L / 2 + 0.01); g.add(h);
    g.add(box(0.28, 0.1, 0.03, tailM, s * 0.66, 0.7, -L / 2 - 0.01, false)); }
  // número genérico en el cofre
  // torreta
  const bar = new THREE.Group(); bar.position.set(0, 1.5, -0.1); g.add(bar);
  bar.add(box(1.3, 0.06, 0.28, dark, 0, 0, 0));
  const redM = new THREE.MeshStandardMaterial({ color: 0x2a0000, emissive: 0xff1a10, emissiveIntensity: 0, roughness: 0.3 });
  const bluM = new THREE.MeshStandardMaterial({ color: 0x00082a, emissive: 0x1a4aff, emissiveIntensity: 0, roughness: 0.3 });
  const rL = box(0.55, 0.13, 0.26, redM, -0.34, 0.09, 0, false), bL = box(0.55, 0.13, 0.26, bluM, 0.34, 0.09, 0, false); bar.add(rL, bL);
  const hR = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0xff2a1a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
  const hB = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: 0x2a5aff, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
  hR.scale.set(1.8, 1.8, 1); hB.scale.set(1.8, 1.8, 1); hR.position.set(-0.34, 0.1, 0); hB.position.set(0.34, 0.1, 0); bar.add(hR, hB);
  const pR = new THREE.PointLight(0xff2010, 0, 14, 1.6), pB = new THREE.PointLight(0x2050ff, 0, 14, 1.6);
  pR.position.set(-0.6, 1.75, -0.1); pB.position.set(0.6, 1.75, -0.1); g.add(pR, pB);
  let base = 0;
  if (headlights) { const sp = new THREE.SpotLight(0xfff0d0, 40, 30, 0.45, 0.6, 1.6); sp.position.set(0, 0.7, L / 2); sp.target.position.set(0, 0, L / 2 + 10); g.add(sp, sp.target); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const self = { group: g, windshield: cabin, lights: [pR, pB], k: 1,
    // destellos alternados rojo/azul (dos pulsos rápidos por color)
    update(t, k = self.k) {
      const ph = (t * 1.6) % 1, pulse = (a) => (ph > a && ph < a + 0.09) || (ph > a + 0.14 && ph < a + 0.23) ? 1 : 0.0;
      const r = (lights ? pulse(0.0) : 0) * k, b = (lights ? pulse(0.5) : 0) * k;
      redM.emissiveIntensity = 6 * r; bluM.emissiveIntensity = 6 * b; hR.material.opacity = 0.9 * r; hB.material.opacity = 0.9 * b;
      pR.intensity = 22 * r; pB.intensity = 26 * b;
    } };
  self.update(0);
  return self;
}

// ------------------------------------------------------------------ azoteas: tinaco, tanque de gas, antena
export function tinaco(h = 1.2, r = 0.55) {
  const g = new THREE.Group(), m = mat(0x18181a, { roughness: 0.55 });
  const b = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 0.98, h, 14), m); b.position.y = h / 2 + 0.3; b.castShadow = true; g.add(b);
  const top = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.45, r, 0.2, 14), m); top.position.y = h + 0.4; g.add(top);
  g.add(box(r * 2.1, 0.3, r * 2.1, mat(0x6a6a68, { roughness: 0.9 }), 0, 0.15, 0));
  return g;
}
export function gasTank() {
  const g = new THREE.Group(), m = mat(0xd8d8d0, { roughness: 0.5, metalness: 0.2 });
  const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 0.9, 4, 10), m); b.rotation.z = Math.PI / 2; b.position.y = 0.45; b.castShadow = true; g.add(b);
  return g;
}
export function antena(R) {
  const g = new THREE.Group(), m = mat(0x2a2a2c, { roughness: 0.4, metalness: 0.7 });
  const h = 1.6 + R() * 1.6; g.add(box(0.03, h, 0.03, m, 0, h / 2, 0));
  for (let i = 0; i < 4; i++) g.add(box(0.7 - i * 0.12, 0.02, 0.02, m, 0, h - 0.15 - i * 0.18, 0));
  return g;
}

// ------------------------------------------------------------------ edificio de departamentos de colonia popular (concreto pintado)
const PINTURAS = [['#d89a6a', '#b07850'], ['#9ec4a8', '#6a9a7a'], ['#e2c46a', '#b89a48'], ['#c8c0b0', '#9a9284'], ['#8aaac8', '#6a8aa8'], ['#d8b890', '#b09068'], ['#b8a08a', '#8a7460']];
const facadeCache = {};
export function facadeTex(k, floors, cols, R, lit = 0.25) {
  const key = k + '_' + floors + '_' + cols + '_' + Math.round(lit * 100);
  if (facadeCache[key]) return facadeCache[key];
  const [c1, c2] = PINTURAS[k % PINTURAS.length];
  const W = 64 * cols, H = 64 * floors;
  const t = canvasTex(W, H, (g) => {
    g.fillStyle = c1; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(40,30,20,${0.03 + R() * 0.06})`; g.fillRect(R() * W, R() * H, 4 + R() * 30, 20 + R() * 60); }   // escurrimientos
    for (let f = 0; f < floors; f++) {
      g.fillStyle = c2; g.fillRect(0, f * 64 + 58, W, 6);
      for (let c = 0; c < cols; c++) {
        const x = c * 64 + 12, y = f * 64 + 14, on = R() < lit;
        g.fillStyle = on ? (R() < 0.5 ? '#ffd890' : '#ffc070') : '#1c2028'; g.fillRect(x, y, 40, 34);
        if (on) { g.fillStyle = 'rgba(120,60,20,0.5)'; g.fillRect(x, y, 12, 34); g.fillRect(x + 28, y, 12, 34); }
        g.strokeStyle = '#2a2a2a'; g.lineWidth = 3; g.strokeRect(x, y, 40, 34);
        g.lineWidth = 1.5; for (let k2 = 1; k2 < 5; k2++) { g.beginPath(); g.moveTo(x + k2 * 8, y); g.lineTo(x + k2 * 8, y + 34); g.stroke(); }    // herrería
        if (R() < 0.15) { g.fillStyle = ['#d84a3a', '#3a8ad8', '#e8e0c8', '#6ab84a'][R() * 4 | 0]; g.fillRect(x - 4, y + 36, 48, 3); }               // ropa tendida
      }
    }
  });
  t.userData = { lit }; facadeCache[key] = t; return t;
}
// bloque con azotea (tinacos, tanques, antenas). origen al centro de la base.
export function bloque(R, { w = 8, d = 8, floors = 4, k = 0, lit = 0.25, roofStuff = true, emissive = 0 } = {}) {
  const g = new THREE.Group(); const fh = 2.8, h = floors * fh;
  const tf = facadeTex(k, floors, Math.max(2, Math.round(w / 2.6)), R, lit), ts = facadeTex(k, floors, Math.max(2, Math.round(d / 2.6)), R, lit);
  const mk = (t) => new THREE.MeshStandardMaterial({ map: t, roughness: 0.9, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: emissive });
  const roof = mat(0x8a8680, { roughness: 0.95 });
  const mf = mk(tf), ms = mk(ts);
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [ms, ms, roof, roof, mf, mf]); b.position.y = h / 2; b.castShadow = true; b.receiveShadow = true; g.add(b);
  g.add(box(w + 0.1, 0.5, 0.15, roof, 0, h + 0.25, d / 2), box(w + 0.1, 0.5, 0.15, roof, 0, h + 0.25, -d / 2), box(0.15, 0.5, d, roof, w / 2, h + 0.25, 0), box(0.15, 0.5, d, roof, -w / 2, h + 0.25, 0));
  if (roofStuff) {
    const n = 1 + (R() * 3 | 0);
    for (let i = 0; i < n; i++) { const t = tinaco(1.0 + R() * 0.4, 0.5 + R() * 0.1); t.position.set((R() - 0.5) * (w - 2), h, (R() - 0.5) * (d - 2)); g.add(t); }
    if (R() < 0.6) { const gt = gasTank(); gt.position.set((R() - 0.5) * (w - 2), h, (R() - 0.5) * (d - 2)); gt.rotation.y = R() * 3; g.add(gt); }
    if (R() < 0.8) { const a = antena(R); a.position.set((R() - 0.5) * (w - 1), h, (R() - 0.5) * (d - 1)); g.add(a); }
    if (R() < 0.35) { const cuarto = box(2.2, 2.2, 2.2, mk(facadeTex(k + 1, 1, 1, R, 0)), (R() - 0.5) * (w - 3), h + 1.1, (R() - 0.5) * (d - 3)); g.add(cuarto); }   // cuarto de azotea
  }
  g.userData.h = h + 0.5;
  return g;
}
// cable colgante entre dos puntos (catenaria simple)
export function cable(a, b, sag = 0.4, color = 0x101012, r = 0.012) {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), pts = [];
  for (let i = 0; i <= 16; i++) { const s = i / 16; const p = A.clone().lerp(B, s); p.y -= Math.sin(s * Math.PI) * sag; pts.push(p); }
  return new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, r, 4, false), mat(color, { roughness: 0.6 }));
}
export function poste(h = 8) {
  const g = new THREE.Group(), m = mat(0x8a8680, { roughness: 0.9 });
  const p = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.14, h, 8), m); p.position.y = h / 2; p.castShadow = true; g.add(p);
  g.add(box(1.4, 0.08, 0.08, m, 0, h - 0.4, 0)); g.userData.top = h - 0.4;
  return g;
}

// ------------------------------------------------------------------ objetos de la sala
export function wallClock({ face = '#f2ead6', wood = 0x5a3a20 } = {}) {
  const g = new THREE.Group();
  const ft = canvasTex(256, 256, (c, w, h) => { c.fillStyle = face; c.beginPath(); c.arc(128, 128, 124, 0, 7); c.fill();
    c.fillStyle = '#2a2018'; c.font = 'bold 30px Georgia, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2 - Math.PI / 2; c.fillText(String(i), 128 + Math.cos(a) * 96, 128 + Math.sin(a) * 96); }
    for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2; c.fillRect(128 + Math.cos(a) * 116 - 1, 128 + Math.sin(a) * 116 - 1, 2, 2); } });
  const rim = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.05, 32), mat(wood, { roughness: 0.4 })); rim.rotation.x = Math.PI / 2; g.add(rim);
  const f = new THREE.Mesh(new THREE.CircleGeometry(0.15, 32), new THREE.MeshStandardMaterial({ map: ft, roughness: 0.5 })); f.position.z = 0.026; g.add(f);
  const handM = mat(0x1a1410, { roughness: 0.4 });
  const mk = (len, wd) => { const p = new THREE.Group(); const b = box(wd, len, 0.004, handM, 0, len / 2 - 0.015, 0, false); p.add(b); p.position.z = 0.03; g.add(p); return p; };
  const hh = mk(0.08, 0.012), mh = mk(0.12, 0.008), sh = mk(0.13, 0.003); sh.children[0].material = mat(0x8a2a1a);
  const glass = new THREE.Mesh(new THREE.CircleGeometry(0.155, 32), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.02, metalness: 0.2, transparent: true, opacity: 0.12 })); glass.position.z = 0.036; g.add(glass);
  // péndulo
  const pend = new THREE.Group(); pend.position.set(0, -0.17, 0.01); g.add(pend);
  pend.add(box(0.006, 0.22, 0.004, mat(0xc8a04a, { metalness: 0.9, roughness: 0.3 }), 0, -0.11, 0, false));
  const bob = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.008, 18), mat(0xc8a04a, { metalness: 0.9, roughness: 0.25 })); bob.rotation.x = Math.PI / 2; bob.position.y = -0.22; pend.add(bob);
  g.add(box(0.2, 0.3, 0.03, mat(wood, { roughness: 0.4 }), 0, -0.3, -0.01));
  // tiempo en segundos del reloj
  g.setTime = (s) => { sh.rotation.z = -(Math.floor(s) % 60) / 60 * Math.PI * 2; mh.rotation.z = -((s / 60) % 60) / 60 * Math.PI * 2; hh.rotation.z = -((s / 3600) % 12) / 12 * Math.PI * 2; };
  g.setPend = (a) => { pend.rotation.z = a; };
  g.setTime(4 * 3600 + 20 * 60);
  return g;
}
export function teacup({ color = 0xf2eee4, band = 0x3a6a9a } = {}) {
  const g = new THREE.Group(), por = new THREE.MeshStandardMaterial({ color, roughness: 0.18, metalness: 0.0 });
  const pts = []; for (let i = 0; i <= 10; i++) { const s = i / 10; pts.push(new THREE.Vector2(0.026 + s * s * 0.022 + s * 0.004, s * 0.055)); }
  const cup = new THREE.Mesh(new THREE.LatheGeometry(pts, 24), por); cup.material.side = THREE.DoubleSide; g.add(cup);
  const bandM = new THREE.Mesh(new THREE.TorusGeometry(0.051, 0.0025, 6, 28), mat(band, { roughness: 0.3 })); bandM.rotation.x = Math.PI / 2; bandM.position.y = 0.05; g.add(bandM);
  const handle = new THREE.Mesh(new THREE.TorusGeometry(0.016, 0.004, 6, 14, Math.PI * 1.3), por); handle.position.set(0.056, 0.03, 0); handle.rotation.z = -Math.PI * 0.65; g.add(handle);
  const tea = new THREE.Mesh(new THREE.CircleGeometry(0.046, 24), new THREE.MeshStandardMaterial({ color: 0x6a3a12, roughness: 0.05, metalness: 0.1 })); tea.rotation.x = -Math.PI / 2; tea.position.y = 0.045; g.add(tea);
  const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.06, 0.008, 28), por); plate.position.y = -0.002; g.add(plate);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}
// vapor que sube de una taza (sprites aditivos); k: intensidad 0..1
let _steam = null;
export function steam(n = 6) {
  _steam = _steam || canvasTex(64, 128, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.4, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.strokeStyle = gr; g.lineWidth = 10; g.lineCap = 'round'; g.beginPath(); g.moveTo(32, h); g.bezierCurveTo(10, h * 0.7, 54, h * 0.4, 30, 0); g.stroke(); });
  const grp = new THREE.Group(), ps = [];
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: _steam, transparent: true, opacity: 0, depthWrite: false, color: 0xfff4e0 }));
    s.scale.set(0.05, 0.1, 1); grp.add(s); ps.push([s, i / n]); }
  grp.update = (t, k = 1) => { for (const [s, o] of ps) { const ph = (t * 0.5 + o) % 1; s.position.set(Math.sin(ph * 6 + o * 9) * 0.012, 0.06 + ph * 0.16, 0);
    s.scale.set(0.04 + ph * 0.05, 0.08 + ph * 0.06, 1); s.material.opacity = Math.sin(ph * Math.PI) * 0.5 * k; s.material.rotation = Math.sin(ph * 4 + o) * 0.4; } };
  return grp;
}
export { volumeCone };
