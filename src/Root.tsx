import React from 'react';
import {Composition, useCurrentFrame} from 'remotion';
import {KitFontGate, SceneSequence, compileEpisodeOrDraft, createTheme, sceneSequenceFrames} from 'ios-motion-kit';
import project from '../video.project.json';
import manifest from '../data.manifest.json';
import datasets from '../data/datasets.bundle.json';

// The video is data: edit video.project.json, then `npm run kit:episode -- build` after changing a dataset
// (refreshes data/datasets.bundle.json). An incomplete project (UNKNOWN placeholders) renders a "Project incomplete" card.
const episode = compileEpisodeOrDraft(project, {file: 'video.project.json', manifest: manifest as never, datasets});

const Video: React.FC = () => {
  const frame = useCurrentFrame();
  const theme = createTheme({canvas: episode.canvas});
  return <SceneSequence frame={frame} theme={theme} scenes={episode.scenes} atmosphere={episode.atmosphere} finish={episode.finish} />;
};

export const Root: React.FC = () => (
  <KitFontGate>
    <Composition id="PayRanked-Video5" component={Video} durationInFrames={sceneSequenceFrames(episode.scenes, episode.canvas.fps)} width={episode.canvas.width} height={episode.canvas.height} fps={episode.canvas.fps} />
  </KitFontGate>
);
