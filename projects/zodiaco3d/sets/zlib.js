// Piezas propias del video del Zodiaco (se comparten entre escenarios).
import { THREE, mat, emis, box, canvasTex, clamp } from '/engine3d/lib/kit.js';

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

// ------------------------------------------------------------------ utilería de oficina 1969 (redacción, comisaría, archivo)
// máquina de escribir: frente hacia +Z local, origen en la mesa. paper: hoja en el rodillo
export function typewriter({ color = 0x1c1e22, paper = true, seed = 1 } = {}) {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color, roughness: 0.35, metalness: 0.25 });
  const chrome = new THREE.MeshStandardMaterial({ color: 0xc8ccd4, roughness: 0.2, metalness: 1 });
  g.add(box(0.4, 0.07, 0.34, m, 0, 0.035, 0));
  const top = box(0.38, 0.06, 0.2, m, 0, 0.1, -0.06); g.add(top);
  const keysT = canvasTex(256, 128, (c, W, H) => { c.fillStyle = '#111'; c.fillRect(0, 0, W, H);
    for (let r = 0; r < 4; r++) for (let k = 0; k < 11; k++) { const x = 14 + k * 21.5 + r * 6, y = 14 + r * 27;
      c.fillStyle = '#ddd8c8'; c.beginPath(); c.arc(x, y, 8.5, 0, 7); c.fill(); c.fillStyle = '#222'; c.beginPath(); c.arc(x, y, 6, 0, 7); c.fill(); }
    c.fillStyle = '#ddd8c8'; c.fillRect(70, 112, 120, 10); });
  const kb = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.16), new THREE.MeshStandardMaterial({ map: keysT, roughness: 0.4 }));
  kb.rotation.x = -Math.PI / 2 + 0.38; kb.position.set(0, 0.09, 0.1); g.add(kb);
  const platen = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.46, 14), mat(0x0a0a0a, { roughness: 0.6 }));
  platen.rotation.z = Math.PI / 2; platen.position.set(0, 0.15, -0.12); g.add(platen);
  for (const sx of [-1, 1]) { const k = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.03, 10), chrome); k.rotation.z = Math.PI / 2; k.position.set(sx * 0.245, 0.15, -0.12); g.add(k); }
  g.add(box(0.06, 0.012, 0.012, chrome, -0.22, 0.17, -0.08));                   // palanca de retorno
  if (paper) { const pt = canvasTex(256, 320, (c, W, H) => { paperBG(c, W, H, '#f0ead8', seed); for (let l = 0; l < 9; l++) { c.fillStyle = 'rgba(30,30,40,0.7)'; c.fillRect(24, 30 + l * 18, 140 + ((l * 37 + seed * 11) % 70), 5); } });
    const sh = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.26), new THREE.MeshStandardMaterial({ map: pt, roughness: 0.9, side: THREE.DoubleSide }));
    sh.position.set(0, 0.27, -0.15); sh.rotation.x = -0.25; g.add(sh); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}
// lámpara de banquero (pantalla verde) con su luz; origen en la mesa, mira hacia +Z
export function bankerLamp({ intensity = 2.0, color = 0xffb468, shadow = true } = {}) {
  const g = new THREE.Group();
  const brass = new THREE.MeshStandardMaterial({ color: 0xb08a4a, roughness: 0.3, metalness: 0.9 });
  g.add(box(0.2, 0.02, 0.12, brass, 0, 0.01, 0));
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.3, 8), brass); stem.position.y = 0.16; g.add(stem);
  const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.13, 0.08, 24, 1, true, 0, Math.PI),
    new THREE.MeshStandardMaterial({ color: 0x0e3a22, roughness: 0.2, metalness: 0.2, emissive: 0x1a6a3a, emissiveIntensity: 0.35, side: THREE.DoubleSide }));
  shade.rotation.z = Math.PI / 2; shade.rotation.y = Math.PI / 2; shade.position.y = 0.32; g.add(shade);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.02, 10, 8), emis(0xffd8a0, 8)); bulb.position.y = 0.3; g.add(bulb);
  const L = new THREE.SpotLight(color, intensity, 4, 1.1, 0.75, 1.6); L.position.set(0, 0.29, 0); L.target.position.set(0, -0.3, 0.45);
  L.castShadow = shadow; L.shadow.mapSize.set(1024, 1024); L.shadow.bias = -0.0002; L.shadow.radius = 4; L.shadow.camera.near = 0.02;
  g.add(L, L.target); g.userData.light = L;
  return g;
}
// teléfono de disco negro; origen en la mesa, frente +Z
export function rotaryPhone() {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: 0x0c0c0e, roughness: 0.25, metalness: 0.1 });
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.11, 0.09, 16), m); base.scale.z = 0.85; base.position.y = 0.045; g.add(base);
  const dial = new THREE.Mesh(new THREE.CircleGeometry(0.045, 20), new THREE.MeshStandardMaterial({ color: 0xe8e2d2, roughness: 0.5 }));
  dial.rotation.x = -Math.PI / 2 + 0.6; dial.position.set(0, 0.075, 0.055); g.add(dial);
  const hs = new THREE.Mesh(new THREE.CapsuleGeometry(0.022, 0.16, 4, 10), m); hs.rotation.z = Math.PI / 2; hs.position.set(0, 0.12, -0.01); g.add(hs);
  for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), m); e.scale.y = 0.7; e.position.set(sx * 0.1, 0.115, -0.01); g.add(e); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}
// carta manuscrita doblada en tres: unfold(k) 0 cerrada .. 1 abierta; draw(k) dibuja el símbolo con tinta roja.
// Origen: centro del panel central sobre la mesa; el panel de arriba gira sobre +Z, el de abajo sobre -Z.
export function letter({ w = 0.2, h = 0.26, seed = 7 } = {}) {
  const g = new THREE.Group(), ph = h / 3;
  const cv = document.createElement('canvas'); cv.width = 600; cv.height = 780;
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  const base = document.createElement('canvas'); base.width = 600; base.height = 780;
  { const c = base.getContext('2d'); paperBG(c, 600, 780, '#efe6d0', seed); c.strokeStyle = 'rgba(120,140,180,0.25)'; c.lineWidth = 2;
    for (let y = 60; y < 780; y += 40) { c.beginPath(); c.moveTo(20, y); c.lineTo(580, y); c.stroke(); }
    scribble(c, 40, 92, 520, 13, 40, { seed: seed + 3, width: 3.4, color: '#1e2a52' });
    c.fillStyle = 'rgba(80,60,30,0.18)'; c.fillRect(0, 258, 600, 3); c.fillRect(0, 518, 600, 3); }
  const paint = (k) => { const c = cv.getContext('2d'); c.drawImage(base, 0, 0);
    if (k > 0) drawSymbol(c, 440, 690, 52, { color: ROJO, w: 9, k }); tex.needsUpdate = true; };
  paint(0);
  const pm = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9, side: THREE.DoubleSide });
  const panel = (i) => { const geo = new THREE.PlaneGeometry(w, ph); const uv = geo.attributes.uv;
    for (let j = 0; j < uv.count; j++) uv.setY(j, (2 - i + uv.getY(j)) / 3);
    const m = new THREE.Mesh(geo, pm); m.rotation.x = -Math.PI / 2; m.castShadow = true; m.receiveShadow = true; return m; };
  const mid = panel(1); mid.position.y = 0.001; g.add(mid);
  const hTop = new THREE.Group(); hTop.position.set(0, 0.0012, -ph / 2); const pTop = panel(0); pTop.position.z = -ph / 2; hTop.add(pTop); g.add(hTop);
  const hBot = new THREE.Group(); hBot.position.set(0, 0.0014, ph / 2); const pBot = panel(2); pBot.position.z = ph / 2; hBot.add(pBot); g.add(hBot);
  return { group: g, draw: paint,
    unfold(k) { hTop.rotation.x = Math.PI * 0.985 * (1 - clamp(k * 1.6)); hBot.rotation.x = -Math.PI * 0.97 * (1 - clamp(k * 1.6 - 0.6));
      hBot.position.y = 0.0014 + 0.002 * (1 - clamp(k * 1.6 - 0.6)); } };
}
