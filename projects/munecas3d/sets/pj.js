// Personajes de "La Isla de las Muñecas" (estilo oficial Gomitas 3D). Los MISMOS modelos en todas las escenas y en la hoja.
// Las muñecas NO son gomitas: plástico viejo y opaco (engine3d/lib/muneca3d.js), para que contrasten.
import { THREE } from '/engine3d/lib/kit.js';
import { gomita } from '/engine3d/lib/gomita3d.js';
export { muneca, telarana, cordon, dollProtos, dollCrowd } from '/engine3d/lib/muneca3d.js';

// DON JULIÁN: gomita café claro, hombre mayor con bigote canoso, sombrero de palma, camisa y calzón de manta, huaraches
export const JULIAN_SKIN = 0xc8925a;
export const julian = () => gomita({ color: JULIAN_SKIN, hat: 'palma', hatColor: 0xf0e0b8, mustache: true, shoe: 0x6a4428,
  outfit: { shirt: 0xeee6d2, sleeve: 0xeee6d2, pants: 0xe4dac4, belt: 0x6a4a2a, collar: true, torsoW: 0.33 } });
// EL ESPÍRITU DE LA NIÑA: gomita blanca translúcida muy pequeña, vestido sencillo (sólo de espaldas o en silueta)
export const NINA_SKIN = 0xeef3ff;
export const nina = () => { const g = gomita({ color: NINA_SKIN, hand: NINA_SKIN, scale: 0.5, shoe: 0xe8eefa, hair: { color: 0xd4dcee, style: 'pigtails' },
  outfit: { shirt: 0xf4f7ff, sleeve: 0xf4f7ff, torsoW: 0.3 }, dress: { color: 0xf4f7ff, len: 0.72, flare: 0.3, ghost: true } });
  g.ghost(1); return g; };
// TURISTAS (presente): gomitas de colores
export const turista = (k = 0) => [
  () => gomita({ color: 0x5ab4ff, hat: 'gorro', hatColor: 0xe8483a, shoe: 0x2a2a3a, outfit: { shirt: 0xffd23a, sleeve: 0xffd23a, pants: 0x3a4a6a, torsoW: 0.33 } }),
  () => gomita({ color: 0xff7ab0, shoe: 0xf0f0f0, hair: { color: 0x3a2214, style: 'bun' }, outfit: { shirt: 0x3ac8a8, sleeve: 0x3ac8a8, pants: 0xe8e0d0, torsoW: 0.31 } }),
  () => gomita({ color: 0x9ae05a, shoe: 0x5a3a22, outfit: { shirt: 0xf05a3a, sleeve: 0xf05a3a, pants: 0x4a5a3a, torsoW: 0.33 } }),
  () => gomita({ color: 0xffc83a, shoe: 0xa83a5a, hair: { color: 0x1a1214, style: 'pigtails' }, outfit: { shirt: 0x8a5aff, sleeve: 0x8a5aff, torsoW: 0.31 }, dress: { color: 0x2a3a6a, len: 0.55, flare: 0.25 } }),
][k % 4]();

// expresiones de Don Julián (age: arrugas; el bigote encanece con los años)
const BIG = { mustacheBig: true };
export const JU_NORMAL = { ...BIG, mustacheCol: '#8a847a', age: 0.35, brow: 'neutral', mouth: 'flat', look: [0, 0] };
export const JU_TRISTE = { ...BIG, mustacheCol: '#8a847a', age: 0.45, brow: 'sad', mouth: 'frown', lid: 0.22, look: [0, -0.2] };
export const JU_CANSADO = { ...BIG, mustacheCol: '#8a847a', age: 0.5, brow: 'sad', mouth: 'flat', lid: 0.4, look: [0, -0.1] };
export const JU_MIEDO = { ...BIG, mustacheCol: '#8a847a', age: 0.35, brow: 'worried', mouth: 'o', pupil: 0.6, look: [0, 0] };
export const JU_LLANTO = { ...BIG, mustacheCol: '#8a847a', age: 0.5, brow: 'sad', mouth: 'cry', open: 0.5, tears: { col: 'clear', k: 0.8 }, look: [0, -0.3] };
export const juViejo = (f) => ({ ...f, mustacheCol: '#f0ece4', age: 1 });
export const TU_MIEDO = { brow: 'worried', mouth: 'o', pupil: 0.6, look: [0, 0] };
export const TU_FELIZ = { brow: 'raised', mouth: 'open', look: [0, 0] };
export const VIEJO_POSE = { lean: 0.22, headX: -0.18, bob: -0.04 };   // espalda encorvada (2001)
