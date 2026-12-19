import { Composition } from "remotion";
import { Reel, REEL_FRAMES } from "./Reel";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Barokamera"
      component={Reel}
      durationInFrames={REEL_FRAMES}
      fps={30}
      width={1080}
      height={1920}
    />
  );
};
