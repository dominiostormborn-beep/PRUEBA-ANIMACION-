// Personajes de "La Llorona" (estilo oficial Gomitas 3D). Los MISMOS modelos en todas las escenas y en la hoja.
import { THREE } from '/engine3d/lib/kit.js';
import { gomita, caballo } from '/engine3d/lib/gomita3d.js';

// EL HOMBRE (el de siempre): gomita naranja, sombrero de palma, camisa clara, paliacate rojo
export const hombre = () => gomita({ color: 0xff8a2e, hat: 'palma', mustache: true, shoe: 0x5a3a22,
  outfit: { shirt: 0xd8cbac, pants: 0x5a6070, paliacate: 0xffffff, belt: 0x4a2e1c, torsoW: 0.32 } });
// MARÍA en vida: gomita rosada, cabello negro largo y lacio, blusa bordada y falda sencilla de pueblo
export const MARIA_SKIN = 0xf7a3a0;
export const maria = () => gomita({ color: MARIA_SKIN, shoe: 0x6a4026, hair: { color: 0x0c0a12, len: 0.82 },
  outfit: { shirt: 0xf4ecdc, sleeve: 0xf4ecdc, collar: true, torsoW: 0.31 }, dress: { color: 0x34558a, len: 0.8, flare: 0.33 } });
// LA LLORONA (fantasma): gomita blanca-azulada translúcida, cabello negro largo, vestido blanco largo que flota, sin pies
export const LLORONA_SKIN = 0xdce8ff;
export const llorona = () => { const g = gomita({ color: LLORONA_SKIN, hand: LLORONA_SKIN, noLegs: true, hair: { color: 0x07060c, len: 1.0 },
  outfit: { shirt: 0xeef3ff, sleeve: 0xeef3ff, torsoW: 0.31 }, dress: { color: 0xf0f4ff, len: 1.12, flare: 0.46, ghost: true } });
  g.ghost(1); return g; };
// EL HOMBRE RICO: gomita color miel, bombín elegante y traje de época
export const rico = () => gomita({ color: 0xe8a33a, hat: 'bombin', hatColor: 0x2a2018, mustache: true, shoe: 0x14100c,
  outfit: { jacket: 0x2e2434, pants: 0x2e2434, shirtFront: 0xf6f2ea, bow: 0x16121a, belt: 0x2e2434, torsoW: 0.36 } });
// LA OTRA MUJER: gomita rosa, vestido elegante color vino, collar de perlas, chongo
export const otra = () => gomita({ color: 0xff9ac4, shoe: 0x2a1018, hair: { color: 0x3a2214, style: 'bun' },
  outfit: { shirt: 0x7a1f4a, sleeve: 0x7a1f4a, necklace: true, torsoW: 0.31 }, dress: { color: 0x7a1f4a, len: 0.86, flare: 0.46 } });
// LOS DOS HIJOS: gomitas pequeñas, caras alegres (sólo vivos y jugando)
export const nino = () => gomita({ color: 0x7ed36a, scale: 0.6, shoe: 0x5a3a22, outfit: { shirt: 0xf4f0e6, pants: 0x7a5434, torsoW: 0.32 } });
export const nina = () => gomita({ color: 0xc8a0ff, scale: 0.57, shoe: 0x8a3a4a, hair: { color: 0x2a1a10, style: 'pigtails' },
  outfit: { shirt: 0xffcf4a, sleeve: 0xffcf4a, torsoW: 0.3 }, dress: { color: 0xffcf4a, len: 0.74, flare: 0.3 } });
// LA ABUELA (igual que en El Charro Negro) y el niño al que le advierte
export const abuela = () => gomita({ color: 0xe6a334, shoe: 0x3a2418, finger: true,
  outfit: { shirt: 0x7a5a8a, sleeve: 0x7a5a8a, skirt: 0x4a3426, rebozo: '#2e3a5a', braid: 0x96928c, torsoW: 0.33 } });
export const nieto = () => gomita({ color: 0x5ac8e8, scale: 0.62, shoe: 0x3a2a1a, outfit: { shirt: 0xd84a3a, pants: 0x3a4a6a, torsoW: 0.32 } });
// MEXICAS: tilma, máxtlatl, orejeras de oro; un guerrero con penacho
export const mexica = (k = 0) => [
  () => gomita({ color: 0xc27a3c, hat: 'penacho', hatColor: 0xc8302a, shoe: 0x6a4020, outfit: { bare: true, loin: 0xf0e8d0, loinTrim: 0xc8302a, cape: 0xe8782a, capeTrim: 0x1a1a1a, earplugs: true, torsoW: 0.33 } }),
  () => gomita({ color: 0xa8642e, hat: 'banda', hatColor: 0xe8e0cc, shoe: 0x6a4020, outfit: { bare: true, loin: 0xe8e0cc, loinTrim: 0x2a6a8a, cape: 0xf0ead8, capeTrim: 0x2a6a8a, earplugs: true, torsoW: 0.33 } }),
  () => gomita({ color: 0xd08a4a, shoe: 0x6a4020, hair: { color: 0x0c0a12, len: 0.7 }, outfit: { shirt: 0xf0e8d8, sleeve: 0xf0e8d8, collar: true, torsoW: 0.31 }, dress: { color: 0xf0e8d8, len: 0.8, flare: 0.32 } }),
  () => gomita({ color: 0xb87038, hat: 'banda', hatColor: 0xc8302a, shoe: 0x6a4020, outfit: { bare: true, loin: 0xe8e0cc, loinTrim: 0xc8302a, cape: 0x3a7a6a, capeTrim: 0xf0e8d0, earplugs: true, torsoW: 0.33 } }),
][k % 4]();
// caballo café del carruaje (detallado, ojos normales, sin silla, con arnés)
export const caballoTiro = () => caballo({ color: 0x7a4626, eye: null, saddle: false, harness: true, mane: 0x2a1a10 });
export { caballo };

// expresiones
export const HO_NORMAL = { brow: 'neutral', mouth: 'flat', lid: 0, look: [0, 0] };
export const HO_MIEDO = { brow: 'worried', mouth: 'o', pupil: 0.62, lid: 0, look: [0, 0] };
export const MA_DULCE = { brow: 'kind', mouth: 'smile', lashes: true, blush: 0.6, look: [0, 0] };
export const MA_TRISTE = { brow: 'sad', mouth: 'frown', lashes: true, blush: 0.2, tears: { col: 'clear', k: 1 }, look: [0, 0] };
export const MA_LLANTO = { brow: 'sad', mouth: 'cry', open: 1, lashes: true, tears: { col: 'clear', k: 1 }, look: [0, 0.2] };
export const MA_RABIA = { brow: 'angry', mouth: 'grit', lashes: true, tears: { col: 'clear', k: 0.7 }, look: [0, 0] };
// fantasma vagando (pena) y CARA TENEBROSA (grito)
export const LL_VAGA = { hollow: true, tears: { col: 'black', k: 0.8 }, mouth: 'cry', open: 0.5, brow: 'sad', hairCover: 0.35, emis: 0.22, lashes: false };
export const LL_TERROR = { hollow: true, tears: { col: 'black', k: 1 }, mouth: 'scream', open: 1, brow: 'sad', hairCover: 0.75, emis: 0.18, lashes: false };
export const RI_NORMAL = { brow: 'smug', mouth: 'smile', look: [0, 0] };
export const OT_NORMAL = { brow: 'smug', mouth: 'smile', lashes: true, blush: 0.4, look: [0, 0] };
export const NI_FELIZ = { brow: 'raised', mouth: 'open', blush: 0.5, look: [0, 0] };
export const AB_SERIA = { brow: 'neutral', mouth: 'kind', lid: 0.18, look: [0, 0] };
export const MX_MIEDO = { brow: 'worried', mouth: 'o', pupil: 0.6, look: [0, 0.1] };
