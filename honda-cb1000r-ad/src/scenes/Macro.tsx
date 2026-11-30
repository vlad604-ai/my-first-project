import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Photo} from '../components/Photo';
import {Flash, Grain, Haze, Vignette} from '../components/FX';
import {SpecTag, Small} from '../components/Type';
import {Target} from '../components/Hud';
import {useLayout} from '../layout';
import {easeIn, easeInOut, easeOut, lerp} from '../lib';
import {PHOTOS, PhotoKey} from '../photos';
import {COLORS} from '../theme';

export type MacroShot = {
  photo: PhotoKey;
  pt: readonly [number, number] | readonly number[];
  /** hauteur de l'image en multiples du petit côté de l'écran */
  zoom: number;
  rotate?: [number, number];
  /** décalage de départ du cadrage (fraction de l'écran) — mouvement de caméra */
  pan?: [number, number];
  index: string;
  label: string;
  note?: string | null;
  target?: boolean;
  shadowSide?: 'left' | 'right';
  exposure?: number;
};

/** Enchaînement de plans macro avec étiquettes techniques et transitions "whip" franches. */
export const Macro: React.FC<{dur: number; shots: MacroShot[]; fast?: boolean}> = ({dur, shots, fast = false}) => {
  const f = useCurrentFrame();
  const {W, H, V, S, u, pad} = useLayout();
  const n = shots.length;
  const len = dur / n;
  const k = Math.min(n - 1, Math.floor(f / len));
  const s = shots[k];
  const lf = f - k * len; // frame locale au plan
  const whipIn = k === 0 ? 0 : lerp(lf, 0, 6, 1, 0, easeOut);
  const whipOut = k === n - 1 ? 0 : lerp(lf, len - 5, len, 0, 1, easeIn);
  const dir = k % 2 === 0 ? 1 : -1;
  const pan = s.pan ?? [0.06 * dir, 0];
  const mv = lerp(lf, 0, len, 0, 1, fast ? easeOut : easeInOut);
  const sx = (V ? W * 0.5 : W * 0.6) + (1 - mv) * pan[0] * W + (whipOut * -0.25 + whipIn * 0.25) * W * dir;
  const sy = (V ? H * 0.42 : H * 0.5) + (1 - mv) * pan[1] * H;
  const zoom = s.zoom * S * lerp(lf, 0, len, 1.12, 1, easeOut);
  const rot = s.rotate ? lerp(lf, 0, len, s.rotate[0], s.rotate[1]) : 0;
  const blur = (whipIn + whipOut) * 26 * u;
  const sweep = lerp(lf, 2, len, -20, 120, easeInOut);
  const tagSize = V ? 118 * u : 104 * u;

  return (
    <AbsoluteFill style={{background: '#020303'}}>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 70% 60% at 55% 45%, #121816 0%, #030404 70%)'}} />
      <Photo photo={s.photo} fx={s.pt[0]} fy={s.pt[1]} sx={sx} sy={sy} height={zoom} rotate={rot}
        exposure={s.exposure ?? 0.92} sweep={sweep} sweepAngle={115} sweepStrength={(s.exposure ?? 0.92) * 0.6} shadowSide={s.shadowSide ?? 'left'} shadow={0.55} blur={blur} />
      <Haze opacity={0.1} seed={k + 7} />
      <Vignette strength={0.85} />
      {s.target !== false && blur < 2 ? <Target x={sx} y={sy} r={70 * u} start={k * len + 4} end={(k + 1) * len} /> : null}
      <AbsoluteFill style={V
        ? {justifyContent: 'flex-start', paddingTop: H * 0.66, paddingLeft: pad, paddingRight: pad}
        : {justifyContent: 'flex-end', paddingBottom: H * 0.14, paddingLeft: pad}}>
        <SpecTag key={k} index={s.index} label={s.label} start={k * len + 3} end={(k + 1) * len + 2} size={tagSize} maxWidth={V ? W - 2 * pad : W * 0.45} />
        {s.note ? (
          <div style={{marginTop: 18 * u, opacity: lerp(f, k * len + 14, k * len + 22, 0, 1)}}>
            <Small size={34 * u} color={COLORS.greenBright} align="left" spacing={0.25}>{s.note}</Small>
          </div>
        ) : null}
      </AbsoluteFill>
      {Array.from({length: n - 1}).map((_, i) => (
        <Flash key={i} at={(i + 1) * len} dur={5} peak={0.35} />
      ))}
      <Grain opacity={0.08} />
    </AbsoluteFill>
  );
};

export const photoPt = (key: PhotoKey, name: string) => (PHOTOS[key].pts as Record<string, readonly number[]>)[name];
