# Шифокорнинг видеода пайдо бўлиши: 5 та кириш анимацияси

`pieces` (парчалар), `curtain` (саҳна пардаси), `lightning` (чақмоқ), `ambulance` (тез ёрдам), `sky` (осмондан).

Асл видео ва моделлар репода йўқ. Иш папкасида:
1. `ffmpeg -ss 0.5 -i VIDEO -r 30 -vf "scale=1080:-2,crop=1080:1920" -q:v 2 -start_number 0 work/f%04d.jpg`
2. `models/isnet.onnx` (rembg), `models/lama.onnx` (Carve/LaMa-ONNX), товушлар: `claude/optimistic-wozniak-ox5ugt` бранчидаги `assets/sfx`, `sfx/assets/sfx/` га.
3. `matte.py` → `fixm.py` → `plate.py` → `plate2.py` (қирқиш ва бўш хона). `fixm.py`/`fx.py` даги ноутбук чизиғи шу кадрга мосланган.
4. `python3 fx.py НОМ` → `python3 snd.py НОМ:КАДР` (pieces:50 curtain:34 lightning:44 ambulance:52 sky:65). `SRC` йўлини янгиланг.

## Яна учтаси: рентген, голограмма, қўнғироқ (`fx2.py`)
1. Скелет: npm `@dagno/anatomy-model@0.1.2` → `bp/anatomy-model-0.1.2/`, сўнг `python3 xray.py` → `xray.png`. Қўл-бош нуқталари шу кадрга қўлда мосланган.
2. Экран ёзувлари: `node ui.js` (Playwright, Inter шрифти).
3. `python3 fx2.py НОМ` → `python3 snd.py НОМ:КАДР` (rentgen:38 hologram:56 qongiroq:48).

Скелет манбаси: BodyParts3D, © The Database Center for Life Science, CC BY 4.0 (манбани кўрсатиш шарт).
