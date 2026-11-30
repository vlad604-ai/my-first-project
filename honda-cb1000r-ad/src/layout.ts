import {useVideoConfig} from 'remotion';

/** Mesures communes : V = vertical (9:16), u = unité (1 = 1080 px sur le petit côté) */
export const useLayout = () => {
  const {width: W, height: H, fps} = useVideoConfig();
  const V = H > W;
  const S = Math.min(W, H);
  const u = S / 1080;
  /** marge latérale de sécurité (UI Reels/TikTok) */
  const pad = V ? 80 * u : 130 * u;
  return {W, H, V, S, u, pad, fps};
};
