# Сиятика 3D синов (10 с, 9:16)
Blender (bpy 5.3) + Python композит. Матн ўзбек лотинида.

1. `parts.txt` даги `FMA*.stl` файлларни [BodyParts3D](https://github.com/Kevin-Mattheus-Moerman/BodyParts3D) (`assets/BodyParts3D_data/stl`) дан юклаб олинг.
2. `pip install bpy numpy scipy opencv-python-headless pillow` (Python 3.13)
3. `python scene.py PASS r/PASS STL_DIR 0 299 1 SCALE`: nerve 100, nerve_vis 100, skin 50, bones 75
4. `python comp.py r frames`, `bash audio.sh a.wav`, сўнг ffmpeg билан 30 fps йиғинг.

**Лицензия:** суяклар ва тана: "BodyParts3D, (c) The Database Center for Life Science licensed under CC Attribution-Share Alike 2.1 Japan" (ўзгартирилган). Муаллифлик ёзуви видеода қолиши шарт.
Қуймич нерви моделда йўқ, `scene.py` да тахминий анатомик йўл бўйича чизилган: кўргазма учун, ташхис учун эмас.
Шрифт: Montserrat (OFL). Товушлар: Freesound, CC0.
