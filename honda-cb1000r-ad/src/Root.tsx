import React from 'react';
import {Composition} from 'remotion';
import {Ad15, Ad30, Thumbnail} from './Ad';
import {loadFonts} from './theme';
import {CONFIG} from './config';

loadFonts();

const defaults = {music: CONFIG.audio.music};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Vertical30" component={Ad30} durationInFrames={900} fps={30} width={1080} height={1920} defaultProps={defaults} />
    <Composition id="Landscape30" component={Ad30} durationInFrames={900} fps={30} width={1920} height={1080} defaultProps={defaults} />
    <Composition id="Vertical15" component={Ad15} durationInFrames={450} fps={30} width={1080} height={1920} defaultProps={defaults} />
    <Composition id="ThumbnailVertical" component={Thumbnail} durationInFrames={120} fps={30} width={1080} height={1920} />
    <Composition id="ThumbnailLandscape" component={Thumbnail} durationInFrames={120} fps={30} width={1920} height={1080} />
  </>
);
