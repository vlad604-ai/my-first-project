import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, staticFile} from 'remotion';
import {S1Ignition} from './scenes/S1Ignition';
import {S2Reveal} from './scenes/S2Reveal';
import {Macro, photoPt} from './scenes/Macro';
import {S5Ride} from './scenes/S5Ride';
import {S6Hero} from './scenes/S6Hero';
import {S7Final} from './scenes/S7Final';
import {CONFIG, FPS, VO_DUR} from './config';

export type AdProps = {music?: boolean; silent?: boolean};

type Cue = {id: string; at: number}; // at en secondes

/** Voix off + musique (avec ducking sous la voix) + sound design */
const Soundtrack: React.FC<{cues: Cue[]; musicFile: string; sfxFile: string; music: boolean; total: number}> = ({cues, musicFile, sfxFile, music, total}) => {
  const a = CONFIG.audio;
  const duck = (frame: number) => {
    const t = frame / FPS;
    let d = 0;
    for (const c of cues) {
      const end = c.at + (VO_DUR[c.id] ?? 2);
      d = Math.max(d, interpolate(t, [c.at - 0.25, c.at, end, end + 0.35], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}));
    }
    return a.musicVolume + (a.musicVolumeUnderVoice - a.musicVolume) * d;
  };
  return (
    <>
      {music ? <Audio src={staticFile(`audio/${musicFile}`)} volume={duck} /> : null}
      <Audio src={staticFile(`audio/${sfxFile}`)} volume={a.sfxVolume} />
      {cues.map((c) => (
        <Sequence key={c.id} from={Math.round(c.at * FPS)} durationInFrames={Math.min(total, Math.ceil(((VO_DUR[c.id] ?? 3) + 0.5) * FPS))} layout="none">
          <Audio src={staticFile(`audio/vo/${c.id}.wav`)} volume={a.voiceVolume} />
        </Sequence>
      ))}
    </>
  );
};

const specShots = (n: 3 | 'all') => {
  const s = CONFIG.verifiedSpecs;
  return [
    {photo: 'side34' as const, pt: photoPt('side34', 'engine'), zoom: 2.7, rotate: [-2, 0] as [number, number], index: '01', label: s.displacement, shadowSide: 'left' as const},
    {photo: 'front34' as const, pt: photoPt('front34', 'headers'), zoom: 3.0, rotate: [3, 1] as [number, number], index: '02', label: s.engine, shadowSide: 'right' as const},
    {photo: 'side34' as const, pt: photoPt('side34', 'cylinder'), zoom: 2.3, rotate: [0, -2] as [number, number], index: '03', label: s.lineage,
      note: [s.power, s.torque].filter(Boolean).join('  ·  ') || null},
  ].slice(0, n === 'all' ? 3 : n);
};

/* ------------------------------------------------------------------ 30 s */
export const AD30_CUES: Cue[] = [
  {id: 'vo01', at: 0.45},
  {id: 'vo02', at: 2.35},
  {id: 'vo03', at: 4.0},
  {id: 'vo04', at: 8.1},
  {id: 'vo05', at: 14.9},
  {id: 'vo06', at: 21.6},
  {id: 'vo07', at: 23.5},
  {id: 'vo08', at: 27.0},
];

export const Ad30: React.FC<AdProps> = ({music = CONFIG.audio.music, silent = false}) => {
  const s = CONFIG.verifiedSpecs;
  const sec = (x: number) => Math.round(x * FPS);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence from={0} durationInFrames={sec(3)} name="S1 Allumage">
        <S1Ignition dur={sec(3)} igniteAt={35} />
      </Sequence>
      <Sequence from={sec(3)} durationInFrames={sec(4)} name="S2 Révélation">
        <S2Reveal dur={sec(4)} />
      </Sequence>
      <Sequence from={sec(7)} durationInFrames={sec(4)} name="S3 Moteur">
        <Macro dur={sec(4)} shots={specShots('all')} />
      </Sequence>
      <Sequence from={sec(11)} durationInFrames={sec(4)} name="S4 Détails">
        <Macro dur={sec(4)} fast shots={[
          {photo: 'side34', pt: photoPt('side34', 'bars'), zoom: 2.6, rotate: [4, 1], pan: [0.12, 0], index: '04', label: s.gearbox, shadowSide: 'right'},
          {photo: 'wheel', pt: photoPt('wheel', 'hub'), zoom: 1.45, rotate: [-10, 0], pan: [-0.1, 0.03], index: '05', label: s.swingarm},
          {photo: 'tail', pt: photoPt('tail', 'logo'), zoom: 1.9, rotate: [-3, -1], pan: [0.12, 0], index: '06', label: CONFIG.copy.character, target: false, exposure: 0.62, shadowSide: 'right'},
        ]} />
      </Sequence>
      <Sequence from={sec(15)} durationInFrames={sec(6)} name="S5 Route">
        <S5Ride dur={sec(6)} words={CONFIG.copy.dynamic} />
      </Sequence>
      <Sequence from={sec(21)} durationInFrames={sec(5)} name="S6 Héros">
        <S6Hero dur={sec(5)} aAt={sec(21.6 - 21) + 2} bAt={sec(23.5 - 21) + 2} />
      </Sequence>
      <Sequence from={sec(26)} durationInFrames={sec(4)} name="S7 Final">
        <S7Final dur={sec(4)} lightAt={sec(26.9 - 26)} taglineAt={sec(27.0 - 26)} />
      </Sequence>
      {silent ? null : <Soundtrack cues={AD30_CUES} musicFile="music_30.wav" sfxFile="sfx_30.wav" music={music} total={sec(30)} />}
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ 15 s */
export const AD15_CUES: Cue[] = [
  {id: 'vo03', at: 1.15},
  {id: 'vo04', at: 5.1},
  {id: 'vo08', at: 12.0},
];

export const Ad15: React.FC<AdProps> = ({music = CONFIG.audio.music}) => {
  const sec = (x: number) => Math.round(x * FPS);
  const d = CONFIG.copy.dynamic;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Sequence from={0} durationInFrames={sec(1)} name="Allumage">
        <S1Ignition dur={sec(1)} igniteAt={8} showText={false} />
      </Sequence>
      <Sequence from={sec(1)} durationInFrames={sec(4)} name="Révélation">
        <S2Reveal dur={sec(4)} />
      </Sequence>
      <Sequence from={sec(5)} durationInFrames={sec(3)} name="Moteur">
        <Macro dur={sec(3)} fast shots={specShots('all')} />
      </Sequence>
      <Sequence from={sec(8)} durationInFrames={sec(3)} name="Route">
        <S5Ride dur={sec(3)} words={[d[0], d[2]]} shots={['side', 'front']} />
      </Sequence>
      <Sequence from={sec(11)} durationInFrames={sec(4)} name="Final">
        <S7Final dur={sec(4)} lightAt={sec(0.6)} taglineAt={sec(1.0)} />
      </Sequence>
      <Soundtrack cues={AD15_CUES} musicFile="music_15.wav" sfxFile="sfx_15.wav" music={music} total={sec(15)} />
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------- miniature */
/** Miniature : plan final entièrement révélé (rendu à l'image 95, voir tools/render_all.sh) */
export const Thumbnail: React.FC = () => <S7Final dur={120} lightAt={27} taglineAt={30} still />;
