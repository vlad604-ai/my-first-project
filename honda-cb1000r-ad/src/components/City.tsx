import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {rand} from '../lib';

/** Ville nocturne contemporaine + asphalte humide, en travelling latéral (parallaxe multi-couches).
 *  speed : px/frame de la couche la plus proche. horizon : position de la ligne d'horizon (0–1). */
export const NightRoad: React.FC<{speed?: number; horizon?: number; offset?: number}> = ({speed = 60, horizon = 0.6, offset = 0}) => {
  const f = useCurrentFrame() + offset;
  const {width, height} = useVideoConfig();
  const hy = horizon * height;
  const S = Math.max(width, height);
  const wrap = (x: number, span: number) => ((x % span) + span) % span;

  // bâtiments (couche lointaine, lente)
  const buildings = Array.from({length: 26}).map((_, k) => {
    const bw = S * (0.06 + rand(k) * 0.08);
    const bh = height * (0.12 + rand(k + 50) * 0.3);
    const span = S * 2.2;
    const x = wrap(k * (span / 26) - f * speed * 0.08, span) - S * 0.3;
    return {x, bw, bh, k};
  });
  // lampadaires (couche intermédiaire)
  const lampSpan = S * 0.55;
  const lamps = Array.from({length: 8}).map((_, k) => wrap(k * lampSpan - f * speed * 0.55, lampSpan * 8) - lampSpan);
  // bokeh lointains
  const bokeh = Array.from({length: 22}).map((_, k) => ({
    x: wrap(rand(k) * S * 3 - f * speed * 0.22, S * 3) - S * 0.5,
    y: hy - height * (0.02 + rand(k + 9) * 0.2),
    r: S * (0.006 + rand(k + 4) * 0.018),
    c: rand(k + 2) > 0.6 ? '255,170,90' : rand(k + 3) > 0.5 ? '120,230,180' : '230,240,255',
  }));
  // marquages au sol (rapides)
  const dashSpan = S * 0.42;
  const dashes = Array.from({length: 10}).map((_, k) => wrap(k * dashSpan - f * speed * 1.4, dashSpan * 10) - dashSpan);

  return (
    <AbsoluteFill style={{background: '#020304', overflow: 'hidden'}}>
      {/* ciel */}
      <div style={{position: 'absolute', inset: 0, height: hy, background: 'linear-gradient(180deg, #020405 0%, #06100E 60%, #0E1A18 100%)'}} />
      {/* skyline */}
      {buildings.map(({x, bw, bh, k}) => (
        <div key={k} style={{position: 'absolute', left: x, top: hy - bh, width: bw, height: bh, background: '#050909', borderTop: '1px solid rgba(120,160,150,0.08)'}}>
          {Array.from({length: 10}).map((_, j) => (
            rand(k * 13 + j) > 0.55 ? (
              <div key={j} style={{
                position: 'absolute', left: `${10 + rand(k + j * 7) * 75}%`, top: `${8 + rand(j + k * 3) * 80}%`,
                width: S * 0.004, height: S * 0.006, background: rand(j + k) > 0.7 ? 'rgba(255,200,130,0.55)' : 'rgba(200,235,225,0.35)',
              }} />
            ) : null
          ))}
        </div>
      ))}
      {/* brume d'horizon */}
      <div style={{position: 'absolute', left: 0, top: hy - height * 0.15, width, height: height * 0.2, background: 'linear-gradient(180deg, rgba(40,70,62,0) 0%, rgba(40,70,62,0.35) 80%, rgba(40,70,62,0) 100%)'}} />
      {/* bokeh */}
      {bokeh.map((b, k) => (
        <div key={k} style={{
          position: 'absolute', left: b.x - b.r * 2.5, top: b.y - b.r, width: b.r * 5, height: b.r * 2, borderRadius: '50%',
          background: `radial-gradient(ellipse, rgba(${b.c},0.7) 0%, rgba(${b.c},0) 70%)`, mixBlendMode: 'screen',
        }} />
      ))}
      {/* lampadaires : mât + halo + traînée */}
      {lamps.map((x, k) => (
        <React.Fragment key={k}>
          <div style={{position: 'absolute', left: x, top: hy - height * 0.42, width: S * 0.005, height: height * 0.42, background: 'linear-gradient(180deg, #1a2220, #0b0f0e)', filter: `blur(${speed * 0.08}px)`}} />
          <div style={{
            position: 'absolute', left: x - S * 0.25, top: hy - height * 0.47, width: S * 0.5, height: S * 0.07, borderRadius: '50%',
            background: 'radial-gradient(ellipse, rgba(255,226,180,0.85) 0%, rgba(255,190,120,0.25) 30%, rgba(255,190,120,0) 70%)', mixBlendMode: 'screen',
          }} />
        </React.Fragment>
      ))}
      {/* asphalte humide */}
      <div style={{position: 'absolute', left: 0, top: hy, width, height: height - hy, background: 'linear-gradient(180deg, #0D1311 0%, #070A09 40%, #020303 100%)'}} />
      {/* reflets des lampadaires sur le sol mouillé (étirés verticalement) */}
      {lamps.map((x, k) => (
        <div key={k} style={{
          position: 'absolute', left: x - S * 0.06, top: hy, width: S * 0.12, height: (height - hy) * 0.95,
          background: 'linear-gradient(180deg, rgba(255,210,150,0.45) 0%, rgba(255,190,120,0.12) 50%, rgba(255,190,120,0) 100%)',
          filter: `blur(${S * 0.012}px)`, mixBlendMode: 'screen',
        }} />
      ))}
      {bokeh.slice(0, 10).map((b, k) => (
        <div key={k} style={{
          position: 'absolute', left: b.x - b.r, top: hy + (hy - b.y) * 0.5, width: b.r * 2, height: (height - hy) * 0.5,
          background: `linear-gradient(180deg, rgba(${b.c},0.35), rgba(${b.c},0))`, filter: `blur(${S * 0.006}px)`, mixBlendMode: 'screen',
        }} />
      ))}
      {/* marquages flous de vitesse */}
      {dashes.map((x, k) => (
        <div key={k} style={{
          position: 'absolute', left: x, top: hy + (height - hy) * 0.62, width: S * 0.22, height: S * 0.008,
          background: 'rgba(220,225,220,0.5)', filter: `blur(${speed * 0.12}px)`,
        }} />
      ))}
      {/* traînées lumineuses rapides au premier plan */}
      {[0, 1, 2].map((k) => {
        const x = wrap(rand(k + 30) * S * 4 - f * speed * 2.2, S * 4) - S;
        return (
          <div key={k} style={{
            position: 'absolute', left: x, top: hy + (height - hy) * (0.85 + k * 0.05), width: S * 0.9, height: S * 0.004,
            background: 'linear-gradient(90deg, rgba(61,220,151,0), rgba(61,220,151,0.6), rgba(255,255,255,0))', filter: 'blur(2px)',
          }} />
        );
      })}
    </AbsoluteFill>
  );
};

/** Traînées radiales (effet de vitesse vers la caméra) */
export const ZoomStreaks: React.FC<{opacity?: number; cx?: number; cy?: number}> = ({opacity = 0.5, cx = 0.5, cy = 0.55}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const S = Math.hypot(width, height);
  return (
    <AbsoluteFill style={{opacity, mixBlendMode: 'screen'}}>
      {Array.from({length: 36}).map((_, k) => {
        const a = rand(k) * 360;
        const p = ((f * (0.03 + rand(k + 1) * 0.03) + rand(k + 2)) % 1);
        const r0 = S * (0.12 + p * 0.55);
        return (
          <div key={k} style={{
            position: 'absolute', left: cx * width, top: cy * height, width: S * (0.05 + p * 0.25), height: 2,
            transformOrigin: '0 50%', transform: `rotate(${a}deg) translateX(${r0}px)`,
            background: `linear-gradient(90deg, rgba(220,240,235,0), rgba(220,240,235,${0.6 * (1 - p)}))`,
          }} />
        );
      })}
    </AbsoluteFill>
  );
};
