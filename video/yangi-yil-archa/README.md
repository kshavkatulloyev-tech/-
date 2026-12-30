# Янги йил арчаси — «Ҳабибулло Шамс» жамоаси

Айланаётган 3D арча, ўйинчоқларда клиника ходимлари. 1080×1920, 30 fps, 20 с, узлуксиз айланади (loop).

1. `cut.py` (ISNet) / `cutb.py` (BiRefNet, қийин суратлар учун) — юзларни фондан ажратади; ходимлар рўйхати `L` ичида.
2. `head.py` — ўйинчоқ боши ва шарча текстуралари.
3. `scene.html` + `render.js` — three.js саҳна: `node render.js 600 0 1 1080 fr lotin` (ёки `kirill`).
4. `music.py` — «Jingle Bells» (1857, муаллифлик ҳуқуқисиз), код билан синтез қилинган.
5. 3D ёзувлар `scene.html` ичида (three.js TextGeometry); кадрлар ffmpeg билан мусиқага йиғилади.

Керак: `three`, `opentype.js` (npm), `mediapipe opencv-python-headless onnxruntime`, моделлар (rembg releases), шрифтлар Lobster ва Montserrat (`fonts/`, контурлари fontTools removeOverlaps билан бирлаштирилган).
Ходимларнинг алоҳида суратлари репога қўйилмаган.
