// MUÑECAS ANTIGUAS de plástico (La Isla de las Muñecas). NO son gomitas: vinil opaco, sucio y deteriorado,
// ojos de vidrio con párpados que abren/cierran, cabello enredado, telarañas, brazos/piernas/ojos faltantes.
//
//   const d = muneca({ seed: 3, hair: 'rubio', missingEye: 1, missingArm: -1, web: 1, dress: 0xc89aa8 });
//   scene.add(d.root); d.pose({ headY: 0.6 }); d.eyes(1); d.glow(0.8); d.mouth(0.5);
//
// Origen del root: el CUELLO de la muñeca. La cabeza queda arriba (~0.16 m) y los pies abajo (~-0.37 m).
// d.hangPoint: punto (local) en la coronilla de donde se cuelga con un cordón.
import { THREE, rng } from './kit.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const HR = 0.085;                                   // radio de la cabeza
const SKINS = [0xe8c4a8, 0xf0d0bc, 0xd8b098, 0xeed8c8, 0xc8a088];
const HAIRS = { rubio: 0xb89a5a, cafe: 0x5a3a22, negro: 0x1a1412, rojizo: 0x8a4a2a, gris: 0x8a8478 };
const IRIS = [0x3a6a9a, 0x5a8ab8, 0x6a4a2a, 0x3a5a3a, 0x7a8a9a];

const tex = (w, h, draw) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
const hex = c => '#' + new THREE.Color(c).getHexString();

// manchas de suciedad: polvo gris, lodo café, moho verde, escurrimientos de lluvia, raspones
function dirt(g, W, H, R, k, { drips = true } = {}) {
  for (let i = 0; i < 260 * k; i++) { const x = R() * W, y = R() * H, s = 4 + R() * 26 * (R() < 0.15 ? 2.5 : 1);
    const c = [[90, 70, 50], [70, 66, 58], [60, 72, 40], [40, 30, 24], [110, 96, 80]][Math.floor(R() * 5)];
    const gr = g.createRadialGradient(x, y, 0, x, y, s); gr.addColorStop(0, `rgba(${c},${0.28 + R() * 0.3})`); gr.addColorStop(1, `rgba(${c},0)`);
    g.fillStyle = gr; g.fillRect(x - s, y - s, 2 * s, 2 * s); }
  if (drips) for (let i = 0; i < 40 * k; i++) { const x = R() * W, y0 = R() * H * 0.5, L = 20 + R() * H * 0.5;
    const gr = g.createLinearGradient(0, y0, 0, y0 + L); gr.addColorStop(0, 'rgba(50,40,30,0.35)'); gr.addColorStop(1, 'rgba(50,40,30,0)');
    g.fillStyle = gr; g.fillRect(x, y0, 1.5 + R() * 3, L); }
  g.lineWidth = 1; for (let i = 0; i < 70 * k; i++) { g.strokeStyle = `rgba(${R() < 0.5 ? '255,250,240' : '40,30,20'},${0.25 + R() * 0.3})`;
    const x = R() * W, y = R() * H, a = R() * 6.3, L = 4 + R() * 18; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * L, y + Math.sin(a) * L); g.stroke(); }
  for (let i = 0; i < 6000 * k; i++) { g.fillStyle = `rgba(${R() < 0.5 ? '30,24,18' : '120,110,96'},${0.08 + R() * 0.15})`; g.fillRect(R() * W, R() * H, 1 + R() * 2, 1 + R() * 2); }
}

// telaraña: radios + espiral + velo
export function webTexture(seed = 1) {
  const R = rng(seed);
  const t = tex(512, 512, (g, W, H) => {
    g.clearRect(0, 0, W, H); const cx = W * (0.35 + R() * 0.3), cy = H * (0.35 + R() * 0.3);
    const gr = g.createRadialGradient(cx, cy, 0, cx, cy, W * 0.6); gr.addColorStop(0, 'rgba(230,230,235,0.22)'); gr.addColorStop(1, 'rgba(230,230,235,0)');
    g.fillStyle = gr; g.fillRect(0, 0, W, H);
    g.strokeStyle = 'rgba(245,245,250,0.85)'; g.lineWidth = 1.6; const n = 11 + Math.floor(R() * 6), A = [];
    for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2 + R() * 0.3; A.push(a); g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(a) * W, cy + Math.sin(a) * H); g.stroke(); }
    g.lineWidth = 1.2;
    for (let r = 10; r < W * 0.75; r += 9 + R() * 8) { g.beginPath();
      A.forEach((a, i) => { const rr = r * (0.9 + R() * 0.2), x = cx + Math.cos(a) * rr, y = cy + Math.sin(a) * rr; i ? g.lineTo(x, y) : g.moveTo(x, y); });
      g.closePath(); g.globalAlpha = R() < 0.18 ? 0.15 : 0.7; g.stroke(); g.globalAlpha = 1; }
    for (let i = 0; i < 9; i++) { g.strokeStyle = 'rgba(240,240,245,0.5)'; g.beginPath(); g.moveTo(R() * W, R() * H); g.quadraticCurveTo(R() * W, R() * H, R() * W, R() * H); g.stroke(); }
    g.fillStyle = 'rgba(40,36,30,0.6)'; for (let i = 0; i < 30; i++) g.fillRect(R() * W, R() * H, 2 + R() * 3, 2 + R() * 3);   // polvo y bichitos atrapados
  });
  return t;
}
const webMats = new Map();
export function telarana(w = 0.3, h = 0.3, seed = 1, curve = 0.25) {
  if (!webMats.has(seed % 5)) webMats.set(seed % 5, new THREE.MeshStandardMaterial({ map: webTexture(seed % 5 + 1), transparent: true, depthWrite: false, side: THREE.DoubleSide,
    roughness: 0.4, emissive: 0x404048, emissiveIntensity: 0.25, alphaTest: 0.02 }));
  const g = new THREE.PlaneGeometry(w, h, 8, 8); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) / w, y = p.getY(i) / h; p.setZ(i, -curve * Math.max(w, h) * (1 - 4 * x * x) * (1 - 4 * y * y) * 0.5); }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, webMats.get(seed % 5)); m.renderOrder = 2; return m;
}

// cordón de donde cuelga (cuelga del punto top hacia abajo una longitud len)
const ropeM = new THREE.MeshStandardMaterial({ color: 0x6a5a44, roughness: 0.95 });
export function cordon(len = 0.4, r = 0.004) { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, len, 5), ropeM); m.geometry.translate(0, -len / 2, 0); m.castShadow = true; return m; }

function capsule(len, r, m) { const g = new THREE.CapsuleGeometry(r, len, 4, 12); g.translate(0, -len / 2, 0); const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; return o; }

export function muneca({ seed = 1, skin, hair, hairCol, iris, missingEye = 0, missingArm = 0, missingLeg = 0, dress, dressCol, dirtK = 1,
  web = 0, scale = 1, bonnet = false, cracked = false } = {}) {
  const R = rng(seed * 7919 + 13);
  skin = skin ?? SKINS[seed % SKINS.length];
  hair = hair ?? ['rubio', 'cafe', 'negro', 'rubio', 'rojizo', 'ralo', 'calva'][seed % 7];
  hairCol = hairCol ?? HAIRS[hair] ?? HAIRS.rubio;
  iris = iris ?? IRIS[seed % IRIS.length];
  dressCol = dressCol ?? dress ?? [0xd8a0b0, 0xa8c0d8, 0xf0e8d8, 0xe0c890, 0xb8d0a0, 0xc8a0d0][seed % 6];
  const root = new THREE.Group(); root.scale.setScalar(scale);

  // ---- texturas: cara pintada + suciedad (cabeza) y vinil sucio (cuerpo)
  const headTex = tex(1024, 512, (g, W, H) => {
    g.fillStyle = hex(skin); g.fillRect(0, 0, W, H);
    const fx = W * 0.25;
    for (const s of [-1, 1]) { const x = fx + s * W * 0.075, y = H * 0.565;     // chapitas despintadas
      const gr = g.createRadialGradient(x, y, 0, x, y, 46); gr.addColorStop(0, 'rgba(220,110,110,0.45)'); gr.addColorStop(1, 'rgba(220,110,110,0)'); g.fillStyle = gr; g.fillRect(x - 50, y - 50, 100, 100);
      g.strokeStyle = 'rgba(110,70,50,0.75)'; g.lineWidth = 5; g.beginPath(); g.ellipse(fx + s * W * 0.06, H * 0.385, 26, 9, 0, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); } // cejas pintadas
    // labios pintados (la boca 3D va encima)
    g.fillStyle = 'rgba(190,80,90,0.8)'; g.beginPath(); g.ellipse(fx, H * 0.648, 20, 11, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = 'rgba(150,120,100,0.5)'; g.beginPath(); g.ellipse(fx, H * 0.565, 7, 5, 0, 0, Math.PI * 2); g.fill();          // naricita
    dirt(g, W, H, R, 1.0 * dirtK);
    if (cracked) { g.strokeStyle = 'rgba(30,20,16,0.9)'; g.lineWidth = 2.5; let x = fx + 60, y = H * 0.2; g.beginPath(); g.moveTo(x, y);
      for (let i = 0; i < 9; i++) { x += (R() - 0.6) * 30; y += 14 + R() * 12; g.lineTo(x, y); } g.stroke(); }
  });
  const bodyTex = tex(512, 512, (g, W, H) => { g.fillStyle = hex(skin); g.fillRect(0, 0, W, H); dirt(g, W, H, R, 1.3 * dirtK); });
  bodyTex.wrapS = bodyTex.wrapT = THREE.RepeatWrapping;
  const vinyl = (map) => new THREE.MeshPhysicalMaterial({ color: 0xffffff, map, roughness: 0.62, clearcoat: 0.12, clearcoatRoughness: 0.6 });
  const headM = vinyl(headTex), bodyM = vinyl(bodyTex);

  // ---- cabeza
  const neck = new THREE.Group(); root.add(neck);
  const head = new THREE.Group(); head.position.y = 0.01; neck.add(head);
  const hmesh = new THREE.Mesh(new THREE.SphereGeometry(HR, 48, 32), headM); hmesh.position.y = HR * 0.88; hmesh.scale.set(1, 1.04, 0.96);
  hmesh.castShadow = hmesh.receiveShadow = true; head.add(hmesh);
  const onHead = (x, y, z, k = 1.0) => new THREE.Vector3(x, y, z).normalize().multiply(new THREE.Vector3(HR, HR * 1.04, HR * 0.96)).multiplyScalar(k).add(hmesh.position);
  // ojos de vidrio con párpado
  const eyesArr = [], irisMats = [], glassM = new THREE.MeshPhysicalMaterial({ color: 0xf2eee6, roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.05, emissive: 0xffffff, emissiveIntensity: 0 });
  const lidM = vinyl(bodyTex), lashM = new THREE.MeshStandardMaterial({ color: 0x1a120e, roughness: 0.8 });
  for (const s of [-1, 1]) {
    const pos = onHead(s * 0.36, 0.03, 0.93, 0.86);
    const eg = new THREE.Group(); eg.position.copy(pos); eg.lookAt(pos.clone().add(new THREE.Vector3(s * 0.12, 0.02, 1))); head.add(eg);
    if (missingEye === s) {                                   // cuenca vacía: hueco negro
      const hole = new THREE.Mesh(new THREE.SphereGeometry(0.019, 16, 12), new THREE.MeshBasicMaterial({ color: 0x060404 })); hole.position.z = 0.004; hole.scale.z = 0.5; eg.add(hole);
      const rim = new THREE.Mesh(new THREE.TorusGeometry(0.019, 0.0035, 8, 24), new THREE.MeshStandardMaterial({ color: 0x5a4a40, roughness: 0.9 })); rim.position.z = 0.008; eg.add(rim);
      eyesArr.push(null); continue; }
    const ball = new THREE.Mesh(new THREE.SphereGeometry(0.02, 24, 16), glassM); eg.add(ball);
    const im = new THREE.MeshPhysicalMaterial({ color: iris, roughness: 0.15, clearcoat: 1, emissive: iris, emissiveIntensity: 0 }); irisMats.push(im);
    const ir = new THREE.Mesh(new THREE.CircleGeometry(0.0115, 24), im); ir.position.z = 0.0196; eg.add(ir);
    const pu = new THREE.Mesh(new THREE.CircleGeometry(0.0052, 16), new THREE.MeshBasicMaterial({ color: 0x050404 })); pu.position.z = 0.0199; eg.add(pu);
    const hl = new THREE.Mesh(new THREE.CircleGeometry(0.0022, 8), new THREE.MeshBasicMaterial({ color: 0xffffff })); hl.position.set(0.004, 0.004, 0.0201); eg.add(hl);
    const lid = new THREE.Group(); eg.add(lid);
    const lm = new THREE.Mesh(new THREE.SphereGeometry(0.0222, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), lidM); lid.add(lm);
    const lash = new THREE.Mesh(new THREE.TorusGeometry(0.0222, 0.0016, 4, 24), lashM); lash.rotation.x = Math.PI / 2; lid.add(lash);
    for (let i = -3; i <= 3; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.0006, 0.0009, 0.008, 3), lashM); const a = Math.PI / 2 + i * 0.25;
      l.position.set(Math.cos(a) * 0.0225, 0, Math.sin(a) * 0.0225); l.rotation.set(Math.sin(a) * 0.9, 0, -Math.cos(a) * 0.9); lid.add(l); }
    eyesArr.push({ eg, lid, ball });
  }
  // boca 3D que se abre un poco
  const mouthG = new THREE.Group(); { const mp = onHead(0, -0.47, 0.88, 1.0); mouthG.position.copy(mp); mouthG.lookAt(mp.clone().add(new THREE.Vector3(0, -0.35, 1))); head.add(mouthG); }
  const mouthHole = new THREE.Mesh(new THREE.CircleGeometry(0.011, 20), new THREE.MeshBasicMaterial({ color: 0x1a0606 })); mouthHole.position.z = 0.0015; mouthG.add(mouthHole);
  const teeth = new THREE.Mesh(new THREE.PlaneGeometry(0.009, 0.003), new THREE.MeshBasicMaterial({ color: 0xd8d0c0 })); teeth.position.set(0, 0.006, 0.0018); mouthG.add(teeth);
  const lipM = new THREE.MeshStandardMaterial({ color: 0xa8505a, roughness: 0.5 });
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.0115, 0.0028, 8, 24), lipM); lip.position.z = 0.0012; mouthG.add(lip);

  // cabello enredado
  let hairG = null;
  if (hair !== 'calva') {
    hairG = new THREE.Group(); head.add(hairG);
    const hm = new THREE.MeshStandardMaterial({ color: hairCol, roughness: 0.9, map: tex(256, 256, (g, W, H) => { g.fillStyle = '#c8c8c8'; g.fillRect(0, 0, W, H);
      for (let i = 0; i < 900; i++) { g.strokeStyle = `rgba(${R() < 0.5 ? '60,60,60' : '255,255,255'},${0.2 + R() * 0.3})`; g.lineWidth = 1 + R() * 2; const x = R() * W; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + (R() - 0.5) * 60, H * 0.3, x + (R() - 0.5) * 60, H * 0.7, x + (R() - 0.5) * 40, H); g.stroke(); }
      dirt(g, W, H, R, 0.6, { drips: false }); }) });
    const ralo = hair === 'ralo';
    if (!ralo) { const cap = new THREE.Mesh(new THREE.SphereGeometry(HR * 1.06, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.62), hm);
      cap.position.copy(hmesh.position); cap.rotation.x = -0.55; cap.scale.set(1.02, 1.02, 1.0); cap.castShadow = true; hairG.add(cap); }
    else { for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(HR * 0.45, 12, 8), hm); c.position.copy(onHead((R() - 0.5) * 1.4, 0.5 + R() * 0.5, -0.2 - R() * 0.8, 0.98)); c.scale.set(1, 0.35, 1); c.lookAt(hmesh.position); hairG.add(c); } }
    const geos = [], N = ralo ? 45 : 150;
    for (let i = 0; i < N; i++) {
      const a = (R() - 0.5) * Math.PI * 1.6 + Math.PI, el = 0.1 + R() * 0.9;                 // raíz en lados y nuca
      const p0 = onHead(Math.sin(a) * Math.cos(el * 0.9), Math.sin(el * 0.9) * 0.9 + 0.05, Math.cos(a) * Math.cos(el * 0.9), 1.03);
      const L = 0.08 + R() * (hair === 'negro' || hair === 'rubio' ? 0.17 : 0.11), pts = [p0];
      const out = p0.clone().sub(hmesh.position).setY(0).normalize();
      let p = p0.clone();
      for (let k = 1; k <= 5; k++) { p = p.clone().add(new THREE.Vector3(out.x * 0.012 + (R() - 0.5) * 0.03, -L / 5, out.z * 0.012 + (R() - 0.5) * 0.03)); pts.push(p); }
      if (R() < 0.25) pts.push(p.clone().add(new THREE.Vector3((R() - 0.5) * 0.05, 0.03 + R() * 0.03, (R() - 0.5) * 0.05)));   // pelo que se levanta (enredado)
      geos.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 12, 0.0012 + R() * 0.0024, 3, false));
    }
    const strands = new THREE.Mesh(mergeGeometries(geos), hm); strands.castShadow = true; hairG.add(strands);
    // fleco tieso al frente
    if (!ralo) { const fg = [];                             // fleco ralo y despeinado
      for (let i = 0; i < 26; i++) { const x = (R() - 0.5) * 0.75, p0 = onHead(x, 0.66, 0.5, 1.02), p1 = onHead(x * 1.1 + (R() - 0.5) * 0.25, 0.36 + R() * 0.12, 0.88, 1.05);
        fg.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([p0, p0.clone().lerp(p1, 0.5).add(new THREE.Vector3((R() - 0.5) * 0.01, 0.006, 0.012)), p1]), 6, 0.0014 + R() * 0.0016, 3)); }
      hairG.add(new THREE.Mesh(mergeGeometries(fg), hm)); }
  }
  if (bonnet) {                                               // gorrito de tela viejo
    const bm = new THREE.MeshStandardMaterial({ color: dressCol, roughness: 0.95, side: THREE.DoubleSide });
    const b = new THREE.Mesh(new THREE.SphereGeometry(HR * 1.12, 28, 14, 0, Math.PI * 2, 0, Math.PI * 0.55), bm); b.position.copy(hmesh.position); b.rotation.x = -0.75; head.add(b); }

  // ---- cuerpo
  const torso = capsule(0.07, 0.058, bodyM); torso.position.y = -0.03; root.add(torso);
  const dressTex = tex(512, 512, (g, W, H) => { g.fillStyle = hex(dressCol); g.fillRect(0, 0, W, H);
    for (let i = 0; i < 140; i++) { g.fillStyle = `rgba(255,255,255,${0.15 + R() * 0.2})`; const x = R() * W, y = R() * H; g.beginPath(); for (let k = 0; k < 5; k++) { const a = k / 5 * 6.28; g.ellipse(x + Math.cos(a) * 5, y + Math.sin(a) * 5, 3.5, 2.5, a, 0, 7); } g.fill(); }  // florecitas desteñidas
    dirt(g, W, H, R, 1.6 * dirtK);
    g.fillStyle = 'rgba(30,24,18,0.5)'; g.fillRect(0, H * 0.9, W, H * 0.1); });
  const dressM = new THREE.MeshStandardMaterial({ map: dressTex, roughness: 0.95, side: THREE.DoubleSide });
  const prof = [[0.03, 0.0], [0.062, -0.02], [0.066, -0.06], [0.072, -0.1], [0.1, -0.16], [0.125, -0.2], [0.135, -0.225]].map(([x, y]) => new THREE.Vector2(x, y));
  const dg = new THREE.LatheGeometry(prof, 40);
  { const p = dg.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i); if (y < -0.2) { const a = Math.atan2(p.getZ(i), p.getX(i));
      p.setY(i, y + (Math.abs(Math.sin(a * 7 + seed)) * 0.03 + Math.abs(Math.sin(a * 3.3 + seed * 2)) * 0.02) * ((y + 0.2) / -0.025)); } }   // dobladillo roto
    dg.computeVertexNormals(); }
  const dressMesh = new THREE.Mesh(dg, dressM); dressMesh.castShadow = dressMesh.receiveShadow = true; root.add(dressMesh);
  const collar = new THREE.Mesh(new THREE.TorusGeometry(0.04, 0.009, 6, 24), new THREE.MeshStandardMaterial({ color: 0xe8e0d0, map: dressTex, roughness: 0.95 })); collar.rotation.x = Math.PI / 2; collar.position.y = -0.005; root.add(collar);
  const limbs = {};
  const arm = (s) => { const sh = new THREE.Group(); sh.position.set(s * 0.066, -0.035, 0); root.add(sh);
    const sleeve = new THREE.Mesh(new THREE.SphereGeometry(0.03, 14, 10), dressM); sleeve.scale.set(1, 1.1, 1); sh.add(sleeve);
    if (missingArm === s) { const hole = new THREE.Mesh(new THREE.CircleGeometry(0.014, 14), new THREE.MeshBasicMaterial({ color: 0x0a0606 })); hole.position.set(s * 0.024, -0.012, 0); hole.rotation.y = s * Math.PI / 2; sh.add(hole); return sh; }
    const a = capsule(0.085, 0.019, bodyM); sh.add(a);
    const hnd = new THREE.Mesh(new THREE.SphereGeometry(0.023, 14, 10), bodyM); hnd.position.y = -0.105; hnd.scale.set(0.9, 1.05, 0.7); hnd.castShadow = true; sh.add(hnd);
    for (let k = 0; k < 4; k++) { const f = capsule(0.008, 0.005, bodyM); f.position.set((k - 1.5) * 0.008, -0.118, 0.005); sh.add(f); }
    sh.hand = hnd; return sh; };
  const leg = (s) => { const hp = new THREE.Group(); hp.position.set(s * 0.038, -0.17, 0); root.add(hp);
    if (missingLeg === s) return hp;
    const l = capsule(0.11, 0.026, bodyM); hp.add(l);
    const foot = new THREE.Mesh(new THREE.SphereGeometry(0.03, 14, 10), new THREE.MeshStandardMaterial({ color: [0xb83a3a, 0xe8e0d0, 0x2a2a2a][seed % 3], roughness: 0.7, map: bodyTex }));
    foot.position.set(0, -0.15, 0.012); foot.scale.set(0.85, 0.7, 1.35); foot.castShadow = true; hp.add(foot); return hp; };
  limbs.armL = arm(1); limbs.armR = arm(-1); limbs.legL = leg(1); limbs.legR = leg(-1);

  // telarañas pegadas a la muñeca
  const webs = new THREE.Group(); root.add(webs);
  if (web > 0) {
    const w1 = telarana(0.22, 0.2, seed, 0.3); w1.position.set(0.07, 0.16, -0.02); w1.rotation.set(-0.3, 0.9, 0.2); webs.add(w1);
    const w2 = telarana(0.16, 0.2, seed + 1, 0.2); w2.position.set(-0.09, -0.03, 0.02); w2.rotation.set(0, -0.8, 0.3); webs.add(w2);
    if (web > 0.5) { const w3 = telarana(0.2, 0.14, seed + 2, 0.35); w3.position.set(0, 0.2, 0.03); w3.rotation.set(-1.1, 0, 0); webs.add(w3);
      const w4 = telarana(0.14, 0.18, seed + 3, 0.2); w4.position.set(0.04, 0.06, 0.09); w4.rotation.set(0, 0.2, 0); webs.add(w4); }
  }

  // ---- API
  let EY = 1, GL = 0;
  function eyes(open = 1) { EY = open; for (const e of eyesArr) if (e) e.lid.rotation.x = THREE.MathUtils.lerp(1.62, -0.5, open); }
  function glow(k = 0) { GL = k; for (const m of irisMats) { m.emissiveIntensity = 2.6 * k; } glassM.emissiveIntensity = 0.25 * k; }
  function mouth(k = 0) { mouthHole.scale.set(0.55 + 0.25 * k, 0.25 + 1.05 * k, 1); lip.scale.set(1 + 0.2 * k, 0.6 + 0.9 * k, 1); teeth.visible = k > 0.25; teeth.position.y = 0.002 + 0.008 * k; }
  function pose({ headX = 0, headY = 0, headZ = 0, armL = [0.15, 0.25], armR = [0.15, 0.25], legL = [0.05, 0.08], legR = [0.05, 0.08], body = 0 } = {}) {
    head.rotation.set(headX, headY, headZ, 'YXZ');
    limbs.armL.rotation.set(-armL[0], 0, armL[1]); limbs.armR.rotation.set(-armR[0], 0, -armR[1]);
    limbs.legL.rotation.set(-legL[0], 0, legL[1]); limbs.legR.rotation.set(-legR[0], 0, -legR[1]);
    root.rotation.z = body;
  }
  eyes(1); glow(0); mouth(0); pose();
  const hangPoint = new THREE.Vector3(0, 0.01 + HR * 0.88 + HR * 1.05, 0);
  return { root, head, neck, limbs, eyes, glow, mouth, pose, hangPoint, seed, webs, hair: hairG,
    headPos() { return hmesh.getWorldPosition(new THREE.Vector3()); },
    eyePos() { const e = eyesArr.find(x => x); return (e ? e.eg : hmesh).getWorldPosition(new THREE.Vector3()); } };
}

// ------------------------------------------------------------------ muñecas de fondo (muchas): prototipos baratos instanciados
// muñecaLite: geometrías fusionadas por material (piel / ropa / pelo / ojos) para usar en InstancedMesh.
export function dollProtos(n = 10, seed0 = 100) {
  const protos = [];
  for (let k = 0; k < n; k++) {
    const R = rng(seed0 + k * 31);
    const parts = { skin: [], dress: [], hair: [], dark: [], eye: [] };
    const hs = 0.08 + R() * 0.015;
    const head = new THREE.SphereGeometry(hs, 16, 12); head.translate(0, hs * 0.9, 0); parts.skin.push(head);
    const tor = new THREE.CapsuleGeometry(0.055, 0.06, 3, 8); tor.translate(0, -0.06, 0); parts.skin.push(tor);
    const lathe = new THREE.LatheGeometry([[0.03, 0], [0.065, -0.05], [0.1, -0.15], [0.13, -0.22]].map(([x, y]) => new THREE.Vector2(x, y)), 14); parts.dress.push(lathe);
    const miss = R() < 0.35 ? (R() < 0.5 ? -1 : 1) : 0;
    for (const s of [-1, 1]) {
      if (miss !== s) { const a = new THREE.CapsuleGeometry(0.019, 0.09, 3, 6); a.translate(0, -0.06, 0); a.rotateZ(s * (0.2 + R() * 0.9)); a.translate(s * 0.066, -0.035, 0); parts.skin.push(a); }
      if (R() > 0.12) { const l = new THREE.CapsuleGeometry(0.025, 0.1, 3, 6); l.translate(s * 0.038, -0.27, 0); parts.skin.push(l); }
      const missEye = R() < 0.25;
      const e = new THREE.SphereGeometry(0.019, 10, 8); e.translate(s * 0.03, hs * 0.92, hs * 0.82); (missEye ? parts.dark : parts.eye).push(e);
      if (!missEye) { const p = new THREE.SphereGeometry(0.009, 8, 6); p.translate(s * 0.031, hs * 0.92, hs * 0.82 + 0.014); parts.dark.push(p); }
    }
    const m = new THREE.SphereGeometry(0.009, 8, 6); m.scale(1, 0.6, 0.5); m.translate(0, hs * 0.48, hs * 0.92); parts.dark.push(m);
    const hk = R();
    if (hk < 0.8) { const cap = new THREE.SphereGeometry(hs * 1.07, 14, 8, 0, Math.PI * 2, 0, Math.PI * (0.5 + R() * 0.25)); cap.rotateX(-0.5); cap.translate(0, hs * 0.9, 0); parts.hair.push(cap);
      for (let i = 0; i < 6; i++) { const a = Math.PI + (R() - 0.5) * 2.6; const L = 0.06 + R() * 0.14; const s = new THREE.CylinderGeometry(0.008, 0.003, L, 4);
        s.translate(0, -L / 2, 0); s.rotateZ((R() - 0.5) * 0.6); s.translate(Math.sin(a) * hs * 0.95, hs * 0.9, Math.cos(a) * hs * 0.95); parts.hair.push(s); } }
    const out = {};
    for (const [k2, arr] of Object.entries(parts)) if (arr.length) out[k2] = mergeGeometries(arr.map(g => g.index ? g.toNonIndexed() : g));
    out.skinCol = SKINS[k % SKINS.length]; out.dressCol = [0xd8a0b0, 0xa8c0d8, 0xf0e8d8, 0xe0c890, 0xb8d0a0, 0xc8a0d0, 0x8a6a7a, 0x9aa0a8][k % 8];
    out.hairCol = Object.values(HAIRS)[k % 5];
    protos.push(out);
  }
  return protos;
}
// muchas muñecas colgadas: list = [{p: Vector3 (punto de cuelgue), ry, rz, s, k (prototipo), len (largo del cordón)}]
export function dollCrowd(list, protos) {
  const g = new THREE.Group();
  const dirtT = tex(256, 256, (c, W, H) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H); dirt(c, W, H, rng(9), 1.5); }); dirtT.wrapS = dirtT.wrapT = THREE.RepeatWrapping;
  const M = {}, cache = {};
  const mk = (key, col, o = {}) => cache[key + col] ?? (cache[key + col] = new THREE.MeshStandardMaterial({ color: col, roughness: 0.75, map: dirtT, ...o }));
  const byK = new Map(); list.forEach(d => { if (!byK.has(d.k)) byK.set(d.k, []); byK.get(d.k).push(d); });
  for (const ds of byK.values()) ds.sort((a, b) => (a.o ?? 0) - (b.o ?? 0));     // orden de aparición (años)
  const eraIMs = [];
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), sc = new THREE.Vector3(), pos = new THREE.Vector3();
  const ropes = [];
  for (const [k, ds] of byK) {
    const P = protos[k % protos.length];
    const mats = { skin: mk('skin', P.skinCol), dress: mk('dress', P.dressCol, { roughness: 0.95 }), hair: mk('hair', P.hairCol, { roughness: 0.9 }),
      dark: new THREE.MeshBasicMaterial({ color: 0x0a0606 }), eye: mk('eye', 0xf0ece4, { roughness: 0.15 }) };
    for (const part of ['skin', 'dress', 'hair', 'dark', 'eye']) {
      if (!P[part]) continue;
      const im = new THREE.InstancedMesh(P[part], mats[part], ds.length); im.castShadow = part !== 'dark' && part !== 'eye'; im.receiveShadow = true;
      ds.forEach((d, i) => { const top = 0.185 * d.s; pos.set(d.p.x, d.p.y - (d.len ?? 0.2) - top, d.p.z); e.set(d.rx ?? 0, d.ry ?? 0, d.rz ?? 0); q.setFromEuler(e); sc.setScalar(d.s);
        m4.compose(pos, q, sc); im.setMatrixAt(i, m4); });
      im.instanceMatrix.needsUpdate = true; g.add(im); eraIMs.push([im, ds.map(d => d.o ?? 0)]);
    }
    for (const d of ds) if ((d.len ?? 0.2) > 0.01) ropes.push(d);
  }
  if (ropes.length) { const rg = new THREE.CylinderGeometry(0.004, 0.004, 1, 4); rg.translate(0, -0.5, 0);
    ropes.sort((a, b) => (a.o ?? 0) - (b.o ?? 0));
    const im = new THREE.InstancedMesh(rg, ropeM, ropes.length);
    ropes.forEach((d, i) => { m4.compose(d.p, new THREE.Quaternion(), new THREE.Vector3(1, d.len ?? 0.2, 1)); im.setMatrixAt(i, m4); }); g.add(im); eraIMs.push([im, ropes.map(d => d.o ?? 0)]); }
  // setEra(k): muestra sólo las muñecas con orden <= k (los árboles se llenan con los años)
  g.setEra = (k) => { for (const [im, os] of eraIMs) { let n = 0; while (n < os.length && os[n] <= k) n++; im.count = n; } };
  return g;
}
