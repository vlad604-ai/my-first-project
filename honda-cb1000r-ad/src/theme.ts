import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

export const COLORS = {
  black: '#030404',
  ink: '#07090A',
  anthracite: '#1A1D1F',
  graphite: '#2B3033',
  chrome: '#D6DADC',
  silver: '#9EA5A9',
  green: '#1FA36A',
  greenBright: '#3DDC97',
  greenDeep: '#0B3B28',
  white: '#F4F6F5',
};

export const FONT = 'Barlow Condensed';
export const FONT_TEXT = 'Barlow';

const weights = ['300', '400', '500', '600', '700', '800'] as const;
export const loadFonts = () => {
  for (const w of weights) {
    loadFont({family: FONT, url: staticFile(`fonts/barlow-condensed-latin-${w}-normal.woff2`), weight: w});
  }
  loadFont({family: FONT, url: staticFile('fonts/barlow-condensed-latin-300-italic.woff2'), weight: '300', style: 'italic'});
  loadFont({family: FONT_TEXT, url: staticFile('fonts/barlow-latin-400-normal.woff2'), weight: '400'});
  loadFont({family: FONT_TEXT, url: staticFile('fonts/barlow-latin-500-normal.woff2'), weight: '500'});
};
