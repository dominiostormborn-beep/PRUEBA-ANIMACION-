// Piezas propias del video del Zodiaco (se comparten entre escenarios).
import { THREE, mat, canvasTex, clamp } from '/engine3d/lib/kit.js';

export const ROJO = '#c4141c';          // sólo el símbolo y el sello SE BUSCA

// símbolo del Zodiaco (círculo con cruz) en un canvas 2D. k: 0..1 se dibuja progresivamente
export function drawSymbol(g, x, y, r, { color = ROJO, w = r * 0.15, k = 1, alpha = 1, rough = 0 } = {}) {
  g.save(); g.globalAlpha = alpha; g.strokeStyle = color; g.lineWidth = w; g.lineCap = 'round';
  const a = clamp(k / 0.6);
  if (a > 0) { g.beginPath(); g.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * a); g.stroke(); }
  const b = clamp((k - 0.6) / 0.2), c = clamp((k - 0.8) / 0.2);
  if (b > 0) { g.beginPath(); g.moveTo(x, y - r * 1.25); g.lineTo(x, y - r * 1.25 + 2.5 * r * b); g.stroke(); }
  if (c > 0) { g.beginPath(); g.moveTo(x - r * 1.25, y); g.lineTo(x - r * 1.25 + 2.5 * r * c, y); g.stroke(); }
  if (rough > 0) {                                    // tinta de sello: grumos y huecos
    let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    g.globalCompositeOperation = 'destination-out';
    for (let i = 0; i < 1400 * rough; i++) { g.globalAlpha = 0.1 + rnd() * 0.55; g.beginPath();
      g.arc(x + (rnd() - 0.5) * r * 2.8, y + (rnd() - 0.5) * r * 2.8, 0.6 + rnd() * rnd() * w * 0.22, 0, 7); g.fill(); }
  }
  g.restore();
}

// papel envejecido
export function paperBG(g, w, h, base = '#e8dcc0', seed = 3) {
  g.fillStyle = base; g.fillRect(0, 0, w, h);
  let s = seed * 9301 + 49297; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < w * h / 900; i++) { g.fillStyle = `rgba(90,70,40,${rnd() * 0.06})`; g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 3, 1 + rnd() * 3); }
  const gr = g.createRadialGradient(w / 2, h / 2, Math.min(w, h) * 0.3, w / 2, h / 2, Math.max(w, h) * 0.75);
  gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(80,55,25,0.35)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
}

// letra manuscrita irregular (sin texto real: trazos de escritura)
export function scribble(g, x0, y0, w, lines, lh, { color = '#1e2a52', seed = 5, width = 2.2 } = {}) {
  let s = seed * 7919 + 13; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  g.save(); g.strokeStyle = color; g.lineWidth = width; g.lineCap = 'round'; g.lineJoin = 'round';
  for (let l = 0; l < lines; l++) {
    let x = x0 + rnd() * 10; const y = y0 + l * lh; const end = x0 + w * (l === lines - 1 ? 0.5 + rnd() * 0.3 : 0.85 + rnd() * 0.15);
    while (x < end) {
      const wl = 14 + rnd() * 46; g.beginPath(); g.moveTo(x, y);
      for (let k = 0; k < wl; k += 4) g.lineTo(x + k, y - Math.abs(Math.sin(k * 0.55 + rnd() * 2)) * lh * 0.32 * (0.5 + rnd() * 0.7));
      g.stroke(); x += wl + 8 + rnd() * 10;
    }
  }
  g.restore();
}

// sobre de correo: tapa en +Z local (borde de apertura), boca de 0.22 x 0.115; devuelve {group, front, setStamp(k)}
export function envelope({ w = 0.23, h = 0.115, address = true, seed = 2 } = {}) {
  const g = new THREE.Group();
  const front = canvasTex(1024, 512, (c, W, H) => {
    paperBG(c, W, H, '#e6dcc4', seed);
    if (address) scribble(c, 330, 250, 520, 3, 64, { seed, width: 5 });
    // dos estampillas (azul / verde: nada de rojo fuera del símbolo)
    for (const [x, col] of [[820, '#3a5a8a'], [900, '#4a7a5a']]) { c.fillStyle = '#f4efe2'; c.fillRect(x - 4, 36, 78, 92); c.fillStyle = col; c.fillRect(x, 40, 70, 84); }
  });
  const fm = new THREE.MeshStandardMaterial({ map: front, roughness: 0.92 });
  const back = new THREE.MeshStandardMaterial({ color: 0xd8ccb2, roughness: 0.95 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, 0.004, h), [back, back, fm, back, back, back]);
  body.position.y = 0.002; body.castShadow = true; body.receiveShadow = true; g.add(body);
  // solapa abierta (triángulo) en el borde +Z
  const sh = new THREE.Shape(); sh.moveTo(-w / 2, 0); sh.lineTo(w / 2, 0); sh.lineTo(0, h * 0.55); sh.lineTo(-w / 2, 0);
  const flap = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshStandardMaterial({ color: 0xd4c6aa, roughness: 0.95, side: THREE.DoubleSide }));
  const hinge = new THREE.Group(); hinge.position.set(0, 0.0042, h / 2); hinge.add(flap);
  flap.rotation.x = -Math.PI / 2; hinge.rotation.x = -0.35; g.add(hinge);
  flap.castShadow = true;
  // capa del sello (símbolo rojo) que se "imprime" encima del frente
  const stampCv = document.createElement('canvas'); stampCv.width = stampCv.height = 512;
  const stampTex = new THREE.CanvasTexture(stampCv); stampTex.colorSpace = THREE.SRGBColorSpace;
  const stamp = new THREE.Mesh(new THREE.PlaneGeometry(h * 0.68, h * 0.68),
    new THREE.MeshStandardMaterial({ map: stampTex, transparent: true, roughness: 0.6, depthWrite: false }));
  stamp.rotation.x = -Math.PI / 2; stamp.position.set(-w * 0.27, 0.0045, 0); g.add(stamp);
  const sg = stampCv.getContext('2d');
  return { group: g, flap: hinge, stamp,
    setStamp(k, wet = 0) {                       // k: 0..1 aparición del sello
      sg.clearRect(0, 0, 512, 512);
      if (k > 0) drawSymbol(sg, 256, 256, 150, { color: ROJO, w: 34, k: 1, alpha: clamp(k * 1.4), rough: 0.9 });
      stampTex.needsUpdate = true;
      stamp.scale.setScalar(1 + 0.25 * (1 - clamp(k * 2.2)));
    } };
}

// trozo de tela de camisa (rayas gris-azuladas), ligeramente ondulado
export function cloth(w = 0.085, h = 0.06) {
  const tex = canvasTex(256, 192, (c, W, H) => {
    c.fillStyle = '#b8c2cc'; c.fillRect(0, 0, W, H);
    for (let x = 0; x < W; x += 22) { c.fillStyle = '#6a7a92'; c.fillRect(x, 0, 7, H); }
    c.globalCompositeOperation = 'destination-out';         // borde deshilachado
    for (let i = 0; i < 90; i++) { const e = Math.floor(Math.random() * 4); const t = Math.random();
      const [x, y] = e === 0 ? [t * W, 0] : e === 1 ? [t * W, H] : e === 2 ? [0, t * H] : [W, t * H];
      c.beginPath(); c.arc(x, y, 3 + Math.random() * 9, 0, 7); c.fill(); }
  });
  const geo = new THREE.PlaneGeometry(w, h, 12, 8);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 70) * 0.004 + Math.cos(p.getY(i) * 60) * 0.003);
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.9 }));
  m.castShadow = true;
  return m;
}

// mano con guante de cuero negro + manga de abrigo. El origen es la muñeca; los dedos apuntan a -X local
// (palma hacia abajo). pinch: 0..1 cierra índice y pulgar.
export function glovedHand() {
  const g = new THREE.Group();
  const leather = new THREE.MeshStandardMaterial({ color: 0x0d0d10, roughness: 0.38, metalness: 0.05 });
  const sleeve = mat(0x1a1c22, { roughness: 0.95 });
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.055, 0.42, 14), sleeve);
  arm.rotation.z = Math.PI / 2; arm.position.x = 0.23; g.add(arm);
  const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.042, 0.05, 14), leather);
  cuff.rotation.z = Math.PI / 2; cuff.position.x = 0.015; g.add(cuff);
  const palm = new THREE.Mesh(new THREE.CapsuleGeometry(0.03, 0.05, 6, 12), leather);
  palm.rotation.z = Math.PI / 2; palm.scale.set(1, 1, 0.55); palm.position.set(-0.045, 0, 0); g.add(palm);
  const fingers = [];
  for (let i = 0; i < 4; i++) {
    const f = new THREE.Group(); f.position.set(-0.085, 0.0, -0.027 + i * 0.018);
    const seg = new THREE.Mesh(new THREE.CapsuleGeometry(0.0085, 0.045 - Math.abs(i - 1.3) * 0.006, 4, 8), leather);
    seg.rotation.z = Math.PI / 2; seg.position.x = -0.028; f.add(seg); g.add(f); fingers.push(f);
  }
  const thumb = new THREE.Group(); thumb.position.set(-0.04, -0.005, -0.035);
  const ts = new THREE.Mesh(new THREE.CapsuleGeometry(0.0095, 0.038, 4, 8), leather);
  ts.rotation.z = Math.PI / 2; ts.position.x = -0.022; thumb.add(ts); thumb.rotation.y = -0.6; g.add(thumb);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return { group: g, fingers, thumb,
    pose(pinch = 0) { fingers.forEach((f, i) => { f.rotation.z = 0.35 + pinch * (0.5 + i * 0.12); }); thumb.rotation.y = -0.6 + pinch * 0.45; } };
}
