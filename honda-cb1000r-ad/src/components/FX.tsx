import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {rand} from '../lib';

/** Grain argentique très subtil : tuiles de bruit pré-calculées, décalées à chaque image */
export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.07}) => {
  const f = useCurrentFrame();
  const i = f % 6;
  const ox = Math.floor(rand(f) * 512);
  const oy = Math.floor(rand(f + 99) * 512);
  return (
    <AbsoluteFill style={{
      backgroundImage: `url(${staticFile(`fx/grain${i}.png`)})`, backgroundPosition: `${ox}px ${oy}px`,
      backgroundSize: '512px 512px', opacity, mixBlendMode: 'overlay', pointerEvents: 'none',
    }} />
  );
};

export const Vignette: React.FC<{strength?: number}> = ({strength = 0.75}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse 75% 70% at 50% 48%, rgba(0,0,0,0) 45%, rgba(0,0,0,${strength}) 100%)`}} />
);

/** Fumée atmosphérique : grands halos flous qui dérivent lentement */
export const Haze: React.FC<{opacity?: number; tint?: string; seed?: number}> = ({opacity = 0.16, tint = '180,200,190', seed = 1}) => {
  const f = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const s = Math.max(width, height);
  return (
    <AbsoluteFill style={{opacity, mixBlendMode: 'screen'}}>
      {[0, 1, 2, 3, 4].map((k) => {
        const x = (rand(k + seed) * 1.2 - 0.1) * width + Math.sin(f / (90 + k * 23) + k) * s * 0.06 + f * (0.25 + k * 0.08);
        const y = (0.35 + rand(k * 7 + seed) * 0.5) * height + Math.cos(f / (110 + k * 17)) * s * 0.03;
        const r = s * (0.35 + rand(k * 3 + seed) * 0.3);
        return (
          <div key={k} style={{
            position: 'absolute', left: x - r, top: y - r * 0.5, width: r * 2, height: r,
            background: `radial-gradient(ellipse at center, rgba(${tint},0.55) 0%, rgba(${tint},0) 70%)`,
            filter: `blur(${s * 0.02}px)`,
          }} />
        );
      })}
    </AbsoluteFill>
  );
};

/** Hangar industriel contemporain sombre : mur avec bandes lumineuses verticales, sol béton, cône de lumière */
export const Studio: React.FC<{light?: number; floorY?: number; drift?: number; warm?: boolean}> = ({light = 1, floorY = 0.7, drift = 0}) => {
  const {width, height} = useVideoConfig();
  const fy = floorY * height;
  const strips = 7;
  return (
    <AbsoluteFill style={{background: '#030404', overflow: 'hidden'}}>
      {/* mur du fond */}
      <div style={{position: 'absolute', left: 0, top: 0, width, height: fy, background: 'linear-gradient(180deg, #050707 0%, #0B0F0E 70%, #111615 100%)'}} />
      {/* fenêtres / néons verticaux du hangar */}
      {Array.from({length: strips}).map((_, k) => {
        const x = ((k + 0.5) / strips) * width * 1.3 - width * 0.15 + drift;
        return (
          <div key={k} style={{
            position: 'absolute', left: x, top: fy * 0.08, width: width * 0.012, height: fy * 0.86,
            background: 'linear-gradient(180deg, rgba(190,235,215,0) 0%, rgba(190,235,215,0.55) 45%, rgba(190,235,215,0.12) 100%)',
            opacity: 0.18 * light * (0.6 + 0.4 * rand(k)), filter: `blur(${width * 0.004}px)`,
          }} />
        );
      })}
      {/* structure métallique horizontale */}
      <div style={{position: 'absolute', left: 0, top: fy * 0.22, width, height: 2, background: 'rgba(160,180,170,0.06)'}} />
      <div style={{position: 'absolute', left: 0, top: fy * 0.995, width, height: 2, background: 'rgba(160,190,175,0.12)'}} />
      {/* sol béton ciré */}
      <div style={{position: 'absolute', left: 0, top: fy, width, height: height - fy, background: 'linear-gradient(180deg, #121716 0%, #0A0D0C 35%, #030404 100%)'}} />
      {/* tache de lumière au sol sous la moto */}
      <div style={{
        position: 'absolute', left: width * 0.5 - width * 0.55, top: fy - height * 0.06, width: width * 1.1, height: height * 0.22,
        background: 'radial-gradient(ellipse at center, rgba(170,210,190,0.22) 0%, rgba(170,210,190,0) 65%)', opacity: light,
      }} />
      {/* cône de lumière zénithal */}
      <div style={{
        position: 'absolute', left: width * 0.5 - width * 0.45, top: -height * 0.05, width: width * 0.9, height: fy * 1.05,
        background: 'linear-gradient(180deg, rgba(220,240,230,0.10) 0%, rgba(220,240,230,0) 100%)',
        clipPath: 'polygon(40% 0, 60% 0, 100% 100%, 0 100%)', opacity: light, filter: `blur(${width * 0.02}px)`,
      }} />
    </AbsoluteFill>
  );
};

/** Flash lumineux de transition */
export const Flash: React.FC<{at: number; dur?: number; color?: string; peak?: number}> = ({at, dur = 8, color = '255,255,255', peak = 0.9}) => {
  const f = useCurrentFrame();
  const d = f - at;
  if (d < -2 || d > dur) return null;
  const o = d < 0 ? peak * (1 + d / 2) : peak * Math.pow(1 - d / dur, 2);
  return <AbsoluteFill style={{background: `rgba(${color},${Math.max(0, o)})`, mixBlendMode: 'screen'}} />;
};

/** Halo de phare (bloom) */
export const Glow: React.FC<{x: number; y: number; r: number; intensity: number; color?: string}> = ({x, y, r, intensity, color = '235,248,255'}) => (
  <div style={{
    position: 'absolute', left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: '50%',
    background: `radial-gradient(circle, rgba(${color},${0.95 * intensity}) 0%, rgba(${color},${0.35 * intensity}) 22%, rgba(${color},0) 70%)`,
    mixBlendMode: 'screen',
  }} />
);

/** Lignes lumineuses horizontales (light painting) */
export const LightLines: React.FC<{progress: number; count?: number; color?: string; opacity?: number}> = ({progress, count = 5, color = '61,220,151', opacity = 1}) => {
  const {width, height} = useVideoConfig();
  return (
    <AbsoluteFill style={{mixBlendMode: 'screen', opacity}}>
      {Array.from({length: count}).map((_, k) => {
        const y = height * (0.3 + 0.4 * rand(k + 3));
        const p = progress * 1.6 - rand(k) * 0.6;
        const x = -width * 0.6 + p * width * 1.8;
        return (
          <div key={k} style={{
            position: 'absolute', left: x, top: y, width: width * 0.5, height: Math.max(2, height * 0.0018),
            background: `linear-gradient(90deg, rgba(${color},0), rgba(${color},0.9) 80%, rgba(255,255,255,1))`,
            boxShadow: `0 0 ${height * 0.01}px rgba(${color},0.8)`,
          }} />
        );
      })}
    </AbsoluteFill>
  );
};
