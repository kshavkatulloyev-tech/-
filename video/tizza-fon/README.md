# Гапираётган одам орқасига three.js тизза модели

- `main.js`, `index.html`: three.js саҳнаси, `draw(0..1)` узлуксиз айланма (8 сония).
- `knee.glb`: `claude/awesome-mayer-hih92s` даги `video/tizza-3d/tizza-3d-sahna.blend` дан `exp_glb.py` билан олинган.
- `seg/still.py`: расмдан одамни ажратади (RobustVideoMatting, `rvm_mobilenetv3_fp32.onnx`), натижа `person.png`.

Рендер: `npm i three esbuild`, `npx esbuild main.js --bundle --minify --outfile=b.js`, `node shot.js 1 240 f` (1 = одам билан, 0 = фақат фон), кейин кадрлар ffmpeg билан йиғилади.

Лицензия: Z-Anatomy (CC BY-SA 4.0), BodyParts3D (c) DBCLS асосида, ўзгартирилган. Манба видеода кўрсатилиши шарт. Тоғай ва пайларнинг бир қисми қўлда қўшилган, шифокор текшириши керак.
