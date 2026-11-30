import {Easing, interpolate} from 'remotion';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);
export const easeIn = Easing.bezier(0.7, 0, 0.84, 0);

export const lerp = (f: number, a: number, b: number, from: number, to: number, ease = easeInOut) =>
  b <= a ? (f < a ? from : to) : interpolate(f, [a, b], [from, to], {...clamp, easing: ease});

/** opacité 0→1→0 avec fondus d'entrée/sortie */
export const fade = (f: number, start: number, end: number, fin = 8, fout = 8) =>
  Math.min(lerp(f, start, start + fin, 0, 1, easeOut), lerp(f, end - fout, end, 1, 0, easeIn));

export const sec = (s: number, fps = 30) => Math.round(s * fps);

/** pseudo-aléatoire déterministe */
export const rand = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
