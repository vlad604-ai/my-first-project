import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Photo} from '../components/Photo';
import {Flash, Grain, Haze, LightLines, Studio, Vignette} from '../components/FX';
import {MaskText} from '../components/Type';
import {useLayout} from '../layout';
import {easeInOut, easeOut, lerp} from '../lib';
import {CONFIG} from '../config';
import {COLORS} from '../theme';

/** SCÈNE 2 — révélation dans le hangar, pseudo-orbite lente, lignes lumineuses, titre. */
export const S2Reveal: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame();
  const {W, H, V, u, pad} = useLayout();
  const v = CONFIG.vehicle;
  const t = f / dur;
  const bikeH = V ? W * 1.12 * (960 / 1193) : H * 0.74;
  const cx = V ? W * 0.5 : W * 0.62;
  const cy = V ? H * 0.63 : H * 0.57;
  const zoom = lerp(f, 0, dur, 1.0, 1.08, easeInOut);
  const orbit = lerp(f, 0, dur, 1, -1, easeInOut); // dérive latérale = orbite simulée
  const bottom = cy + 0.45 * bikeH * zoom;
  const exposure = lerp(f, 0, 30, 0.12, 0.95, easeOut);
  const sweep = lerp(f, 6, dur * 0.7, -20, 125, easeInOut);
  const title = V ? 230 * u : 200 * u;

  return (
    <AbsoluteFill>
      <Studio light={lerp(f, 0, 30, 0.2, 1)} floorY={bottom / H - 0.012} drift={orbit * W * 0.06} />
      <Haze opacity={0.14} seed={4} />
      <Photo photo="side34" fx={0.5} fy={0.55} sx={cx + orbit * W * 0.04} sy={cy} height={bikeH * zoom}
        exposure={exposure} sweep={sweep} sweepAngle={100} sweepStrength={0.7} shadowSide="left"
        shadow={lerp(f, 0, dur, 0.55, 0.35)} rim={lerp(f, 0, 40, 0, 0.55)} reflection={0.22} groundFog={0.9} rotate={orbit * -0.6} />
      <LightLines progress={lerp(f, 0, 50, 0, 1, easeInOut)} opacity={lerp(f, 40, 55, 1, 0)} />
      <Vignette strength={0.7} />
      <AbsoluteFill style={V
        ? {alignItems: 'center', paddingTop: H * 0.1, paddingLeft: pad, paddingRight: pad}
        : {alignItems: 'flex-start', justifyContent: 'center', paddingLeft: pad, paddingBottom: H * 0.06}}>
        <MaskText text={v.brand} start={14} end={dur + 4} size={46 * u} weight={500} color={COLORS.silver} tracking={[1.2, 0.62]} align={V ? 'center' : 'left'} />
        <div style={{height: 10 * u}} />
        <MaskText text={v.model} start={20} end={dur + 4} size={title} weight={800} tracking={[0.3, 0.01]} lineHeight={0.86} align={V ? 'center' : 'left'} />
        <MaskText text={v.variant} start={27} end={dur + 4} size={title * 0.5} weight={300} tracking={[0.8, 0.42]} align={V ? 'center' : 'left'} />
        <div style={{height: 14 * u}} />
        <div style={{display: 'flex', alignItems: 'center', gap: 22 * u, flexDirection: 'row'}}>
          <div style={{height: 3 * u, width: lerp(f, 34, 54, 0, 90 * u, easeOut), background: COLORS.greenBright}} />
          <MaskText text={String(v.year)} start={36} end={dur + 4} size={title * 0.48} weight={600} tracking={[0.6, 0.2]} outline />
          <div style={{height: 3 * u, width: lerp(f, 34, 54, 0, 90 * u, easeOut), background: COLORS.greenBright, display: V ? 'block' : 'none'}} />
        </div>
      </AbsoluteFill>
      <Flash at={0} dur={12} peak={0.8} color="225,255,240" />
      <Grain opacity={0.07} />
    </AbsoluteFill>
  );
};
