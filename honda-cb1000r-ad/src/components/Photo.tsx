import React from 'react';
import {AbsoluteFill, Img} from 'remotion';
import {PHOTOS, PhotoKey} from '../photos';

export type PhotoProps = {
  photo: PhotoKey;
  /** point normalisé de l'image placé au point écran (sx, sy) */
  fx: number;
  fy: number;
  sx: number;
  sy: number;
  /** hauteur affichée de l'image en px */
  height: number;
  rotate?: number;
  opacity?: number;
  /** exposition générale (1 = normal) */
  exposure?: number;
  /** position du balayage lumineux en % (-30..130), null = pas de balayage */
  sweep?: number | null;
  sweepAngle?: number;
  sweepStrength?: number;
  /** lumière latérale : côté sombre ('left' | 'right'), intensité 0–1 */
  shadowSide?: 'left' | 'right';
  shadow?: number;
  /** liseré lumineux vert autour de la silhouette (0–1) */
  rim?: number;
  /** reflet au sol */
  reflection?: number;
  blur?: number;
  flip?: boolean;
  /** brume au sol qui estompe le bas de l'image (béquilles d'atelier, sol d'origine) */
  groundFog?: number;
};

export const Photo: React.FC<PhotoProps> = ({
  photo, fx, fy, sx, sy, height, rotate = 0, opacity = 1, exposure = 1, sweep = null, sweepAngle = 105,
  sweepStrength = 0.75, shadowSide, shadow = 0, rim = 0, reflection = 0, blur = 0, flip = false, groundFog = 0,
}) => {
  const p = PHOTOS[photo];
  const width = (height * p.w) / p.h;
  const left = sx - fx * width;
  const top = sy - fy * height;
  const mask: React.CSSProperties = {
    position: 'absolute', inset: 0,
    WebkitMaskImage: `url(${p.src})`, WebkitMaskSize: '100% 100%', WebkitMaskRepeat: 'no-repeat',
    maskImage: `url(${p.src})`, maskSize: '100% 100%', maskRepeat: 'no-repeat',
  };
  const filter = [
    `brightness(${exposure})`, 'contrast(1.12)', 'saturate(0.92)',
    rim > 0 ? `drop-shadow(0 0 ${3 + 10 * rim}px rgba(61,220,151,${0.55 * rim}))` : '',
    blur > 0 ? `blur(${blur}px)` : '',
  ].join(' ');
  return (
    <AbsoluteFill style={{opacity}}>
      <div style={{position: 'absolute', left, top, width, height, transform: `rotate(${rotate}deg) ${flip ? 'scaleX(-1)' : ''}`, transformOrigin: `${fx * 100}% ${fy * 100}%`}}>
        {reflection > 0 ? (
          <Img src={p.src} style={{
            position: 'absolute', left: 0, top: height * 0.985, width, height,
            transform: 'scaleY(-1)', opacity: reflection, filter: `brightness(${exposure * 0.7}) blur(2px)`,
            WebkitMaskImage: 'linear-gradient(to top, rgba(0,0,0,0.9) 0%, rgba(0,0,0,0) 38%)',
          }} />
        ) : null}
        <Img src={p.src} style={{position: 'absolute', inset: 0, width, height, filter}} />
        {shadow > 0 && shadowSide ? (
          <div style={{...mask, background: `linear-gradient(${shadowSide === 'left' ? 90 : 270}deg, rgba(2,3,3,${shadow}) 0%, rgba(2,3,3,${shadow * 0.55}) 40%, rgba(2,3,3,0) 75%)`}} />
        ) : null}
        {sweep !== null ? (
          <div style={{
            ...mask, mixBlendMode: 'screen',
            background: `linear-gradient(${sweepAngle}deg, rgba(255,255,255,0) ${sweep - 14}%, rgba(200,255,228,${sweepStrength * 0.35}) ${sweep - 4}%, rgba(255,255,255,${sweepStrength}) ${sweep}%, rgba(200,255,228,${sweepStrength * 0.35}) ${sweep + 4}%, rgba(255,255,255,0) ${sweep + 14}%)`,
          }} />
        ) : null}
        {groundFog > 0 ? (
          <div style={{
            position: 'absolute', left: -width * 0.1, width: width * 1.2, top: height * 0.86, height: height * 0.22,
            background: `linear-gradient(180deg, rgba(6,9,8,0) 0%, rgba(6,9,8,${0.85 * groundFog}) 45%, rgba(4,6,5,${groundFog}) 70%, rgba(4,6,5,0) 100%)`,
            filter: `blur(${height * 0.012}px)`,
          }} />
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
