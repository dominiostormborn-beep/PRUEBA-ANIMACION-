// Andamiaje común para los escenarios 3D de un video largo.
// Cada escenario (.html) llama a stage(), construye su escena y registra sus tomas con run().
// Los tiempos de las tomas vienen del plan del video (<proyecto>/plan.json, generado por el storyboard):
//   {"fps": 30, "shots": [{"id": "s01", "set": "despacho", "t0": 0.0, "t1": 1.5}, ...]}
// El tiempo t que recibe renderFrame(t) es el tiempo GLOBAL del video; cada toma recibe u en [0,1] y t.
import { THREE, smooth, lerp, noise1, makeRenderer, billboard, screenDir } from '/engine3d/lib/kit.js';

export async function stage(project, setName, { exposure = 1.0, bloom = [0.45, 0.45, 0.88], near = 0.05, far = 600 } = {}) {
  const q = new URLSearchParams(location.search);
  const W = +q.get('w') || 1080, H = +q.get('h') || 1920, fps = +q.get('fps') || 30;
  const plan = await (await fetch(`/projects/${project}/plan.json`)).json();
  const shots = plan.shots.filter(s => s.set === setName);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(45, W / H, near, far);
  const rr = makeRenderer(W, H, { exposure, bloom });
  const actors = [];
  const ctx = { project, setName, W, H, fps, plan, shots, scene, camera, rr, renderer: rr.renderer, actors, cur: null };

  // personaje 2D (sprites de engine3d/sprites.py en /projects/<p>/sprites/<name>/, numerados por cuadro global)
  ctx.actor = async (name, alto = 1.75, opts = {}) => {
    const dir = `/projects/${project}/sprites/${name}/`;
    const meta = await (await fetch(dir + 'meta.json')).json();
    const bb = billboard(meta, alto, opts);
    bb.name = name; bb.dir = dir; bb.meta = meta; bb.visible = true; bb.flip = false;
    scene.add(bb.group);
    actors.push(bb);
    return bb;
  };
  return ctx;
}

// cams: {id: {cam(u, t) -> {pos, tgt, fov, focus, ap, roll?, hand?}, char?: bool, update?(u, t)}}
// update(t, shot, u): estado de la escena por cuadro (antes de la cámara)
export function run(ctx, cams, update = () => {}) {
  const { scene, camera, rr, fps } = ctx;
  const find = t => ctx.shots.find(s => t >= s.t0 && t < s.t1) || ctx.shots.reduce((a, b) => (Math.abs(b.t0 - t) < Math.abs(a.t0 - t) ? b : a));
  window.renderFrame = async (t) => {
    const sh = find(t); ctx.cur = sh;
    const def = cams[sh.id];
    if (!def) throw new Error('toma sin cámara: ' + sh.id);
    const lin = clampu((t - sh.t0) / (sh.t1 - sh.t0));
    const u = smooth(lin) * 0.6 + lin * 0.4;
    update(t, sh, u, lin);
    if (def.update) def.update(u, t, lin);
    const c = def.cam(u, t, lin);
    const hand = c.hand ?? 0.02;
    camera.position.set(c.pos[0] + noise1(t, 1) * hand, c.pos[1] + noise1(t, 2) * hand, c.pos[2] + noise1(t, 3) * hand);
    if (c.up) camera.up.set(...c.up); else camera.up.set(0, 1, 0);
    camera.lookAt(c.tgt[0] + noise1(t, 4) * hand * 2.5, c.tgt[1] + noise1(t, 5) * hand * 2.5, c.tgt[2] + noise1(t, 6) * hand * 2.5);
    if (c.roll) camera.rotateZ(c.roll);
    camera.fov = c.fov ?? 45; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    rr.dof.uniforms.focus.value = c.focus ?? 5; rr.dof.uniforms.aperture.value = c.ap ?? 0.03;
    // personajes: cuadro del sprite + orientación + luz de la escena
    const fi = Math.round(t * fps);
    for (const a of ctx.actors) {
      a.group.visible = a.visible;
      if (!a.visible) continue;
      const i = Math.max(a.meta.i0 || 0, Math.min((a.meta.i0 || 0) + a.meta.n - 1, fi));
      await a.setFrame(a.dir + String(i).padStart(4, '0') + '.png');
      a.face(camera, a.flip, scene);
    }
    rr.composer.render();
    return ctx.renderer.domElement.toDataURL('image/png');
  };
  window.frameInfo = () => {
    const sh = ctx.cur, def = cams[sh.id];
    let charH = 0; for (const a of ctx.actors) if (a.visible) charH = Math.max(charH, a.screenFrac(camera));
    return { shot: sh.id, charShot: !!(def && def.char), charH: +charH.toFixed(3) };
  };
  rr.setup(scene, camera);
  window.sceneReady = Promise.resolve(true);
}

const clampu = x => Math.max(0, Math.min(1, x));
export { screenDir };
