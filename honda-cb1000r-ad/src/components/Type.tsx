import React from 'react';
import {useCurrentFrame} from 'remotion';
import {COLORS, FONT, FONT_TEXT} from '../theme';
import {easeIn, easeOut, lerp} from '../lib';

type Align = 'left' | 'center' | 'right';

/** Texte révélé par masque (montée depuis une ligne de coupe) + resserrement du tracking.
 *  Chaque mot apparaît avec un léger décalage. */
export const MaskText: React.FC<{
  text: string; start: number; end: number; size: number; weight?: number; color?: string;
  tracking?: [number, number]; stagger?: number; align?: Align; italic?: boolean; outline?: boolean;
  lineHeight?: number; font?: string; shadow?: boolean; upper?: boolean; maxWidth?: number;
}> = ({
  text, start, end, size: size0, weight = 700, color = COLORS.white, tracking = [0.35, 0.06], stagger = 3,
  align = 'center', italic = false, outline = false, lineHeight = 0.95, font = FONT, shadow = true, upper = true, maxWidth,
}) => {
  const f = useCurrentFrame();
  // lignes imposées par '\n' (jamais de retour automatique : le tracking animé ne fait pas sauter la mise en page)
  const lines = text.split('\n');
  const longest = Math.max(...lines.map((l) => l.length));
  const charW = weight >= 600 ? 0.47 : 0.42; // largeur moyenne Barlow Condensed (em)
  const est = longest * (charW + tracking[1]);
  const size = maxWidth && est * size0 > maxWidth ? maxWidth / est : size0;
  let wi = 0;
  const out = lerp(f, end - 10, end, 0, 1, easeIn);
  const track = lerp(f, start, start + 30, tracking[0], tracking[1], easeOut);
  return (
    <div style={{
      fontFamily: font, fontWeight: weight, fontSize: size, lineHeight, color, textAlign: align,
      letterSpacing: `${track}em`, textTransform: upper ? 'uppercase' : 'none', fontStyle: italic ? 'italic' : 'normal',
      opacity: 1 - out, filter: out > 0 ? `blur(${out * 8}px)` : undefined, transform: `translateY(${-out * size * 0.2}px)`,
      WebkitTextStroke: outline ? `${Math.max(1.5, size / 60)}px ${color}` : undefined,
      textShadow: shadow ? '0 2px 30px rgba(0,0,0,0.65)' : undefined,
      whiteSpace: 'nowrap',
    }}>
      {lines.map((line, li) => {
        const words = line.split(' ');
        return (
          <div key={li}>
            {words.map((w, j) => {
              const i = wi++;
              const p = lerp(f, start + i * stagger, start + i * stagger + 14, 0, 1, easeOut);
              return (
                <span key={j} style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'top', paddingBottom: size * 0.08}}>
                  <span style={{
                    display: 'inline-block', transform: `translateY(${(1 - p) * 105}%)`, opacity: p > 0 ? 1 : 0,
                    color: outline ? 'transparent' : color,
                  }}>
                    {w}{j < words.length - 1 ? '\u00A0' : ''}
                  </span>
                </span>
              );
            })}
          </div>
        );
      })}
    </div>
  );
};

/** Étiquette technique : index + trait qui se trace + valeur */
export const SpecTag: React.FC<{
  index: string; label: string; start: number; end: number; size: number; align?: Align; accent?: string; maxWidth?: number;
}> = ({index, label, start, end, size, align = 'left', accent = COLORS.greenBright, maxWidth}) => {
  const f = useCurrentFrame();
  const line = lerp(f, start, start + 14, 0, 1, easeOut);
  const out = lerp(f, end - 8, end, 0, 1, easeIn);
  return (
    <div style={{opacity: 1 - out, display: 'flex', flexDirection: 'column', alignItems: align === 'left' ? 'flex-start' : align === 'right' ? 'flex-end' : 'center'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: size * 0.25, marginBottom: size * 0.12}}>
        <span style={{fontFamily: FONT_TEXT, fontWeight: 500, fontSize: size * 0.22, color: accent, letterSpacing: '0.2em', opacity: line}}>{index}</span>
        <div style={{height: Math.max(2, size * 0.02), width: size * 2.2 * line, background: `linear-gradient(90deg, ${accent}, rgba(255,255,255,0.3))`}} />
      </div>
      <MaskText text={label} start={start + 4} end={end + 30} size={size} weight={700} tracking={[0.14, 0.03]} stagger={2} align={align} maxWidth={maxWidth} />
    </div>
  );
};

/** Petit texte d'information (mentions, contact) */
export const Small: React.FC<{children: React.ReactNode; size: number; opacity?: number; color?: string; align?: Align; spacing?: number}> = ({
  children, size, opacity = 1, color = COLORS.silver, align = 'center', spacing = 0.12,
}) => (
  <div style={{fontFamily: FONT_TEXT, fontWeight: 400, fontSize: size, color, opacity, textAlign: align, letterSpacing: `${spacing}em`, lineHeight: 1.35}}>
    {children}
  </div>
);
