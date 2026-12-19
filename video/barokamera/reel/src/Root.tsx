import { Composition, Still } from "remotion";
import { Cover, Reel, REEL_FRAMES } from "./Reel";

export const RemotionRoot: React.FC = () => {
  return (
    <>
    <Still id="Cover" component={Cover} width={1080} height={1920} />
    <Composition
      id="Barokamera"
      component={Reel}
      durationInFrames={REEL_FRAMES}
      fps={30}
      width={1080}
      height={1920}
    />
    </>
  );
};
