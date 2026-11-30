import raw from '../ad.config.json';
import vo from './vo-durations.json';

type Nullable = string | null;
export type AdConfig = {
  vehicle: {brand: string; model: string; variant: string; year: number; color: string};
  verifiedSpecs: {displacement: string; engine: string; lineage: string; gearbox: string; swingarm: string; power: Nullable; torque: Nullable};
  sale: {price: Nullable; mileage: Nullable; location: Nullable};
  seller: {cta: string; contact: Nullable};
  copy: {hook: string; dynamic: string[]; character: string; timeA: string; timeB: string; forSale: string; tagline: string};
  disclaimer: {show: boolean; text: string};
  audio: {music: boolean; musicVolume: number; musicVolumeUnderVoice: number; sfxVolume: number; voiceVolume: number};
};

export const CONFIG = raw as unknown as AdConfig;
export const VO_DUR: Record<string, number> = vo;
export const FPS = 30;
