import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Photo} from '../components/Photo';
import {Flash, Glow, Grain, Haze, Vignette} from '../components/FX';
import {MaskText} from '../components/Type';
import {useLayout} from '../layout';
import {easeInOut, easeOut, lerp} from '../lib';
import {CONFIG} from '../config';
import {PHOTOS} from '../photos';

/** SCÈNE 1 — quasi-noir, lumière qui traverse le réservoir, allumage du phare, accroche. */
export const S1Ignition: React.FC<{dur: number; igniteAt: number; showText?: boolean}> = ({dur, igniteAt, showText = true}) => {
  const f = useCurrentFrame();
  const {W, H, V, S, u, pad} = useLayout();
  const cutB = igniteAt - 6; // passage au gros plan phare juste avant l'allumage
  const p = PHOTOS.front34.pts;

  // Plan A : réservoir dans le noir, balayage lumineux
  const aSweep = lerp(f, 4, cutB, -25, 125, easeInOut);
  // Plan B : phare, allumage synchronisé avec le moteur
  const ign = f >= igniteAt ? Math.min(1, (f - igniteAt) / 3) : 0;
  const flicker = f >= igniteAt && f < igniteAt + 5 ? [1, 0.3, 1, 0.6, 1][f - igniteAt] : 1;
  const glow = ign * flicker;
  const push = lerp(f, cutB, dur, 1, 1.12, easeOut);
  const hx = W * 0.5;
  const hy = V ? H * 0.4 : H * 0.44;
  const hookY = V ? H * 0.64 : H * 0.7;
  const words = CONFIG.copy.hook.split(' ');
  const mid = Math.min(2, words.length - 1); // « CERTAINES MACHINES » / « NE VIEILLISSENT PAS. »
  const line1 = words.slice(0, mid).join(' ');
  const line2 = words.slice(mid).join(' ');

  return (
    <AbsoluteFill style={{background: '#000'}}>
      {f < cutB ? (
        <Photo photo="front34" fx={p.tank[0]} fy={p.tank[1]} sx={W * 0.5} sy={H * 0.5} height={S * 3.1 * lerp(f, 0, cutB, 1.06, 1)}
          exposure={0.14} sweep={aSweep} sweepAngle={70} sweepStrength={0.95} rotate={-4} />
      ) : (
        <>
          <Photo photo="front34" fx={p.headlight[0]} fy={p.headlight[1]} sx={hx} sy={hy} height={S * 3.4 * push}
            exposure={0.12 + 0.28 * glow} shadowSide="right" shadow={0.6} rim={0.25 * glow} />
          <Glow x={hx} y={hy} r={S * 0.38 * (0.9 + 0.1 * push)} intensity={0.85 * glow} />
          <Glow x={hx} y={hy} r={S * 0.9} intensity={0.18 * glow} color="200,240,225" />
        </>
      )}
      <Haze opacity={0.08 + 0.08 * glow} />
      <Vignette strength={0.9} />
      {showText ? (
        <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center', paddingTop: hookY, paddingLeft: pad, paddingRight: pad}}>
          <MaskText text={line1} start={igniteAt + 8} end={dur + 4} size={V ? 96 * u : 100 * u} weight={300} tracking={[0.3, 0.12]} maxWidth={W - 2 * pad} />
          <MaskText text={line2} start={igniteAt + 16} end={dur + 4} size={V ? 96 * u : 100 * u} weight={600} tracking={[0.3, 0.08]} maxWidth={W - 2 * pad} />
        </AbsoluteFill>
      ) : null}
      <Flash at={dur - 1} dur={10} peak={0.85} color="225,255,240" />
      <Grain opacity={0.09} />
    </AbsoluteFill>
  );
};
