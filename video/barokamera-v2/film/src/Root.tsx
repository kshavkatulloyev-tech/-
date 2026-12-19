import { Composition } from "remotion";
import { Film, FILM_FRAMES } from "./Film";

export const RemotionRoot: React.FC = () => {
  return <Composition id="BarokameraV2" component={Film} durationInFrames={FILM_FRAMES} fps={30} width={1080} height={1920} />;
};
