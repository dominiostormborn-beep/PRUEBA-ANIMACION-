// Piezas comunes de los escenarios de "El Chupacabras": cielos por hora del día, suelo, cercas de madera, casas de
// madera con techo de zinc, palmas, cañaveral, maleza, magueyes, molino de viento y estrellas.
import { THREE, rng, canvasTex, skyDome, envFromSky, moonDisc } from '/engine3d/lib/kit.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...o });
const shadowAll = (g) => { g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };

// ------------------------------------------------------------------ cielo, sol/luna, niebla por hora del día
// todas las horas son legibles: la noche es azul con luna (nunca negra)
export function ambiente(ctx, TODS, { shadowBox = 16 } = {}) {
  const { scene } = ctx;
  const sky = skyDome([0x141c3c, 0x4a3a62, 0xd8784a]); scene.add(sky);
  scene.fog = new THREE.FogExp2(0x22304e, 0.02);
  const sun = new THREE.DirectionalLight(0xffffff, 2); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -shadowBox, right: shadowBox, top: shadowBox, bottom: -shadowBox, near: 1, far: 260 });
  sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.03; scene.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight(0x9aa0c8, 0x3a3a2a, 0.8); scene.add(hemi);
  const moonDir = V(-0.35, 0.35, -1).normalize();
  const moon = moonDisc(moonDir, { dist: 800, r: 24 }); scene.add(moon);
  const env = new Map(); let cur = null; const aim = V();
  const A = { sky, sun, hemi, moon, cur: null,
    set(name) {
      if (name === cur) return; cur = name; A.cur = name; const T = TODS[name]; const u = sky.material.uniforms;
      u.cTop.value.set(T.sky[0]); u.cMid.value.set(T.sky[1]); u.cHor.value.set(T.sky[2]); u.sunDir.value.copy(T.dir); u.sunCol.value.set(T.sunCol);
      sun.color.set(T.light); sun.intensity = T.I; hemi.color.set(T.hemi[0]); hemi.groundColor.set(T.hemi[1]); hemi.intensity = T.hemi[2];
      scene.fog.color.set(T.fog[0]); scene.fog.density = T.fog[1]; moon.visible = !!T.moon;
      if (!env.has(name)) env.set(name, envFromSky(ctx.renderer, sky));
      scene.environment = env.get(name); A.aim(aim); if (T.on) T.on();
    },
    aim(p) { aim.copy(p); const d = TODS[cur]?.dir ?? V(0, 1, 0); sun.target.position.copy(p); sun.position.copy(p).addScaledVector(d, 100); sun.target.updateMatrixWorld(); } };
  return A;
}

// ------------------------------------------------------------------ texturas
export function noiseTex(seed, base, spots, rep, n = 9000, big = 400) {
  const r = rng(seed);
  const t = canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let i = 0; i < n; i++) { g.fillStyle = spots[Math.floor(r() * spots.length)]; const s = 1 + r() * (i < big ? 26 : 4);
      g.globalAlpha = i < big ? 0.13 : 0.5; g.beginPath(); g.ellipse(r() * w, r() * h, s, s * (0.5 + r() * 0.6), r() * 3, 0, 7); g.fill(); }
    g.globalAlpha = 1; });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); return t;
}
export function plankTex(seed, base = '#6a5038', painted = null) {
  const r = rng(seed);
  const t = canvasTex(256, 512, (g, W, H) => { g.fillStyle = painted || base; g.fillRect(0, 0, W, H);
    const n = 6; for (let i = 0; i < n; i++) { const x = i * W / n; g.fillStyle = `rgba(0,0,0,${0.05 + r() * 0.1})`; g.fillRect(x, 0, W / n, H);
      g.fillStyle = 'rgba(20,12,8,0.55)'; g.fillRect(x, 0, 3, H); }
    for (let i = 0; i < 70; i++) { g.strokeStyle = `rgba(${r() < 0.5 ? '30,20,12' : '255,240,220'},${0.06 + r() * 0.12})`; g.lineWidth = 1 + r() * 2; const x = r() * W;
      g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + (r() - 0.5) * 16, H * 0.3, x + (r() - 0.5) * 16, H * 0.7, x, H); g.stroke(); }
    if (painted) for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(110,80,60,${0.2 + r() * 0.4})`; g.beginPath(); g.ellipse(r() * W, r() * H, 2 + r() * 8, 1 + r() * 4, r() * 3, 0, 7); g.fill(); } });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
// lámina de zinc acanalada y algo oxidada
export function zincTex(seed = 5) {
  const r = rng(seed);
  const t = canvasTex(512, 512, (g, W, H) => { g.fillStyle = '#8a8e92'; g.fillRect(0, 0, W, H);
    for (let x = 0; x < W; x += 16) { const gr = g.createLinearGradient(x, 0, x + 16, 0); gr.addColorStop(0, 'rgba(255,255,255,0.22)'); gr.addColorStop(0.5, 'rgba(0,0,0,0.2)'); gr.addColorStop(1, 'rgba(255,255,255,0.22)'); g.fillStyle = gr; g.fillRect(x, 0, 16, H); }
    for (let i = 0; i < 60; i++) { const x = r() * W, y = r() * H, s = 10 + r() * 60; const gr = g.createRadialGradient(x, y, 0, x, y, s);
      gr.addColorStop(0, 'rgba(150,70,30,0.55)'); gr.addColorStop(1, 'rgba(150,70,30,0)'); g.fillStyle = gr; g.fillRect(x - s, y - s, 2 * s, 2 * s); }
    g.fillStyle = 'rgba(40,30,25,0.5)'; for (let y = 0; y < H; y += 128) g.fillRect(0, y, W, 3); });
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

// ------------------------------------------------------------------ suelo
export function suelo(scene, { size = 260, color = '#5a6a34', spots = ['#3a4a22', '#6a7a3a', '#7a6a44', '#4a5a2a'], rep = 40, seed = 3 } = {}) {
  const g = new THREE.Mesh(new THREE.PlaneGeometry(size, size), M(0xffffff, { map: noiseTex(seed, color, spots, [rep, rep]), roughness: 0.95 }));
  g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g); return g;
}
export function parche(scene, x, z, w, d, color = '#6a5438', spots = ['#4a3a28', '#7a6448', '#5a4a30'], seed = 9) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), M(0xffffff, { map: noiseTex(seed, color, spots, [w / 6, d / 6]), roughness: 1, transparent: false }));
  m.rotation.x = -Math.PI / 2; m.position.set(x, 0.01, z); m.receiveShadow = true; scene.add(m); return m;
}

// ------------------------------------------------------------------ cercas de madera (postes + travesaños)
export function cerca(pts, { h = 1.1, rails = [0.45, 0.85], post = 0.06, color = 0x6a5038, gaps = [], seed = 2, wire = false } = {}) {
  const R = rng(seed); const g = new THREE.Group();
  const wm = M(0xffffff, { map: plankTex(seed, '#' + new THREE.Color(color).getHexString()), roughness: 0.9 });
  for (let i = 0; i < pts.length - 1; i++) {
    const a = V(pts[i][0], 0, pts[i][1]), b = V(pts[i + 1][0], 0, pts[i + 1][1]); const L = a.distanceTo(b);
    const n = Math.max(1, Math.round(L / 1.6));
    for (let k = 0; k <= n; k++) { if (k === n && i < pts.length - 2) continue;
      const p = a.clone().lerp(b, k / n); const pm = new THREE.Mesh(new THREE.CylinderGeometry(post, post * 1.15, h + R() * 0.1, 7), wm);
      pm.position.set(p.x, (h) / 2, p.z); pm.rotation.set((R() - 0.5) * 0.06, R() * 3, (R() - 0.5) * 0.06); g.add(pm); }
    const mid = a.clone().lerp(b, 0.5), ang = Math.atan2(b.x - a.x, b.z - a.z);
    if (gaps.includes(i)) continue;
    for (const y of rails) {
      if (wire) { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, L, 4), M(0x8a8a8a, { metalness: 0.7, roughness: 0.4 })); w.rotation.set(Math.PI / 2, 0, 0); w.rotation.y = ang;
        w.position.set(mid.x, y, mid.z); w.rotation.order = 'YXZ'; w.rotation.set(Math.PI / 2, ang, 0); g.add(w); continue; }
      const r = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.1, L + 0.1), wm); r.position.set(mid.x, y + (R() - 0.5) * 0.04, mid.z); r.rotation.y = ang; r.rotation.z = (R() - 0.5) * 0.03; g.add(r); }
  }
  return shadowAll(g);
}

// ------------------------------------------------------------------ casa de madera con techo de zinc (puerta en +z local)
export function casa({ w = 5, d = 4, h = 2.6, color = '#3a8aa8', trim = 0xf4ecd8, door = 0x8a3a2a, seed = 4, lit = true, stilts = 0.5, porch = true } = {}) {
  const g = new THREE.Group();
  const wt = plankTex(seed, '#6a5038', color); wt.repeat.set(w / 2.2, 1);
  const wm = M(0xffffff, { map: wt, roughness: 0.85 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), wm); body.position.y = stilts + h / 2; g.add(body);
  const tm = M(trim, { roughness: 0.7 });
  for (const [x, z, sx, sz] of [[0, d / 2 + 0.02, w + 0.1, 0.06], [0, -d / 2 - 0.02, w + 0.1, 0.06]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(sx, 0.12, sz), tm); b.position.set(x, stilts + h, z); g.add(b);
    const b2 = new THREE.Mesh(new THREE.BoxGeometry(sx, 0.1, sz), tm); b2.position.set(x, stilts + 0.05, z); g.add(b2); }
  // pilotes
  const pm = M(0x4a3a2a);
  for (const x of [-w / 2 + 0.2, 0, w / 2 - 0.2]) for (const z of [-d / 2 + 0.2, d / 2 - 0.2]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.18, stilts, 0.18), pm); p.position.set(x, stilts / 2, z); g.add(p); }
  // techo de zinc a dos aguas
  const zt = zincTex(seed); zt.repeat.set(w / 1.2, 1);
  const zm = M(0xffffff, { map: zt, metalness: 0.55, roughness: 0.45, side: THREE.DoubleSide });
  const rh = 0.9, half = d / 2 + 0.45, sl = Math.hypot(half, rh);
  for (const s of [-1, 1]) { const corr = new THREE.PlaneGeometry(w + 0.6, sl, 60, 1); const p = corr.attributes.position;
    for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 40) * 0.012); corr.computeVertexNormals();
    const r = new THREE.Mesh(corr, zm); r.position.set(0, stilts + h + rh / 2, s * half / 2); r.rotation.x = -s * Math.atan2(half, rh); g.add(r); }
  for (const s of [-1, 1]) { const tri = new THREE.Shape(); tri.moveTo(-d / 2, 0); tri.lineTo(d / 2, 0); tri.lineTo(0, rh); const tg = new THREE.ShapeGeometry(tri);
    const tr = new THREE.Mesh(tg, wm); tr.rotation.y = Math.PI / 2; tr.position.set(s * w / 2, stilts + h, 0); if (s < 0) tr.rotation.y = -Math.PI / 2; g.add(tr); }
  // puerta y ventanas con persianas de madera
  const dm = M(0xffffff, { map: plankTex(seed + 1, '#6a5038', '#' + new THREE.Color(door).getHexString()) });
  const dr = new THREE.Group(); dr.position.set(-0.45, stilts, d / 2 + 0.03); g.add(dr);
  const dp = new THREE.Mesh(new THREE.BoxGeometry(0.9, 1.95, 0.05), dm); dp.position.set(0.45, 0.975, 0); dr.add(dp);
  const doorIn = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.95), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffb060, emissiveIntensity: lit ? 0.8 : 0.05 }));
  doorIn.position.set(0, stilts + 0.975, d / 2 + 0.01); g.add(doorIn);
  const wins = [];
  for (const x of [-w * 0.3, w * 0.3]) { const wg = new THREE.Group(); wg.position.set(x, stilts + 1.45, d / 2 + 0.03); g.add(wg);
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(0.75, 0.75), new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffb860, emissiveIntensity: lit ? 1.5 : 0 })); wg.add(glow); wins.push(glow);
    const fr = new THREE.Mesh(new THREE.BoxGeometry(0.88, 0.88, 0.04), tm); fr.position.z = -0.01; wg.add(fr); glow.position.z = 0.02;
    for (const s of [-1, 1]) { const sh = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.8, 0.03), dm); sh.position.set(s * 0.62, 0, 0.03); sh.rotation.y = s * 0.3; wg.add(sh); } }
  if (porch) { const pf = new THREE.Mesh(new THREE.BoxGeometry(w, 0.08, 1.3), M(0xffffff, { map: plankTex(seed + 2, '#7a5e40') })); pf.position.set(0, stilts, d / 2 + 0.65); g.add(pf);
    for (let i = 0; i < 3; i++) { const st = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.06, 0.3), pm); st.position.set(-0.45, stilts - (i + 1) * stilts / 3.2, d / 2 + 1.4 + i * 0.25); g.add(st); }
    for (const x of [-w / 2 + 0.1, w / 2 - 0.1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.1, h, 0.1), tm); p.position.set(x, stilts + h / 2, d / 2 + 1.25); g.add(p); }
    const pr = new THREE.Mesh(new THREE.PlaneGeometry(w + 0.4, 1.5), zm); pr.position.set(0, stilts + h - 0.05, d / 2 + 0.7); pr.rotation.x = -Math.PI / 2 + 0.25; g.add(pr); }
  const light = new THREE.PointLight(0xffa850, lit ? 6 : 0, 9, 1.6); light.position.set(0, stilts + 1.6, d / 2 + 1.0); g.add(light);
  shadowAll(g);
  return { root: g, door: dr, wins, doorIn, light, setLit(k) { wins.forEach(w => (w.material.emissiveIntensity = 1.5 * k)); doorIn.material.emissiveIntensity = 0.05 + 0.75 * k; light.intensity = 6 * k; } };
}

// ------------------------------------------------------------------ palma (tronco curvo + pencas)
const frondTex = (() => { let t = null; return () => t || (t = (() => { const tx = canvasTex(128, 512, (g, W, H) => { g.clearRect(0, 0, W, H);
  g.strokeStyle = '#4a6a2a'; g.lineWidth = 5; g.beginPath(); g.moveTo(W / 2, H); g.lineTo(W / 2, 0); g.stroke();
  for (let y = 10; y < H - 10; y += 9) { const k = 1 - Math.abs(y / H - 0.45) * 1.4; const L = W * 0.48 * Math.max(0.2, k);
    g.strokeStyle = y % 2 ? '#3a6a24' : '#4a7a2c'; g.lineWidth = 6; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(W / 2, y); g.lineTo(W / 2 + s * L, y + 22); g.stroke(); } } });
  tx.format = THREE.RGBAFormat; return tx; })()); })();
export function palma(R, h = 7) {
  const g = new THREE.Group();
  const bend = (R() - 0.5) * 2.2, dir = R() * Math.PI * 2;
  const pts = []; for (let i = 0; i <= 8; i++) { const k = i / 8; pts.push(V(Math.cos(dir) * bend * k * k, h * k, Math.sin(dir) * bend * k * k)); }
  const curve = new THREE.CatmullRomCurve3(pts);
  const bt = canvasTex(64, 256, (c, W, H) => { c.fillStyle = '#7a6a54'; c.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 10) { c.fillStyle = 'rgba(40,30,20,0.5)'; c.fillRect(0, y, W, 3); } });
  bt.wrapS = bt.wrapT = THREE.RepeatWrapping; bt.repeat.set(1, h);
  const trunk = new THREE.Mesh(new THREE.TubeGeometry(curve, 24, 0.17, 8), M(0xffffff, { map: bt, roughness: 0.95 })); g.add(trunk);
  const top = pts[8];
  const fm = new THREE.MeshStandardMaterial({ map: frondTex(), alphaTest: 0.4, side: THREE.DoubleSide, roughness: 0.8 });
  for (let i = 0; i < 11; i++) { const L = 2.6 + R() * 0.8; const pg = new THREE.PlaneGeometry(0.9, L, 1, 6); pg.translate(0, L / 2, 0);
    const p = pg.attributes.position; for (let k = 0; k < p.count; k++) { const y = p.getY(k) / L; p.setZ(k, -y * y * 1.4); } pg.computeVertexNormals();
    const f = new THREE.Mesh(pg, fm); f.position.copy(top); f.rotation.order = 'YXZ'; f.rotation.set(1.0 + R() * 0.5 - (i % 3 === 0 ? 0.7 : 0), i / 11 * Math.PI * 2 + R() * 0.3, 0); g.add(f); }
  for (let i = 0; i < 4; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.14, 10, 8), M(0x5a4a20)); c.position.copy(top).add(V(Math.cos(i * 1.6) * 0.18, -0.2, Math.sin(i * 1.6) * 0.18)); g.add(c); }
  return shadowAll(g);
}

// ------------------------------------------------------------------ cañaveral (caña de azúcar alta y densa, instanciada)
export function canaveral(R, { x0 = -20, x1 = 20, z0 = -30, z1 = -6, dens = 2.4, hMin = 2.4, hMax = 3.6, edgeNoise = 1.2 } = {}) {
  const n = Math.floor((x1 - x0) * (z1 - z0) * dens);
  const stalkG = new THREE.CylinderGeometry(0.022, 0.03, 1, 5); stalkG.translate(0, 0.5, 0);
  const stalk = new THREE.InstancedMesh(stalkG, M(0x8aa04a, { roughness: 0.7 }), n);
  const leafG = (() => { const L = 1.5, g = new THREE.PlaneGeometry(0.09, L, 1, 6); g.translate(0, L / 2, 0); const p = g.attributes.position;
    for (let k = 0; k < p.count; k++) { const y = p.getY(k) / L; p.setZ(k, y * y * 0.9); p.setX(k, p.getX(k) * (1 - y * 0.7)); } g.computeVertexNormals(); return g; })();
  const leaves = new THREE.InstancedMesh(leafG, M(0x4a7a2a, { roughness: 0.75, side: THREE.DoubleSide }), n * 5);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = V(1, 1, 1), p = V(); const col = new THREE.Color();
  let k = 0, j = 0; const pos = [];
  for (let i = 0; i < n * 3 && k < n; i++) {
    const x = x0 + R() * (x1 - x0), z = z0 + R() * (z1 - z0);
    const edge = z1 - z; if (edge < R() * edgeNoise) continue;
    const h = hMin + R() * (hMax - hMin);
    e.set((R() - 0.5) * 0.12, R() * 6, (R() - 0.5) * 0.12); q.setFromEuler(e); s.set(1, h, 1); p.set(x, 0, z);
    stalk.setMatrixAt(k, m4.compose(p, q, s)); col.setHSL(0.2 + R() * 0.05, 0.4, 0.38 + R() * 0.1); stalk.setColorAt(k, col); pos.push([x, z, h]); k++;
    for (let l = 0; l < 5; l++) { e.set(0.5 + R() * 0.8, R() * 6.28, 0, 'YXZ'); q.setFromEuler(e); const sc = 0.7 + R() * 0.5; s.set(1, sc, 1);
      p.set(x, h * (0.45 + l * 0.12), z); leaves.setMatrixAt(j, m4.compose(p, q, s)); col.setHSL(0.24 + R() * 0.06, 0.5, 0.26 + R() * 0.12); leaves.setColorAt(j, col); j++; }
  }
  stalk.count = k; leaves.count = j;
  for (const o of [stalk, leaves]) { o.castShadow = true; o.receiveShadow = true; o.instanceMatrix.needsUpdate = true; }
  const g = new THREE.Group(); g.add(stalk, leaves); g.pos = pos; return g;
}
// maleza baja (matas de hierba)
export function maleza(R, list, { color = 0x4a6a2a } = {}) {
  const bladeG = (() => { const L = 0.6, g = new THREE.PlaneGeometry(0.05, L, 1, 3); g.translate(0, L / 2, 0); const p = g.attributes.position;
    for (let k = 0; k < p.count; k++) { const y = p.getY(k) / L; p.setZ(k, y * y * 0.25); p.setX(k, p.getX(k) * (1 - y)); } return g; })();
  const n = list.length * 26; const im = new THREE.InstancedMesh(bladeG, M(color, { side: THREE.DoubleSide, roughness: 0.8 }), n);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = V(1, 1, 1), p = V(), col = new THREE.Color(); let j = 0;
  for (const [x, z, r] of list) for (let i = 0; i < 26; i++) { const a = R() * 6.28, d = Math.sqrt(R()) * r;
    p.set(x + Math.cos(a) * d, 0, z + Math.sin(a) * d); e.set(0.2 + R() * 0.5, R() * 6.28, 0, 'YXZ'); q.setFromEuler(e); const sc = 0.6 + R() * 0.9; s.set(1.4, sc, 1);
    im.setMatrixAt(j, m4.compose(p, q, s)); col.setHSL(0.22 + R() * 0.06, 0.45, 0.22 + R() * 0.12); im.setColorAt(j, col); j++; }
  im.castShadow = true; im.receiveShadow = true; return im;
}
// maguey (agave): roseta de pencas largas y puntiagudas
export function maguey(R, s = 1) {
  const g = new THREE.Group();
  const m = new THREE.MeshPhysicalMaterial({ color: 0x5a8a7a, roughness: 0.5, clearcoat: 0.3, side: THREE.DoubleSide });
  const leaf = (L) => { const sh = new THREE.Shape(); sh.moveTo(-0.09, 0); sh.quadraticCurveTo(-0.1, L * 0.5, 0, L); sh.quadraticCurveTo(0.1, L * 0.5, 0.09, 0);
    const geo = new THREE.ExtrudeGeometry(sh, { depth: 0.02, bevelEnabled: false, curveSegments: 6 }); geo.translate(0, 0, -0.01);
    const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) / L; p.setZ(i, p.getZ(i) - y * y * 0.35 * L); } geo.computeVertexNormals(); return geo; };
  const n = 22;
  for (let i = 0; i < n; i++) { const L = (0.9 + R() * 0.6) * s * (i < 8 ? 0.8 : 1); const l = new THREE.Mesh(leaf(L), m);
    const a = i * 2.4; const tilt = i < 6 ? 0.15 : 0.35 + (i / n) * 0.9; l.rotation.order = 'YXZ'; l.rotation.set(-tilt, a, 0); l.position.y = 0.05; g.add(l); }
  return shadowAll(g);
}
// molino de viento de rancho (torre de celosía + rotor). rotor.rotation.z para girar
export function molino(h = 9) {
  const g = new THREE.Group(); const m = M(0x6a6a70, { metalness: 0.6, roughness: 0.5 });
  for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const a = V(x * 1.1, 0, z * 1.1), b = V(x * 0.2, h, z * 0.2); const L = a.distanceTo(b);
    const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, L, 5), m); leg.position.copy(a).lerp(b, 0.5); leg.quaternion.setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()); g.add(leg); }
  for (let i = 1; i < 6; i++) { const y = i * h / 6, w = 1.1 - (0.9 * y / h); const r = new THREE.Mesh(new THREE.TorusGeometry(w * 1.41, 0.02, 4, 4), m); r.rotation.set(Math.PI / 2, 0, Math.PI / 4); r.position.y = y; g.add(r); }
  const rotor = new THREE.Group(); rotor.position.set(0, h + 0.2, 0.45); g.add(rotor);
  const bm = M(0xa8a8ac, { metalness: 0.5, roughness: 0.45, side: THREE.DoubleSide });
  for (let i = 0; i < 16; i++) { const b = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 1.4), bm); b.position.set(Math.cos(i / 16 * 6.28) * 0.95, Math.sin(i / 16 * 6.28) * 0.95, 0); b.rotation.set(0, 0.5, i / 16 * 6.28 - Math.PI / 2); rotor.add(b); }
  rotor.add(new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.3, 10), m).rotateX(Math.PI / 2));
  const tail = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 0.9), bm); tail.position.set(0, h + 0.25, -1.2); tail.rotation.y = Math.PI / 2; g.add(tail);
  const bar = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.06, 1.7), m); bar.position.set(0, h + 0.2, -0.4); g.add(bar);
  shadowAll(g); return { root: g, rotor };
}
// árbol de copa amplia (mezquite / flamboyán)
export function arbol(R, { h = 5, leaf = 0x3a5a2a, trunk = 0x4a3a2a, wide = 1.0, flowers = null } = {}) {
  const g = new THREE.Group(); const tm = M(trunk, { roughness: 0.95 }), lm = M(leaf, { roughness: 0.85, flatShading: true });
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(h * 0.04, h * 0.06, h * 0.6, 7), tm); tr.position.y = h * 0.3; g.add(tr);
  for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(h * 0.015, h * 0.03, h * 0.45, 5), tm); const a = i * 1.6 + R();
    b.position.set(Math.cos(a) * h * 0.12, h * 0.6, Math.sin(a) * h * 0.12); b.rotation.set(Math.sin(a) * 0.8, 0, -Math.cos(a) * 0.8); g.add(b); }
  for (let i = 0; i < 9; i++) { const r = h * (0.18 + R() * 0.1) * wide; const c = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 1), lm);
    const a = R() * 6.28, d = R() * h * 0.38 * wide; c.position.set(Math.cos(a) * d, h * (0.78 + R() * 0.15), Math.sin(a) * d); c.scale.y = 0.6; g.add(c);
    if (flowers) { const f = new THREE.Mesh(new THREE.IcosahedronGeometry(r * 0.75, 1), M(flowers, { flatShading: true })); f.position.copy(c.position).add(V(0, r * 0.25, 0)); f.scale.set(1, 0.5, 1); g.add(f); } }
  return shadowAll(g);
}
