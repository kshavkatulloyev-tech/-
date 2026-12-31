# 2-ролик (қўллар қорин олдида): рентген кириши

Юқори папкадаги қадамлар билан бир хил (`matte.py`, `bones.py`, `ui.js` ўша ердан). Фарқи: видео `-ss 0.85` дан олинади, `python3 fx2.py rentgen`, `python3 snd.py rentgen:30`.

## Логотип ва субтитр
`track.py` (экранни кузатиш) → `screen.py` (логотип) → `xray.py` → `node cap.js` → `python3 final.py` → `python3 snd.py rentgen:30`.
Сўз вақтлари: `transcribe_uz.py` (transformers 4.57 керак, 5.x ишламайди), кейин `sp.words.json` да қўлда аниқланган.
