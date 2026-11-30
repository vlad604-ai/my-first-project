import React from 'react';
import {useCurrentFrame} from 'remotion';
import {easeOut, lerp} from '../lib';
import {COLORS} from '../theme';

/** Repère de visée technique sur un composant */
export const Target: React.FC<{x: number; y: number; r: number; start: number; end: number}> = ({x, y, r, start, end}) => {
  const f = useCurrentFrame();
  const p = lerp(f, start, start + 16, 0, 1, easeOut);
  const o = Math.min(p, lerp(f, end - 6, end, 1, 0));
  const rr = r * (1.6 - 0.6 * p);
  return (
    <div style={{position: 'absolute', left: x - rr, top: y - rr, width: rr * 2, height: rr * 2, opacity: o * 0.85}}>
      <svg width={rr * 2} height={rr * 2} viewBox="-50 -50 100 100" style={{overflow: 'visible'}}>
        <circle r={46} fill="none" stroke={COLORS.greenBright} strokeWidth={1.2} strokeDasharray={`${p * 290} 400`} transform={`rotate(${-90 + f * 0.8})`} />
        <circle r={3} fill={COLORS.greenBright} />
        {[0, 90, 180, 270].map((a) => (
          <line key={a} x1={0} y1={-58} x2={0} y2={-50} stroke={COLORS.chrome} strokeWidth={1.2} transform={`rotate(${a})`} />
        ))}
      </svg>
    </div>
  );
};
