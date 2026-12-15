// Kit 3D para Horror2D: render cinematográfico (ACES, sombras suaves, niebla, profundidad de campo real por
// buffer de profundidad, bloom), piezas low-poly reutilizables y billboards para los personajes 2D.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

export { THREE };

// ------------------------------------------------------------------ utilidades
export function rng(seed) {
  let a = seed >>> 0;
  return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = x => { x = clamp(x); return x * x * (3 - 2 * x); };
export const lerp = (a, b, k) => a + (b - a) * k;
export const lerp3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
export function noise1(t, seed = 0) {           // ruido suave para cámara en mano
  return Math.sin(t * 1.7 + seed) * 0.5 + Math.sin(t * 2.9 + seed * 2.1) * 0.3 + Math.sin(t * 5.3 + seed * 0.7) * 0.2;
}

// ------------------------------------------------------------------ renderer + postproceso
const DOFShader = {
  uniforms: { tDiffuse: { value: null }, tDepth: { value: null }, focus: { value: 10 }, aperture: { value: 0.03 },
    maxblur: { value: 14 }, near: { value: 0.1 }, far: { value: 400 }, res: { value: new THREE.Vector2(1080, 1920) } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform sampler2D tDepth; uniform float focus, aperture, maxblur, near, far;
    uniform vec2 res; varying vec2 vUv;
    float viewZ(float d){ return (near * far) / ((far - near) * d - far); }
    vec3 tap(vec2 uv){ vec3 c = texture2D(tDiffuse, uv).rgb;
      if (any(isnan(c)) || any(isinf(c))) return vec3(0.0); return min(c, vec3(24.0)); }
    float coc(vec2 uv){ float z = -viewZ(texture2D(tDepth, uv).x); return clamp(abs(1.0/focus - 1.0/z) * focus * aperture * 40.0, 0.0, 1.0); }
    void main(){
      float c0 = coc(vUv);
      vec4 acc = vec4(tap(vUv), 1.0);
      float r = c0 * maxblur;
      if (r > 0.5) {
        acc = vec4(0.0);
        for (int i = 0; i < 40; i++) {
          float fi = float(i);
          float a = fi * 2.39996; float rr = sqrt((fi + 0.5) / 40.0) * r;
          vec2 o = vec2(cos(a), sin(a)) * rr / res;
          float cs = coc(vUv + o);
          float w = (cs * maxblur >= rr * 0.8 || cs >= c0) ? 1.0 : 0.15;
          acc += vec4(tap(vUv + o) * w, w);
        }
      }
      gl_FragColor = vec4(acc.rgb / acc.a, 1.0);
    }`,
};

class DOFPass extends ShaderPass {
  constructor() { super(DOFShader); }
  render(renderer, writeBuffer, readBuffer, dt, mask) {
    this.uniforms.tDepth.value = readBuffer.depthTexture;
    super.render(renderer, writeBuffer, readBuffer, dt, mask);
  }
}

export function makeRenderer(W, H, { exposure = 1.0, bloom = [0.55, 0.55, 0.82] } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = exposure;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.style.margin = '0';
  document.body.appendChild(renderer.domElement);
  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
  rt.depthTexture = new THREE.DepthTexture(W, H);
  rt.depthTexture.type = THREE.UnsignedIntType;
  const composer = new EffectComposer(renderer, rt);
  if (!composer.renderTarget2.depthTexture) {
    composer.renderTarget2.depthTexture = new THREE.DepthTexture(W, H);
    composer.renderTarget2.depthTexture.type = THREE.UnsignedIntType;
  }
  const dof = new DOFPass();
  dof.uniforms.res.value.set(W, H);
  const bl = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), bloom[0], bloom[1], bloom[2]);
  return { renderer, composer, dof, bloom: bl,
    setup(scene, camera) {
      composer.addPass(new RenderPass(scene, camera));
      composer.addPass(dof);
      composer.addPass(bl);
      composer.addPass(new OutputPass());
      dof.uniforms.near.value = camera.near; dof.uniforms.far.value = camera.far;
    } };
}

// ------------------------------------------------------------------ cielo
export function skyDome(cols = [0x141c3c, 0x4a3a62, 0xd8784a], sunDir = new THREE.Vector3(0, 0.05, -1), sunCol = 0xffa060) {
  const mat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { cTop: { value: new THREE.Color(cols[0]) }, cMid: { value: new THREE.Color(cols[1]) },
      cHor: { value: new THREE.Color(cols[2]) }, sunDir: { value: sunDir.clone().normalize() },
      sunCol: { value: new THREE.Color(sunCol) } },
    vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); vec4 p = projectionMatrix * modelViewMatrix * vec4(position,1.0); gl_Position = p.xyww; }`,
    fragmentShader: `uniform vec3 cTop, cMid, cHor, sunDir, sunCol; varying vec3 vDir;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453); }
      void main(){ float y = vDir.y;
        vec3 c = y > 0.12 ? mix(cMid, cTop, smoothstep(0.12, 0.6, y)) : mix(cHor, cMid, smoothstep(-0.02, 0.12, y));
        float s = max(dot(normalize(vDir), sunDir), 0.0);
        c += sunCol * (pow(s, 8.0) * 0.6 + pow(s, 200.0) * 2.0);
        // nubes bajas alargadas
        float cl = smoothstep(0.55, 0.9, sin(vDir.x * 9.0 + sin(vDir.z * 5.0) * 1.5) * 0.5 + 0.5) * smoothstep(0.25, 0.08, y) * smoothstep(0.0, 0.06, y);
        c = mix(c, mix(cMid * 0.7, sunCol * 0.9, pow(s, 2.0)), cl * 0.55);
        // estrellas tenues arriba
        vec2 g = floor(vDir.xz / max(0.2, vDir.y) * 220.0);
        c += vec3(0.8) * step(0.9985, h(g)) * smoothstep(0.35, 0.8, y);
        gl_FragColor = vec4(c, 1.0); }`,
  });
  const m = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), mat);
  m.frustumCulled = false; m.renderOrder = -10;
  return m;
}

export function envFromSky(renderer, sky) {
  const pm = new THREE.PMREMGenerator(renderer);
  const sc = new THREE.Scene(); const s2 = sky.clone(); s2.scale.setScalar(0.1); sc.add(s2);
  return pm.fromScene(sc, 0.02).texture;
}

// ------------------------------------------------------------------ materiales
export const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, metalness: 0.0, ...o });
export const emis = (color, k = 2.0) => new THREE.MeshStandardMaterial({ color: 0x000000, emissive: color, emissiveIntensity: k, roughness: 1 });
function box(w, h, d, m, x = 0, y = 0, z = 0, cast = true) {
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z);
  b.castShadow = cast; b.receiveShadow = true; return b;
}
export { box };

function canvasTex(w, h, draw) {
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h; draw(cv.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export { canvasTex };

// ventana: vidrio oscuro reflejante o encendida (cortina cálida con degradado)
const winCache = {};
function windowMat(lit, r) {
  if (!lit) return winCache.dark || (winCache.dark = new THREE.MeshStandardMaterial({ color: 0x0a0e18, roughness: 0.08, metalness: 0.6 }));
  const k = Math.floor(r * 4);
  if (!winCache['l' + k]) {
    const tex = canvasTex(64, 128, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, ['#ffd890', '#ffc070', '#ffe0a8', '#f0a860'][k]);
      gr.addColorStop(1, ['#a8602a', '#8a4a20', '#c07a3a', '#7a3a18'][k]); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = 'rgba(60,20,10,0.55)'; g.fillRect(0, 0, w * 0.22, h); g.fillRect(w * 0.78, 0, w * 0.22, h);
      g.fillStyle = 'rgba(30,10,5,0.6)'; g.fillRect(0, h * 0.5 - 3, w, 6); g.fillRect(w / 2 - 3, 0, 6, h);
    });
    winCache['l' + k] = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: 1.6, roughness: 0.4 });
  }
  return winCache['l' + k];
}

// ------------------------------------------------------------------ casa victoriana de San Francisco
// Origen: centro de la fachada a nivel de la acera; la fachada mira hacia +Z local.
export function victorian(R, { w = 6.5, h = 10, depth = 12, color = 0x8a9aa8, trim = 0xe8e2d4, litProb = 0.45, base = 3 } = {}) {
  const g = new THREE.Group();
  const mBody = mat(color, { roughness: 0.9 });
  const mTrim = mat(trim, { roughness: 0.7 });
  const mDark = mat(new THREE.Color(color).multiplyScalar(0.55).getHex());
  const f0 = 1.4;                                                     // planta baja / garaje elevado
  g.add(box(w, h + base, depth, mBody, 0, (h - base) / 2, -depth / 2));
  g.add(box(w + 0.05, f0 + base, 0.3, mDark, 0, (f0 - base) / 2, 0.05));
  // escalinata y puerta
  const sx = w * 0.3;
  for (let i = 0; i < 6; i++) g.add(box(1.6, 0.24, 0.2, mTrim, sx, 0.12 + i * 0.24, 1.15 - i * 0.19));
  g.add(box(1.3, 2.4, 0.2, mat(0x3a2418, { roughness: 0.6 }), sx, f0 + 1.2, 0.12));
  g.add(box(1.7, 0.3, 0.6, mTrim, sx, f0 + 2.6, 0.3));
  // garaje
  g.add(box(w * 0.42, f0 * 0.95, 0.15, mat(0x2a2a30), -w * 0.22, f0 * 0.5, 0.25));
  // bay window de dos pisos
  const bw = w * 0.46, bx = -w * 0.22, fh = (h - f0) / 2;
  for (let fl = 0; fl < 2; fl++) {
    const y0 = f0 + fl * fh;
    const bay = new THREE.Group(); bay.position.set(bx, y0, 0);
    bay.add(box(bw, fh * 0.95, 1.0, mBody, 0, fh * 0.48, 0.5));
    for (let k = -1; k <= 1; k++) {
      const lit = R() < litProb;
      const wm = new THREE.Mesh(new THREE.PlaneGeometry(bw * 0.24, fh * 0.55), windowMat(lit, R()));
      wm.position.set(k * bw * 0.31, fh * 0.52, 1.01); bay.add(wm);
      bay.add(box(bw * 0.28, 0.14, 0.12, mTrim, k * bw * 0.31, fh * 0.22, 1.05, false));
      bay.add(box(bw * 0.28, 0.14, 0.12, mTrim, k * bw * 0.31, fh * 0.82, 1.05, false));
    }
    bay.add(box(bw + 0.2, 0.25, 1.25, mTrim, 0, fh * 0.97, 0.55));
    g.add(bay);
    // ventana del otro lado
    const lit = R() < litProb;
    const wm = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.16, fh * 0.55), windowMat(lit, R()));
    wm.position.set(w * 0.3, y0 + fh * (fl ? 0.52 : 0.62) + (fl ? 0 : 0.8), 0.02);
    if (fl === 1 || true) g.add(wm);
    g.add(box(w * 0.22, 0.16, 0.15, mTrim, w * 0.3, wm.position.y + fh * 0.32, 0.08, false));
  }
  // cornisa con ménsulas
  g.add(box(w + 0.5, 0.45, 1.0, mTrim, 0, h + 0.1, 0.2));
  for (let k = 0; k < 6; k++) g.add(box(0.18, 0.4, 0.5, mTrim, -w / 2 + 0.3 + k * (w - 0.6) / 5, h - 0.3, 0.3, false));
  // techo a dos aguas (frontón)
  if (R() < 0.6) {
    const sh = new THREE.Shape(); sh.moveTo(-w / 2 - 0.2, 0); sh.lineTo(0, 2.6); sh.lineTo(w / 2 + 0.2, 0); sh.lineTo(-w / 2 - 0.2, 0);
    const roof = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: depth, bevelEnabled: false }), mDark);
    roof.position.set(0, h + 0.3, -depth); roof.castShadow = true; roof.receiveShadow = true; g.add(roof);
    const tri = new THREE.Mesh(new THREE.ShapeGeometry(sh), mTrim); tri.position.set(0, h + 0.32, 0.03); g.add(tri);
  }
  return g;
}

// ------------------------------------------------------------------ farola de sodio
export function streetLamp({ height = 6.2, color = 0xffb050, intensity = 60, distance = 22, light = true } = {}) {
  const g = new THREE.Group();
  const mPole = mat(0x2a2e36, { roughness: 0.5, metalness: 0.6 });
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.12, height, 10), mPole); pole.position.y = height / 2; pole.castShadow = true;
  g.add(pole);
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.6, 8), mPole);
  arm.rotation.z = Math.PI / 2; arm.position.set(-0.8, height, 0); g.add(arm);
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.35, 0.35, 12), mPole); head.position.set(-1.5, height - 0.1, 0); g.add(head);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 8), emis(color, 6)); bulb.position.set(-1.5, height - 0.3, 0); g.add(bulb);
  let pl = null;
  if (light) { pl = new THREE.PointLight(color, intensity, distance, 2); pl.position.set(-1.5, height - 0.5, 0); g.add(pl); }
  const cone = volumeCone(height - 0.3, 0.15, 2.6, color, 0.16);
  cone.position.set(-1.5, height - 0.3, 0); g.add(cone);
  return { group: g, light: pl };
}

// ------------------------------------------------------------------ cono volumétrico (haz de luz en la niebla)
export function volumeCone(length, r0, r1, color, intensity = 0.25) {
  const geo = new THREE.CylinderGeometry(r0, r1, length, 32, 12, true);
  geo.translate(0, -length / 2, 0);                                    // vértice en el origen, apunta hacia -Y
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
    uniforms: { col: { value: new THREE.Color(color) }, k: { value: intensity }, len: { value: length } },
    vertexShader: `varying float vL; varying vec3 vN; varying vec3 vV;
      void main(){ vL = -position.y; vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform vec3 col; uniform float k, len; varying float vL; varying vec3 vN; varying vec3 vV;
      void main(){ float along = pow(1.0 - clamp(vL / len, 0.0, 1.0), 1.4); float edge = pow(abs(dot(normalize(vN), normalize(vV))), 1.6);
        gl_FragColor = vec4(col * k * along * edge, 1.0); }`,
  });
  const mesh = new THREE.Mesh(geo, m); mesh.renderOrder = 5;
  return mesh;
}

// reflejo alargado de una luz sobre el asfalto mojado (plano horizontal aditivo)
let streakTex = null;
export function wetStreak(color, len = 6, width = 0.9, k = 0.7) {
  streakTex = streakTex || canvasTex(64, 256, (g, w, h) => {
    const im = g.createImageData(w, h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const a = Math.exp(-Math.pow((x / w - 0.5) / 0.16, 2)) * Math.pow(1 - y / h, 1.8) * (0.6 + 0.4 * Math.sin(y * 0.35) ** 2);
      const i = (y * w + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = Math.round(255 * a);
    }
    g.putImageData(im, 0, 0);
  });
  const m = new THREE.MeshBasicMaterial({ map: streakTex, color, transparent: true, opacity: k, blending: THREE.AdditiveBlending, depthWrite: false, fog: true });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(width, len), m);
  p.rotation.x = -Math.PI / 2; p.position.y = 0.02;
  p.geometry.translate(0, -len / 2, 0);
  return p;
}

// ------------------------------------------------------------------ auto de 1968-69 (low-poly)
export function car({ color = 0xf0b820, taxi = false, lights = false, R = Math.random } = {}) {
  const g = new THREE.Group();                                         // mira hacia +Z local, origen en el suelo
  const paint = new THREE.MeshStandardMaterial({ color, roughness: 0.32, metalness: 0.35 });
  const chrome = new THREE.MeshStandardMaterial({ color: 0xd8dce4, roughness: 0.15, metalness: 1.0 });
  const glass = new THREE.MeshStandardMaterial({ color: 0x0a1018, roughness: 0.05, metalness: 0.8 });
  const L = 5.2, Wd = 1.95;
  g.add(box(Wd, 0.62, L, paint, 0, 0.62, 0));
  g.add(box(Wd - 0.04, 0.08, L - 0.2, paint, 0, 0.96, 0));
  // cabina con parabrisas inclinados
  const cab = new THREE.Shape(); cab.moveTo(-1.25, 0); cab.lineTo(-0.75, 0.62); cab.lineTo(0.95, 0.62); cab.lineTo(1.35, 0); cab.lineTo(-1.25, 0);
  const cg = new THREE.ExtrudeGeometry(cab, { depth: Wd - 0.2, bevelEnabled: false }); cg.translate(0, 0, -(Wd - 0.2) / 2);
  const cabin = new THREE.Mesh(cg, glass); cabin.rotation.y = -Math.PI / 2; cabin.position.set(0, 1.0, -0.2); cabin.castShadow = true; g.add(cabin);
  const roof = box(Wd - 0.22, 0.08, 1.7, paint, 0, 1.64, -0.1); g.add(roof);
  for (const s of [-1, 1]) g.add(box(0.06, 0.62, 0.08, paint, s * (Wd / 2 - 0.12), 1.32, 0.12));   // parantes
  // parachoques
  g.add(box(Wd + 0.1, 0.16, 0.18, chrome, 0, 0.42, L / 2 + 0.05));
  g.add(box(Wd + 0.1, 0.16, 0.18, chrome, 0, 0.42, -L / 2 - 0.05));
  g.add(box(Wd + 0.02, 0.05, L - 0.3, chrome, 0, 0.72, 0, false));
  // ruedas
  const wheels = [];
  const tire = mat(0x0c0c0e, { roughness: 0.9 });
  for (const [x, z] of [[-0.9, 1.6], [0.9, 1.6], [-0.9, -1.6], [0.9, -1.6]]) {
    const wg = new THREE.Group(); wg.position.set(x, 0.36, z);
    const t = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.36, 0.26, 18), tire); t.rotation.z = Math.PI / 2; t.castShadow = true; wg.add(t);
    const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.28, 12), chrome); hub.rotation.z = Math.PI / 2; wg.add(hub);
    g.add(wg); wheels.push(wg);
  }
  // faros y luces traseras
  const head = emis(0xfff2d8, lights ? 2.6 : 0.3), tail = emis(0xffa030, lights ? 2 : 0.4);
  for (const s of [-1, 1]) {
    const h = new THREE.Mesh(new THREE.CircleGeometry(0.15, 16), head); h.position.set(s * 0.7, 0.68, L / 2 + 0.01); g.add(h);
    const tl = box(0.3, 0.12, 0.04, tail, s * 0.75, 0.7, -L / 2 - 0.01, false); g.add(tl);
  }
  const out = { group: g, wheels, headMat: head, tailMat: tail, headlights: [], cones: [] };
  if (lights) {
    for (const s of [-1, 1]) {
      const sp = new THREE.SpotLight(0xfff0d0, 90, 45, 0.42, 0.6, 1.6);
      sp.position.set(s * 0.7, 0.7, L / 2); sp.target.position.set(s * 0.9, 0, L / 2 + 15); g.add(sp); g.add(sp.target);
      out.headlights.push(sp);
      const cone = volumeCone(16, 0.1, 3.0, 0xfff0d0, 0.035);
      cone.rotation.x = -Math.PI / 2 - 0.05; cone.position.set(s * 0.7, 0.68, L / 2 + 0.05); g.add(cone); out.cones.push(cone);
    }
  }
  if (taxi) {
    const signTex = canvasTex(256, 96, (c2, w, h) => {
      c2.fillStyle = '#fff1c0'; c2.fillRect(0, 0, w, h); c2.fillStyle = '#1a1206'; c2.font = 'bold 72px Arial'; c2.textAlign = 'center'; c2.fillText('TAXI', w / 2, 74);
    });
    const sm = new THREE.MeshStandardMaterial({ color: 0x000000, emissive: 0xffffff, emissiveMap: signTex, emissiveIntensity: 1.4 });
    const sign = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.3, 0.25), [paint, paint, paint, paint, sm, sm]);
    sign.rotation.y = Math.PI / 2; sign.position.set(0, 1.84, -0.1); g.add(sign);
    out.signMat = sm;
    const ck = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 0.18), mat(0x1a1a1a));                  // franja a cuadros
    for (const s of [-1, 1]) { const q = ck.clone(); q.rotation.y = s * Math.PI / 2; q.position.set(s * (Wd / 2 + 0.01), 0.82, 0); g.add(q); }
  }
  g.traverse(o => { if (o.isMesh && o.material !== head) o.castShadow = o.castShadow || false; });
  return out;
}

// ------------------------------------------------------------------ utilería de primer plano (regla: el tercio inferior nunca vacío)
// Todas apoyan en y=0 de su grupo; colócalas con group.position.
export function hydrant({ color = 0xb83a2a } = {}) {
  const g = new THREE.Group(), m = mat(color, { roughness: 0.55 }), d = mat(0x3a3a3e, { roughness: 0.5, metalness: 0.4 });
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.15, 0.55, 10), m); body.position.y = 0.33; g.add(body);
  const top = new THREE.Mesh(new THREE.SphereGeometry(0.135, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), m); top.position.y = 0.6; g.add(top);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.2, 0.07, 10), d); base.position.y = 0.035; g.add(base);
  for (const sx of [-1, 1]) { const n = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.12, 8), m);
    n.rotation.z = Math.PI / 2; n.position.set(sx * 0.17, 0.42, 0); g.add(n); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g;
}
export function mailbox({ color = 0x2a4a7a } = {}) {
  const g = new THREE.Group(), m = mat(color, { roughness: 0.5, metalness: 0.2 }), d = mat(0x1a1a1e, { roughness: 0.6 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.7, 0.45), m); body.position.y = 0.75; g.add(body);
  const top = new THREE.Mesh(new THREE.CylinderGeometry(0.225, 0.225, 0.5, 14), m);   // techo redondo
  top.rotation.z = Math.PI / 2; top.position.y = 1.1; g.add(top);
  for (const [x, z] of [[-0.2, -0.17], [0.2, -0.17], [-0.2, 0.17], [0.2, 0.17]]) {
    const l = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.4, 0.05), d); l.position.set(x, 0.2, z); g.add(l); }
  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.04, 0.02), d); slot.position.set(0, 0.98, 0.23); g.add(slot);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g;
}
export function bench({ color = 0x5a3a24 } = {}) {
  const g = new THREE.Group(), w = mat(color, { roughness: 0.8 }), f = mat(0x1e1e22, { roughness: 0.5, metalness: 0.5 });
  for (let i = 0; i < 3; i++) { const s = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.04, 0.12), w); s.position.set(0, 0.45, -0.14 + i * 0.14); g.add(s); }
  for (let i = 0; i < 2; i++) { const s = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.11, 0.035), w); s.position.set(0, 0.62 + i * 0.15, -0.24); s.rotation.x = -0.12; g.add(s); }
  for (const x of [-0.7, 0.7]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.45, 0.4), f); l.position.set(x, 0.22, -0.02); g.add(l);
    const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.4, 0.04), f); b.position.set(x, 0.68, -0.25); g.add(b); }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g;
}
export function trashCan({ color = 0x4a4c50 } = {}) {
  const g = new THREE.Group(), m = mat(color, { roughness: 0.45, metalness: 0.55 });
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.23, 0.8, 14, 1, true), m); b.position.y = 0.4; b.material.side = THREE.DoubleSide; g.add(b);
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.05, 14), m); lid.position.y = 0.83; lid.rotation.z = 0.08; g.add(lid);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g;
}
export function newsBox({ color = 0xc8a028 } = {}) {
  const g = new THREE.Group(), m = mat(color, { roughness: 0.5, metalness: 0.2 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.6, 0.4), m); body.position.y = 0.7; g.add(body);
  const win = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.22), emis(0xe8dcc0, 0.25)); win.position.set(0, 0.82, 0.201); g.add(win);
  const leg = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.4, 0.08), mat(0x222226)); leg.position.y = 0.2; g.add(leg);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g;
}
// hojas secas / papeles sobre el suelo: n hojas en un rectángulo [x0,x1]x[z0,z1]; ground(z) da la altura del suelo
export function leaves(R, n, [x0, x1], [z0, z1], ground = () => 0, { cols = [0x8a4a1e, 0xa8622a, 0x6a3a1a, 0xb8843a, 0xd8d0b8] } = {}) {
  const geo = new THREE.PlaneGeometry(0.11, 0.07); geo.rotateX(-Math.PI / 2);
  const m = new THREE.MeshStandardMaterial({ roughness: 0.9, side: THREE.DoubleSide });
  const im = new THREE.InstancedMesh(geo, m, n); const o = new THREE.Object3D(), c = new THREE.Color();
  for (let i = 0; i < n; i++) {
    const x = lerp(x0, x1, R()), z = lerp(z0, z1, R());
    o.position.set(x, ground(z) + 0.005 + R() * 0.01, z); o.rotation.set((R() - 0.5) * 0.4, R() * 6.28, (R() - 0.5) * 0.4);
    const k = 0.7 + R() * 0.9; o.scale.set(k, 1, k); o.updateMatrix(); im.setMatrixAt(i, o.matrix);
    im.setColorAt(i, c.setHex(cols[Math.floor(R() * cols.length)]));
  }
  im.receiveShadow = true; return im;
}

// ------------------------------------------------------------------ personaje 2D como billboard
// meta: {w, h, foot, top} del sprite; alto: altura real del personaje en metros.
// Integración de luz (regla del canal): el sprite NO es emisivo; lo iluminan las luces reales de la escena
// a través de una pseudo-normal "redondeada" que se saca de la silueta (alfa desenfocado):
//   - color grading físico: cálido junto a farolas/ventanas, frío con el ambiente/niebla (la niebla también le afecta)
//   - sombra suave en el lado opuesto a la luz (Lambert con wrap sobre la pseudo-normal)
//   - rim light del color de la fuente principal, en el borde de la silueta que mira hacia esa fuente
// Llamar bb.light(scene, camera) en cada cuadro DESPUÉS de colocar cámara y personaje (face() ya lo hace).
export function billboard(meta, alto = 1.75, { fill = 0.18, rim = 1.0, rimMax = 0.85, soft = 10, gain = 1.0 } = {}) {
  const planeH = alto * meta.h / (meta.foot - meta.top);
  const planeW = planeH * meta.w / meta.h;
  const geo = new THREE.PlaneGeometry(planeW, planeH);
  geo.translate(0, planeH / 2 - planeH * (meta.h - meta.foot) / meta.h, 0);
  const blank = () => { const t = new THREE.CanvasTexture(Object.assign(document.createElement('canvas'), { width: meta.w, height: meta.h })); return t; };
  const map = blank(); map.colorSpace = THREE.SRGBColorSpace;
  const softCv = document.createElement('canvas'); softCv.width = meta.w; softCv.height = meta.h;
  const softCtx = softCv.getContext('2d'); const softTex = new THREE.CanvasTexture(softCv);
  const m = new THREE.MeshStandardMaterial({ map, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 1, metalness: 0, envMapIntensity: 0.6 });
  const U = { tSoft: { value: softTex }, texel: { value: new THREE.Vector2(1 / meta.w, 1 / meta.h) },
    rimColor: { value: new THREE.Color(0) }, rimDir: { value: new THREE.Vector3(1, 0, 0) }, fillColor: { value: new THREE.Color(0) },
    bbT: { value: new THREE.Vector3(1, 0, 0) }, bbB: { value: new THREE.Vector3(0, 1, 0) }, bbN: { value: new THREE.Vector3(0, 0, 1) },
    gain: { value: gain } };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.fragmentShader = `uniform sampler2D tSoft; uniform vec2 texel; uniform vec3 rimColor, rimDir, fillColor, bbT, bbB, bbN; uniform float gain;\n`
      + sh.fragmentShader
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
          float dd = 6.0;
          float aL = texture2D(tSoft, vMapUv - vec2(texel.x * dd, 0.0)).a, aR = texture2D(tSoft, vMapUv + vec2(texel.x * dd, 0.0)).a;
          float aD = texture2D(tSoft, vMapUv - vec2(0.0, texel.y * dd)).a, aU = texture2D(tSoft, vMapUv + vec2(0.0, texel.y * dd)).a;
          vec2 sg = vec2(aL - aR, aD - aU) * 2.4;                 // apunta hacia fuera de la silueta
          float sl = length(sg); if (sl > 0.97) sg *= 0.97 / sl;
          float snz = sqrt(max(0.0, 1.0 - dot(sg, sg)));
          float sEdge = 1.0 - snz;
          normal = normalize(bbT * sg.x + bbB * sg.y + bbN * (snz - 0.3 * sEdge * sEdge));`)
        .replace('#include <opaque_fragment>', `
          vec2 rd2 = vec2(dot(rimDir, bbT), dot(rimDir, bbB));
          rd2 = rd2 / max(length(rd2), 1e-4);
          float rimK = smoothstep(0.12, 0.8, sEdge) * max(0.0, dot(sg / max(length(sg), 1e-4), rd2));
          outgoingLight += rimColor * rimK * (0.35 + 0.65 * diffuseColor.rgb);
          outgoingLight += fillColor * diffuseColor.rgb;
          outgoingLight *= gain;
          #include <opaque_fragment>`);
  };
  const depthMat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, alphaTest: 0.5, side: THREE.DoubleSide, map });
  const mesh = new THREE.Mesh(geo, m);
  mesh.castShadow = true; mesh.customDepthMaterial = depthMat;
  // sombra de contacto suave bajo los pies
  const blobTex = canvasTex(128, 128, (g, w, h) => { const gr = g.createRadialGradient(64, 64, 4, 64, 64, 64);
    gr.addColorStop(0, 'rgba(0,0,0,0.75)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(alto * 0.6, alto * 0.32), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false }));
  blob.rotation.x = -Math.PI / 2; blob.position.y = 0.015;
  const group = new THREE.Group(); group.add(mesh); group.add(blob);
  const loader = new THREE.ImageLoader();
  const _p = new THREE.Vector3(), _l = new THREE.Vector3(), _d = new THREE.Vector3(), _mv = new THREE.Matrix4();
  const self = {
    group, mesh, alto, uniforms: U, info: { key: null, keyLum: 0 },
    async setFrame(url) {
      const img = await loader.loadAsync(url);
      map.image = img; map.needsUpdate = true;
      softCtx.clearRect(0, 0, meta.w, meta.h); softCtx.filter = `blur(${soft}px)`; softCtx.drawImage(img, 0, 0); softCtx.filter = 'none';
      softTex.needsUpdate = true;
    },
    face(camera, flip = false, scene = null) {                          // gira sólo en Y hacia la cámara
      group.getWorldPosition(_p);
      mesh.rotation.y = Math.atan2(camera.position.x - _p.x, camera.position.z - _p.z) - group.rotation.y;
      mesh.scale.x = flip ? -1 : 1;
      if (scene) self.light(scene, camera);
    },
    // sonda de luz en el pecho del personaje: elige la fuente principal (rim) y el relleno ambiental (tinte)
    light(scene, camera) {
      scene.updateMatrixWorld(); camera.updateMatrixWorld();
      _mv.multiplyMatrices(camera.matrixWorldInverse, mesh.matrixWorld);
      U.bbT.value.set(1, 0, 0).transformDirection(_mv); U.bbB.value.set(0, 1, 0).transformDirection(_mv);
      U.bbN.value.set(0, 0, 1).transformDirection(_mv);
      group.getWorldPosition(_p); _p.y += alto * 0.62;
      let best = null, bestLum = 0, bestCol = new THREE.Color(), bestDir = new THREE.Vector3();
      const fillC = new THREE.Color(0);
      scene.traverseVisible(o => {
        if (!o.isLight) return;
        const c = o.color.clone().multiplyScalar(o.intensity);
        if (o.isHemisphereLight) { fillC.add(o.color.clone().lerp(o.groundColor, 0.35).multiplyScalar(o.intensity)); return; }
        if (o.isAmbientLight) { fillC.add(c); return; }
        if (o.isDirectionalLight) { _l.setFromMatrixPosition(o.matrixWorld); _d.setFromMatrixPosition(o.target.matrixWorld); _l.sub(_d).normalize(); }
        else {
          _l.setFromMatrixPosition(o.matrixWorld).sub(_p); const dist = _l.length(); _l.normalize();
          let att = 1 / Math.max(Math.pow(dist, o.decay), 0.01);
          if (o.distance > 0) att *= Math.pow(clamp(1 - Math.pow(dist / o.distance, 4)), 2);
          if (o.isSpotLight) { _d.setFromMatrixPosition(o.target.matrixWorld).sub(_d.setFromMatrixPosition(o.matrixWorld)).normalize();
            const cs = -_l.dot(_d); const co = Math.cos(o.angle), ci = Math.cos(o.angle * (1 - o.penumbra));
            att *= clamp((cs - co) / Math.max(ci - co, 1e-4)); }
          c.multiplyScalar(att);
        }
        const lum = 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
        if (lum > bestLum) { bestLum = lum; best = o; bestCol.copy(c); bestDir.copy(_l); }
      });
      // rim: color de la fuente principal, limitado para que nunca supere al escenario
      if (best) {
        const k = Math.min(rim, rimMax / Math.max(bestLum, 1e-4)) ;
        U.rimColor.value.copy(bestCol).multiplyScalar(Math.min(k, rim));
        const lumR = 0.2126 * U.rimColor.value.r + 0.7152 * U.rimColor.value.g + 0.0722 * U.rimColor.value.b;
        if (lumR > rimMax) U.rimColor.value.multiplyScalar(rimMax / lumR);
        U.rimDir.value.copy(bestDir).transformDirection(camera.matrixWorldInverse);
      } else U.rimColor.value.set(0);
      U.fillColor.value.copy(fillC).multiplyScalar(fill);
      self.info = { key: best ? (best.name || best.type) : null, keyLum: bestLum };
    },
    // fracción de la altura del cuadro que ocupa el personaje (para la regla de encuadre 35-40 %)
    screenFrac(camera) {
      group.getWorldPosition(_p); const a = _p.clone().project(camera), b = _p.clone().setY(_p.y + alto).project(camera);
      // fracción de la altura del cuadro que ocupa la parte VISIBLE del personaje (en primeros planos los pies quedan fuera)
      const vis = Math.max(a.x, b.x) > -1 && Math.min(a.x, b.x) < 1 && a.z < 1 && b.z < 1 && Math.max(a.y, b.y) > -1 && Math.min(a.y, b.y) < 1;
      return vis ? (Math.min(1, Math.max(a.y, b.y)) - Math.max(-1, Math.min(a.y, b.y))) / 2 : 0;
    },
  };
  return self;
}

// dirección de pantalla de un vector de movimiento (para voltear el sprite): +1 si va a la derecha en pantalla
export function screenDir(camera, pos, vel) {
  const a = pos.clone().project(camera), b = pos.clone().add(vel).project(camera);
  return Math.sign(b.x - a.x) || 1;
}

// ------------------------------------------------------------------ naturaleza low-poly (lagos, colinas, árboles, niebla)
// árbol low-poly: 'oak' (copa de icosaedros) o 'pine' (conos). Origen en la base del tronco.
export function lowTree(R, { type = 'oak', h = 6, leaf = 0x3a4a2a, trunk = 0x3a2a1e } = {}) {
  const g = new THREE.Group();
  const tm = mat(trunk, { roughness: 0.95, flatShading: true }), lm = mat(leaf, { roughness: 0.9, flatShading: true });
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(h * 0.035, h * 0.055, h * (type === 'pine' ? 0.5 : 0.55), 6), tm);
  tr.position.y = h * (type === 'pine' ? 0.25 : 0.27); g.add(tr);
  if (type === 'pine') {
    for (let i = 0; i < 4; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(h * (0.3 - i * 0.055), h * 0.34, 7), lm);
      c.position.y = h * (0.35 + i * 0.17); c.rotation.y = R() * 3; g.add(c); }
  } else {
    for (let i = 0; i < 5; i++) { const r = h * (0.17 + R() * 0.1);
      const c = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 0), lm);
      c.position.set((R() - 0.5) * h * 0.4, h * (0.58 + R() * 0.25), (R() - 0.5) * h * 0.4); c.rotation.set(R() * 3, R() * 3, 0);
      c.scale.y = 0.75; g.add(c); }
    // ramas laterales del roble
    for (let i = 0; i < 2; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(h * 0.015, h * 0.025, h * 0.3, 5), tm);
      b.position.set((i ? 1 : -1) * h * 0.08, h * 0.5, 0); b.rotation.z = (i ? -1 : 1) * 0.8; g.add(b); }
  }
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  return g;
}

// cordillera low-poly: franja de colinas a lo largo de X (ancho w) en z, alto h
export function hills(R, { w = 800, h = 60, depth = 120, seg = 40, color = 0x2a3040, z = -300, rough = 0.45 } = {}) {
  const geo = new THREE.PlaneGeometry(w, depth, seg, 6);
  const p = geo.attributes.position;
  const ph = [R() * 6, R() * 6, R() * 6];
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), yv = p.getY(i);                     // yv: -depth/2 (frente) .. depth/2 (fondo)
    const k = (yv / depth + 0.5);                            // 0 frente, 1 fondo
    const n = 0.55 + 0.25 * Math.sin(x / w * 9 + ph[0]) + 0.15 * Math.sin(x / w * 23 + ph[1]) + 0.08 * Math.sin(x / w * 57 + ph[2]);
    p.setZ(i, Math.max(0, h * n * Math.sin(Math.PI * Math.min(1, k * 1.2)) * (1 + (R() - 0.5) * rough * 0.3)));
  }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, mat(color, { roughness: 1, flatShading: true }));
  m.rotation.x = -Math.PI / 2; m.position.z = z; m.receiveShadow = true;
  return m;
}

// agua: plano espejo oscuro (refleja el env map del cielo)
export function water(w = 600, d = 400, { color = 0x0c1420, roughness = 0.06 } = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d, 1, 1), new THREE.MeshStandardMaterial({ color, roughness, metalness: 0.9 }));
  m.rotation.x = -Math.PI / 2; m.receiveShadow = true;
  return m;
}

// capas de niebla rasante (planos horizontales con ruido), animar con fog.update(t)
export function fogSheets(R, { n = 6, w = 120, d = 80, y0 = 0.2, y1 = 2.0, color = 0xb8c4dc, opacity = 0.35, x = 0, z = 0 } = {}) {
  const tex = canvasTex(512, 512, (g, W, H) => {
    g.clearRect(0, 0, W, H);
    for (let i = 0; i < 160; i++) { const xx = Math.random() * W, yy = Math.random() * H, r = 30 + Math.random() * 110;
      const gr = g.createRadialGradient(xx, yy, 0, xx, yy, r); gr.addColorStop(0, 'rgba(255,255,255,0.22)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.fillRect(xx - r, yy - r, 2 * r, 2 * r); }
  });
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  const grp = new THREE.Group(); const layers = [];
  for (let i = 0; i < n; i++) {
    const t = tex.clone(); t.needsUpdate = true; t.repeat.set(w / 60, d / 60); t.offset.set(R(), R());
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: t, color, transparent: true, opacity: opacity * (0.6 + R() * 0.4),
      depthWrite: false, fog: true, side: THREE.DoubleSide }));
    m.rotation.x = -Math.PI / 2; m.position.set(x, y0 + (y1 - y0) * i / Math.max(1, n - 1), z); grp.add(m); layers.push([m, t, 0.004 + R() * 0.008, (R() - 0.5) * 0.004, t.offset.clone()]);
  }
  grp.update = (time) => { for (const [, t, sx, sy, o] of layers) t.offset.set(o.x + sx * time, o.y + sy * time); };
  return grp;
}

// luna: disco emisivo + halo (sprite aditivo); colocarla lejos en dirección dir
export function moonDisc(dir, { dist = 700, r = 14, color = 0xe8eeff } = {}) {
  const g = new THREE.Group();
  const disc = new THREE.Mesh(new THREE.CircleGeometry(r, 32), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(2.2), fog: false }));
  const haloT = canvasTex(256, 256, (c, W, H) => { const gr = c.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, W / 2);
    gr.addColorStop(0, 'rgba(200,215,255,0.5)'); gr.addColorStop(0.25, 'rgba(160,180,240,0.18)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = gr; c.fillRect(0, 0, W, H); });
  const halo = new THREE.Mesh(new THREE.PlaneGeometry(r * 9, r * 9), new THREE.MeshBasicMaterial({ map: haloT, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  halo.position.z = -0.5; g.add(halo, disc);
  g.position.copy(dir.clone().normalize().multiplyScalar(dist));
  g.lookAt(0, 0, 0);
  return g;
}
