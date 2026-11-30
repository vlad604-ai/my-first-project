import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Photo} from '../components/Photo';
import {NightRoad, ZoomStreaks} from '../components/City';
import {Flash, Grain, Haze, Vignette} from '../components/FX';
import {MaskText} from '../components/Type';
import {useLayout} from '../layout';
import {easeInOut, easeOut, lerp, rand} from '../lib';
import {PHOTOS} from '../photos';

/** SCÈNE 5 — séquence dynamique de nuit : travelling latéral, caméra basse, plan de face.
 *  Conduite maîtrisée : vitesse suggérée par la parallaxe, aucun comportement dangereux. */
export const S5Ride: React.FC<{dur: number; words: string[]; shots?: ('side' | 'low' | 'front')[]}> = ({
  dur, words, shots = ['side', 'low', 'front'],
}) => {
  const f = useCurrentFrame();
  const {W, H, V, u, pad} = useLayout();
  const n = shots.length;
  const len = dur / n;
  const k = Math.min(n - 1, Math.floor(f / len));
  const lf = f - k * len;
  const shot = shots[k];
  const shake = (i: number, a: number) => (rand(Math.floor(f) * 3 + i) - 0.5) * a;
  const bob = Math.sin(f * 0.9) * 2.2 * u + shake(1, 1.5 * u);
  const lampSweep = ((f * 5.5) % 190) - 40; // reflets des lampadaires qui glissent sur le réservoir
  const word = words[k] ?? '';
  const txtSize = V ? 150 * u : 150 * u;

  let content: React.ReactNode = null;
  if (shot === 'side') {
    const h = V ? W * 1.02 : H * 0.66;
    const cy = V ? H * 0.6 : H * 0.6;
    const cx = W * 0.5 + lerp(lf, 0, len, W * 0.05, -W * 0.03, easeInOut); // travelling légèrement plus rapide que la moto
    content = (
      <>
        <NightRoad speed={70 * u} horizon={(cy - h * 0.02) / H} />
        <Photo photo="side" fx={0.5} fy={0.55} sx={cx} sy={cy + bob} height={h} exposure={0.82} sweep={lampSweep}
          sweepAngle={95} sweepStrength={0.6} shadowSide="left" shadow={0.45} rim={0.3} reflection={0.18} />
      </>
    );
  } else if (shot === 'low') {
    const h = (V ? W * 1.9 : H * 1.25) * lerp(lf, 0, len, 1.0, 1.08);
    const p = PHOTOS.side.pts.tank;
    const sy = V ? H * 0.45 : H * 0.42;
    content = (
      <>
        <NightRoad speed={90 * u} horizon={0.7} offset={300} />
        <Photo photo="side" fx={p[0]} fy={p[1]} sx={W * 0.48} sy={sy + bob * 1.5} height={h} rotate={-3 + shake(2, 0.3)}
          exposure={0.85} sweep={lampSweep * 1.2} sweepAngle={80} sweepStrength={0.75} shadowSide="left" shadow={0.4} rim={0.35} />
      </>
    );
  } else {
    const p = PHOTOS.front34.pts.center;
    const grow = lerp(lf, 0, len, 0.86, 1.04, easeOut);
    const h = (V ? H * 0.66 : H * 0.95) * grow;
    content = (
      <>
        <NightRoad speed={25 * u} horizon={0.62} offset={900} />
        <ZoomStreaks opacity={0.5} cy={0.55} />
        <Photo photo="front34" fx={p[0]} fy={p[1]} sx={W * 0.5 + shake(3, 2 * u)} sy={(V ? H * 0.6 : H * 0.56) + bob} height={h}
          exposure={0.8} shadowSide="right" shadow={0.5} rim={0.4} reflection={0.16} groundFog={0.9} sweep={lampSweep} sweepAngle={60} sweepStrength={0.5} />
      </>
    );
  }

  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(1.03) translate(${shake(5, 3 * u)}px, ${shake(6, 2 * u)}px)`}}>{content}</AbsoluteFill>
      <Haze opacity={0.07} tint="140,190,170" seed={k + 20} />
      <Vignette strength={0.8} />
      <AbsoluteFill style={V
        ? {justifyContent: 'flex-start', alignItems: 'center', paddingTop: H * 0.13, paddingLeft: pad, paddingRight: pad}
        : {justifyContent: 'flex-start', alignItems: 'flex-start', paddingTop: H * 0.1, paddingLeft: pad}}>
        <div style={{transform: `skewX(-8deg) translateX(${lerp(lf, 0, len, 30 * u, -30 * u)}px)`}}>
          <MaskText key={k} text={word} start={k * len + 4} end={(k + 1) * len + 1} size={txtSize} weight={800} tracking={[0.18, 0.02]} stagger={4} align={V ? 'center' : 'left'} maxWidth={V ? W - 2 * pad : W * 0.6} />
        </div>
      </AbsoluteFill>
      {Array.from({length: n - 1}).map((_, i) => <Flash key={i} at={(i + 1) * len} dur={4} peak={0.4} />)}
      <Flash at={0} dur={8} peak={0.6} />
      <Grain opacity={0.09} />
    </AbsoluteFill>
  );
};

