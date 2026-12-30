# Янги йил арчаси — «Ҳабибулло Шамс» жамоаси

Айланаётган 3D арча, ўйинчоқларда клиника ходимлари. 1080×1920, 30 fps, 20 с, узлуксиз айланади (loop).

1. `cut.py` (ISNet) / `cutb.py` (BiRefNet, қийин суратлар учун) — юзларни фондан ажратади; ходимлар рўйхати `L` ичида.
2. `head.py` — ўйинчоқ боши ва шарча текстуралари.
3. `scene.html` + `render.js` — three.js саҳна: `node render.js 600 0 1 1080 fr`.
4. `music.py` — «Jingle Bells» (1857, муаллифлик ҳуқуқисиз), код билан синтез қилинган.
5. `overlay.py lotin|kirill fr 600 out.mp4` — ёзувлар ва видео йиғиш.

Керак: `three` (npm), `mediapipe opencv-python-headless onnxruntime`, моделлар (rembg releases), шрифтлар Lobster ва Montserrat (`fonts/`).
Ходимларнинг алоҳида суратлари репога қўйилмаган.
