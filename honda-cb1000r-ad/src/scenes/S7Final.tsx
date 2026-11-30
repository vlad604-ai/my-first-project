import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {Photo} from '../components/Photo';
import {Flash, Grain, Haze, Vignette} from '../components/FX';
import {MaskText, Small} from '../components/Type';
import {useLayout} from '../layout';
import {easeIn, easeOut, lerp} from '../lib';
import {CONFIG} from '../config';
import {COLORS, FONT} from '../theme';

/** SCÈNE 7 — packshot final sur fond noir premium, mise en vente, appel à l'action, fondu au noir.
 *  lightAt : frame de l'impact (fin de la coupure musicale) où la moto s'illumine. */
export const S7Final: React.FC<{dur: number; lightAt: number; taglineAt: number; still?: boolean}> = ({dur, lightAt, taglineAt, still = false}) => {
  const frame = useCurrentFrame();
  const f = still ? dur - 30 : frame;
  const {W, H, V, u, pad} = useLayout();
  const c = CONFIG;
  const lit = lerp(f, lightAt - 2, lightAt + 6, 0, 1, easeOut);
  const h = V ? W * 0.98 * (960 / 1193) : H * 0.6;
  const cx = V ? W * 0.5 : W * 0.33;
  const cy = V ? H * 0.43 : H * 0.5;
  const fadeOut = still ? 0 : lerp(frame, dur - 18, dur, 0, 1, easeIn);
  const al = V ? 'center' : 'left';
  const chips = [c.sale.price, c.sale.mileage, c.verifiedSpecs.power, c.sale.location].filter(Boolean) as string[];
  const tagSize = V ? 66 * u : 60 * u;

  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 60% 45% at 50% 40%, #0F1513 0%, #020303 70%)', opacity: 0.4 + 0.6 * lit}} />
      {/* faisceau zénithal */}
      <div style={{
        position: 'absolute', left: cx - W * 0.4, top: 0, width: W * 0.8, height: cy + h * 0.5,
        background: 'linear-gradient(180deg, rgba(220,245,232,0.14), rgba(220,245,232,0))',
        clipPath: 'polygon(38% 0, 62% 0, 100% 100%, 0 100%)', filter: `blur(${30 * u}px)`, opacity: lit,
      }} />
      <div style={{position: 'absolute', left: cx - h * 0.9, top: cy + h * 0.38, width: h * 1.8, height: h * 0.22, background: 'radial-gradient(ellipse, rgba(160,220,195,0.2), rgba(0,0,0,0) 70%)', opacity: lit}} />
      <Photo photo="side34" fx={0.5} fy={0.55} sx={cx} sy={cy} height={h * lerp(f, 0, dur, 1, 1.04)} exposure={0.05 + 0.9 * lit}
        shadowSide="left" shadow={0.35} rim={0.5 * lit} reflection={0.25 * lit} groundFog={0.9}
        sweep={lerp(f, lightAt, lightAt + 40, -20, 125)} sweepAngle={100} sweepStrength={0.6} />
      <Haze opacity={0.1 * lit} seed={31} />
      <Vignette strength={0.7} />

      {/* titre (en haut en vertical / à droite en paysage) */}
      <AbsoluteFill style={V
        ? {alignItems: 'center', paddingTop: H * 0.085, paddingLeft: pad, paddingRight: pad}
        : {alignItems: 'flex-start', justifyContent: 'center', paddingLeft: W * 0.56, paddingRight: pad * 0.6}}>
        <MaskText text={`${c.vehicle.brand} ${c.vehicle.model} ${c.vehicle.variant}`} start={2} end={dur + 30} size={V ? 92 * u : 84 * u} weight={800} tracking={[0.2, 0.03]} align={al} maxWidth={V ? W - 2 * pad : W * 0.4} />
        <MaskText text={String(c.vehicle.year)} start={8} end={dur + 30} size={V ? 64 * u : 58 * u} weight={300} tracking={[0.9, 0.5]} align={al} color={COLORS.chrome} />
        {!V ? <LowerBlock /> : null}
      </AbsoluteFill>
      {V ? (
        <AbsoluteFill style={{alignItems: 'center', paddingTop: H * 0.635, paddingLeft: pad, paddingRight: pad}}>
          <LowerBlock />
        </AbsoluteFill>
      ) : null}

      {c.disclaimer.show ? (
        <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: V ? H * 0.035 : H * 0.03, paddingLeft: pad, paddingRight: pad}}>
          <Small size={V ? 19 * u : 17 * u} opacity={0.55 * lerp(f, 20, 40, 0, 1)} spacing={0.02}>{c.disclaimer.text}</Small>
        </AbsoluteFill>
      ) : null}
      <Flash at={lightAt} dur={10} peak={0.45} color="215,255,235" />
      <Grain opacity={0.07} />
      <AbsoluteFill style={{background: '#000', opacity: fadeOut}} />
    </AbsoluteFill>
  );

  function LowerBlock() {
    const pill = lerp(f, lightAt, lightAt + 16, 0, 1, easeOut);
    return (
      <div style={{display: 'flex', flexDirection: 'column', alignItems: V ? 'center' : 'flex-start', marginTop: V ? 0 : 40 * u}}>
        <div style={{
          border: `2px solid ${COLORS.greenBright}`, padding: `${12 * u}px ${30 * u}px`, opacity: pill,
          transform: `scale(${0.92 + 0.08 * pill})`, background: 'rgba(31,163,106,0.14)',
          fontFamily: FONT, fontWeight: 700, fontSize: V ? 50 * u : 44 * u, letterSpacing: '0.18em', color: COLORS.white,
          clipPath: `inset(0 ${(1 - pill) * 50}% 0 ${(1 - pill) * 50}%)`,
        }}>{c.copy.forSale}</div>
        {chips.length ? (
          <div style={{display: 'flex', gap: 14 * u, marginTop: 22 * u, opacity: lerp(f, lightAt + 8, lightAt + 20, 0, 1), flexWrap: 'wrap', justifyContent: V ? 'center' : 'flex-start'}}>
            {chips.map((t) => (
              <div key={t} style={{fontFamily: FONT, fontWeight: 600, fontSize: V ? 40 * u : 34 * u, color: COLORS.chrome, letterSpacing: '0.08em', padding: `${4 * u}px ${16 * u}px`, borderLeft: `3px solid ${COLORS.green}`}}>{t}</div>
            ))}
          </div>
        ) : null}
        <div style={{height: 34 * u}} />
        <MaskText text={c.copy.tagline} start={taglineAt} end={dur + 30} size={tagSize} weight={300} italic upper={false} tracking={[0.12, 0.01]} align={V ? 'center' : 'left'} />
        <div style={{height: 30 * u}} />
        <div style={{opacity: lerp(f, taglineAt + 18, taglineAt + 30, 0, 1), display: 'flex', flexDirection: 'column', alignItems: V ? 'center' : 'flex-start'}}>
          <div style={{fontFamily: FONT, fontWeight: 600, fontSize: V ? 44 * u : 34 * u, letterSpacing: `${lerp(f, taglineAt + 18, taglineAt + 45, 0.35, 0.16, easeOut)}em`, color: COLORS.white, whiteSpace: 'nowrap'}}>{c.seller.cta}</div>
          {c.seller.contact ? <div style={{fontFamily: FONT, fontWeight: 500, fontSize: V ? 40 * u : 34 * u, color: COLORS.greenBright, marginTop: 10 * u, letterSpacing: '0.1em'}}>{c.seller.contact}</div> : null}
        </div>
      </div>
    );
  }
};
