# Skolioz: uyda 3 ta mashq (39,5 с, 1080×1920)

- `src/rig.ts`, `src/poses.ts`: скелет, терининг ҳаракати, учта машқ ҳолати
- `src/Figure.tsx`: Three.js саҳнаси; `src/Main.tsx`: вақтлар, камера, ёзувлар (Remotion)
- `audio/voice.mp3`: «Клиника Вобкент» (ElevenLabs eleven_v4, 1 ёзув), `audio/words.json`: сўз вақтлари
- `tools/mix.py`: овоз + SFX (`assets/sfx`, CC0) + кодда синтез қилинган мусиқа
- `tools/build_body.py`: `src/body.json` ни MakeHuman модели (CC0, PyPI `anny` 0.6.2 → `data/mpfb2`) дан ясайди

Услуб: Lemo-Opuscar `hologram-hud` (сканер, шишасимон тана, олтин рақамлар). Video-shotcraft карталари: `fui-hud-moves` (reticle-lock-on), `marker-underline-title`.

```
npm i && python3 tools/mix.py && npm run render
```
Мусиқасиз вариант: `--props='{"music":false}'`.

Клиника видеоси билан алмаштириш: `src/Main.tsx` да `S` саҳна чегаралари (1-машқ 5,55 с, 2-машқ 13,7 с, 3-машқ 22,2 с, якун 31,3 с).
