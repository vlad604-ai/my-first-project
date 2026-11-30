import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Photo} from '../components/Photo';
import {Flash, Grain, Haze, Studio, Vignette} from '../components/FX';
import {MaskText} from '../components/Type';
import {useLayout} from '../layout';
import {easeInOut, easeOut, lerp} from '../lib';
import {CONFIG} from '../config';
import {COLORS} from '../theme';

/** SCÈNE 6 — retour au studio, plan héroïque de trois-quarts avant, lumière latérale. */
export const S6Hero: React.FC<{dur: number; aAt: number; bAt: number}> = ({dur, aAt, bAt}) => {
  const f = useCurrentFrame();
  const {W, H, V, u, pad} = useLayout();
  const push = lerp(f, 0, dur, 1, 1.07, easeInOut);
  const h = (V ? H * 0.6 : H * 0.88) * push;
  const cx = V ? W * 0.5 : W * 0.71;
  const cy = V ? H * 0.64 : H * 0.55;
  const bottom = cy + 0.45 * h;
  const size = V ? 124 * u : 120 * u;
  const lineW = lerp(f, bAt + 12, bAt + 30, 0, (V ? 360 : 300) * u, easeOut);
  return (
    <AbsoluteFill>
      <Studio light={0.8} floorY={bottom / H - 0.012} drift={lerp(f, 0, dur, 0, -W * 0.04)} />
      <Haze opacity={0.16} seed={11} />
      <Photo photo="front34" fx={0.5} fy={0.55} sx={cx} sy={cy} height={h} exposure={lerp(f, 0, 20, 0.6, 0.95, easeOut)}
        shadowSide="right" shadow={0.72} rim={0.4} reflection={0.2} groundFog={0.95}
        sweep={lerp(f, 10, dur, -20, 125, easeInOut)} sweepAngle={75} sweepStrength={0.45} />
      {/* lumière latérale rasante */}
      <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(200,240,220,0.10) 0%, rgba(0,0,0,0) 45%)', mixBlendMode: 'screen'}} />
      <Vignette strength={0.75} />
      <AbsoluteFill style={V
        ? {alignItems: 'center', paddingTop: H * 0.1, paddingLeft: pad, paddingRight: pad}
        : {alignItems: 'flex-start', justifyContent: 'center', paddingLeft: pad}}>
        <MaskText text={CONFIG.copy.timeA} start={aAt} end={dur + 4} size={size * 0.72} weight={300} tracking={[0.6, 0.2]} align={V ? 'center' : 'left'} color={COLORS.chrome} />
        <div style={{height: 22 * u}} />
        <MaskText text={V ? CONFIG.copy.timeB : CONFIG.copy.timeB.replace('\n', ' ')} start={bAt} end={dur + 4} size={size} weight={800} tracking={[0.2, 0.03]} stagger={4} align={V ? 'center' : 'left'} maxWidth={V ? W - 2 * pad : W * 0.42} />
        <div style={{height: 4 * u, width: lineW, background: `linear-gradient(90deg, ${COLORS.greenBright}, rgba(61,220,151,0))`, marginTop: 18 * u, alignSelf: V ? 'center' : 'flex-start'}} />
      </AbsoluteFill>
      <Flash at={0} dur={8} peak={0.5} />
      <Grain opacity={0.07} />
    </AbsoluteFill>
  );
};
