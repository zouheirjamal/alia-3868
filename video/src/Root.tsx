import React from 'react';
import {Composition} from 'remotion';
import {Reveal, TOTAL} from './Reveal';

export const Root: React.FC = () => (
  <Composition id="Reveal" component={Reveal} width={1920} height={1080} fps={60} durationInFrames={TOTAL} />
);
