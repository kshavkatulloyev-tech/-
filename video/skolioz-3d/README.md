# Сколиоз 3D (Three.js)

30 сониялик саҳна: камера умуртқа поғонаси атрофида айланади, сколиоз эгрилиги пайдо бўлади (Кобб бурчаги 47°), кейин камера 9-кўкрак умуртқаси ичига, ғовак суякка киради.

- `index.html`, `scene.js`: интерактив саҳифа (three 0.180.0 jsDelivr'дан юкланади)
- `spine-data.js`: `prep.py` яратган 3D маълумот
- `sound.py`: товуш йўлакчаси, `shot.js`: кадрларни рендер қилиш
- Тайёр видео: `output/skolioz-3d.mp4`

## Қайта яратиш
```
pip install numpy scipy trimesh fast-simplification embreex scikit-image
python3 prep.py <BodyParts3D_data>        # github.com/Kevin-Mattheus-Moerman/BodyParts3D
python3 sound.py snd.wav
THREE_DIR=<three/build> node shot.js frames 540 960 2 0:900:30
ffmpeg -framerate 30 -i frames/%05d.jpg -i snd.wav -vf "fade=out:st=29.3:d=0.7,format=yuv420p" -c:v libx264 -crf 19 -c:a aac -shortest out.mp4
```

## Лицензия ва шартлилик
3D моделлар: BodyParts3D, © The Database Center for Life Science, CC BY 4.0 (соддалаштирилган, деформация қилинган). Муаллифни кўрсатиш шарт.
Ғовак суяк, ҳужайралар, орқа мия ва нервлар код билан ясалган; ичкаридаги масштаб шартли.

## Овозли вариант (кирилл субтитр, 37 сония)
`vo.json`: субтитрлар, саҳна вақтлари ва якуний ёзув. `voice-charon.wav`: Google Gemini TTS (gemini-3.8-flash-tts, Charon).
Кадрлар: `MODE=vo node shot.js frames 540 960 2 0:1110:30`, мусиқа: `python3 sound.py bed.wav vo`. Тайёр видео: `output/skolioz-fizioterapiya.mp4`.

## Аватарли вариант (41 сония)
Хук → шифокорнинг саломи (ўз видеоси, репода сақланмайди: репо очиқ) → юрувчи 3D аватарли анимация.
`avatar/avatar3d.py` (Blender 5.3 `bpy`, `claude/awesome-mayer-hih92s` тармоғидаги тизза видеосидан), `avatar/acts.py` (ҳаракатлар), `avatar/film.py` (йиғиш).

### «Клиника Вобкент» овози билан
`vo-klinika.json` (субтитр ва саҳна вақтлари), `avatar/klinika.json` (эски → янги нутқ вақти). `MODE=vo-klinika`, `RETIME=avatar/klinika.json`, `python3 sound.py bed.wav vo avatar/klinika.json`.
Овоз файли ва шифокор ролиги репода сақланмайди.

## Kirish animatsiyasi va rasmli kartochkalar (`avatar/intro.py`, `avatar/cards.py`)

`HOOKV=<shifokorning ovozi.wav>` berilsa, `film.py` boshiga «СКОЛИОЗ.» soʻzi → nuqta → «Физиотерапия керакми?» tugmasi → bosish → olti bargli
diafragma kirishini qoʻyadi (foydalanuvchining intro prompti asosida), keyin `CLIP=rentgen2.mp4`. Film ustiga rasm va stikerlar tushadi.
Rasmlar repoda yoʻq, ish papkasidagi `px/` ga yuklanadi (Pixabay Content License, manba koʻrsatish shart emas):

| fayl | Pixabay raqami |
|---|---|
| `mashq.jpg` | 8626304 |
| `massaj.jpg` | 1778029 |
| `apparat.jpg` | 3336938 |
| `korset.jpg` | Pixabay emas: foydalanuvchi yuborgan rasm (qomat korrektori) |
