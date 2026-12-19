# Barokamera reel

Vertical 1080×1920, 33.6 s, Uzbek Latin captions. Voice: ElevenLabs «Клиника Вобкент» (eleven_v4).

- `audio/` voice-over, TTS text, word timings
- `reel/` Remotion project (`src/Reel.tsx`); SFX from `assets/sfx` (CC0)
- `out/barokamera-reel.mp4` final render

Render (in this cloud container Remotion can't download its own browser):

```sh
cd reel && npm i
npx remotion render src/index.ts Barokamera ../out/barokamera-reel.mp4 --codec=h264 --crf=18 \
  --browser-executable=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome
```
