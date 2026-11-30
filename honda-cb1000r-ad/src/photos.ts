import {staticFile} from 'remotion';

/** Photos détourées (PNG transparent) + points d'intérêt normalisés (0–1) pour la caméra virtuelle.
 *  Si vous remplacez les photos, ajustez w/h et les points ci-dessous. */
export const PHOTOS = {
  front34: {
    src: staticFile('photos/bike_front34.png'), w: 1239, h: 1449,
    pts: {headlight: [0.286, 0.297], tank: [0.612, 0.25], headers: [0.483, 0.663], bars: [0.62, 0.15], brake: [0.233, 0.76], center: [0.5, 0.55]},
  },
  side34: {
    src: staticFile('photos/bike_side34.png'), w: 1193, h: 960,
    pts: {engine: [0.262, 0.625], headers: [0.472, 0.771], cylinder: [0.396, 0.5], tank: [0.421, 0.271], headlight: [0.715, 0.344], bars: [0.396, 0.125], center: [0.5, 0.55]},
  },
  side: {
    src: staticFile('photos/bike_side.png'), w: 724, h: 717,
    pts: {center: [0.5, 0.55], tank: [0.42, 0.28], front: [0.75, 0.6]},
  },
  tail: {
    src: staticFile('photos/detail_tail.png'), w: 1270, h: 960,
    pts: {logo: [0.4, 0.42]},
  },
  wheel: {
    src: staticFile('photos/detail_wheel.png'), w: 1268, h: 918,
    pts: {hub: [0.36, 0.62]},
  },
} as const;

export type PhotoKey = keyof typeof PHOTOS;
