// Personajes de "El Charro Negro" (estilo oficial Gomitas 3D). Los MISMOS modelos en todas las escenas y en la hoja.
import { THREE } from '/engine3d/lib/kit.js';
import { gomita, caballo, bolsaOro, farol } from '/engine3d/lib/gomita3d.js';

// EL HOMBRE: gomita naranja, sombrero de palma, camisa clara, paliacate rojo
export const hombre = () => gomita({ color: 0xff8a2e, hat: 'palma', mustache: true, shoe: 0x5a3a22,
  outfit: { shirt: 0xd8cbac, pants: 0x5a6070, paliacate: 0xffffff, belt: 0x4a2e1c, torsoW: 0.32 } });
// EL CHARRO NEGRO: gomita negro-morada (uva oscura), traje de charro negro con botonadura de plata, sombrero ancho
export const charro = () => gomita({ color: 0x55287a, hat: 'charro', shoe: 0x141018, hand: 0x55287a,
  outfit: { jacket: 0x16121c, pants: 0x16121c, shirtFront: 0xf2eee6, bow: 0x7a1424, buttons: true, belt: 0x16121c, torsoW: 0.35 } });
// LA ABUELA (recuerdo): gomita color miel, rebozo, trenza gris
export const abuela = () => gomita({ color: 0xe6a334, shoe: 0x3a2418, finger: true,
  outfit: { shirt: 0x7a5a8a, sleeve: 0x7a5a8a, skirt: 0x4a3426, rebozo: '#2e3a5a', braid: 0x96928c, torsoW: 0.33 } });
export { caballo, bolsaOro, farol };

// expresiones del Charro
export const CH_NORMAL = { brow: 'smug', mouth: 'salesman', lid: 0.42, glow: false, evil: false, shade: 0.12, pupil: 0.95, look: [0, 0] };
export const CH_TERROR = { brow: 'evil', mouth: 'grin', lid: 0, glow: true, evil: true, shade: 0.55, pupil: 0.8, open: 0.35, look: [0, 0] };
export const HO_NORMAL = { brow: 'neutral', mouth: 'flat', lid: 0, look: [0, 0] };
export const AB_SERIA = { brow: 'neutral', mouth: 'kind', lid: 0.18, look: [0, 0] };
