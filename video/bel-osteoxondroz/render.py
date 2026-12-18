"""«Бел остеохондрози» — синов тушунтирувчи видео (1080x1920, 30 fps).
Анимация код билан (pycairo) чизилади, овоз: audio/s*.mp3 (Мадина, tts.py).
Ишга тушириш: python3 render.py  ->  out/bel-osteoxondroz.mp4
"""
import json, math, os, subprocess, sys, io
import cairo
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
W, H, FPS = 1080, 1920, 30
FONT = "Inter"
AUDIO = os.environ.get("AUDIO", "audio")      # audio (Мадина) ёки audio_el (Клиника Вобкент)
LANG = os.environ.get("LANG_SCRIPT", "cyr")   # cyr ёки lat — экрандаги ёзувлар
OUTNAME = os.environ.get("OUTNAME", "bel-osteoxondroz.mp4")
A = "\u02bb"  # ўзбек лотин ёзувидаги oʻ, gʻ белгиси
LAT = {
 "Ҳабибулло Шамс": "Habibullo Shams", "физиотерапия ва реабилитация клиникаси": "fizioterapiya va reabilitatsiya klinikasi",
 "Белингиз оғрийдими?": f"Belingiz og{A}riydimi?", "БЕЛ ОСТЕОХОНДРОЗИ": "BEL OSTEOXONDROZI",
 "Умуртқа ва диск": "Umurtqa va disk", "Умуртқа": "Umurtqa", "Диск": "Disk", "Диск = амортизатор": "Disk = amortizator",
 "Диск нима бўлади?": f"Disk nima bo{A}ladi?", "Диск сувсизланади": "Disk suvsizlanadi", "Нерв қисилади!": "Nerv qisiladi!",
 "Асосий сабаблари": "Asosiy sabablari", "Узоқ ўтириш": f"Uzoq o{A}tirish", "Оғир юк кўтариш": f"Og{A}ir yuk ko{A}tarish",
 "Кам ҳаракат": "Kam harakat", "Ортиқча вазн": "Ortiqcha vazn", "50 кг": "50 kg", "+кг": "+kg",
 "Белгилари": "Belgilari", "Белдаги оғриқ": f"Beldagi og{A}riq", "Оёққа тарқалувчи оғриқ": f"Oyoqqa tarqaluvchi og{A}riq",
 "Увишиш": "Uvishish", "Ҳаракат чекланиши": "Harakat cheklanishi",
 "Клиникада даволаш": "Klinikada davolash", "Кинезиотерапия": "Kineziterapiya", "Массаж": "Massaj",
 "Лазер терапия": "Lazer terapiya", "ТЕКАР терапия": "TEKAR terapiya",
 "Оғриқ камаяди  •  Ҳаракат тикланади": f"Og{A}riq kamayadi  •  Harakat tiklanadi",
 "Даволаш усулини шифокор кўрикдан сўнг белгилайди": f"Davolash usulini shifokor ko{A}rikdan so{A}ng belgilaydi",
 "Оғриқни кутиб ўтирманг!": f"Og{A}riqni kutib o{A}tirmang!",
 "Бухоро вил., Вобкент тумани, Зиё кўчаси": f"Buxoro vil., Vobkent tumani, Ziyo ko{A}chasi",
 "Мўлжал: Вобкент ТТБ, 888 Аптека": f"Mo{A}ljal: Vobkent TTB, 888 Apteka",
 "«Жонга шифо ҳам оро!»": "«Jonga shifo ham oro!»",
}
def T(s): return LAT.get(s, s) if LANG == "lat" else s

# ---------- ранглар ----------
def hx(s, a=1.0):
    s = s.lstrip("#")
    return (int(s[0:2], 16) / 255, int(s[2:4], 16) / 255, int(s[4:6], 16) / 255, a)
NAVY, BLUE, GREEN, GOLD = hx("0B3A8C"), hx("1E73D8"), hx("2E9E3F"), hx("F5C518")
LIGHT, WHITE, RED = hx("EAF4FF"), hx("FFFFFF"), hx("E53935")
BONE, BONE_D = hx("F6E7C8"), hx("C9A66B")
DISC, DISC_N, DRY = hx("4FA3F7"), hx("A9D6FF"), hx("C9B98C")
GREY = hx("6B7A90")

# ---------- ёрдамчи функциялар ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def lerpc(c1, c2, x): return tuple(lerp(a, b, x) for a, b in zip(c1, c2))

def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def font(c, size, bold=True):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text(c, s, x, y, size, col, align="c", bold=True):
    s = T(s)
    font(c, size, bold)
    e = c.text_extents(s)
    if align == "c": x0 = x - e.x_advance / 2
    elif align == "r": x0 = x - e.x_advance
    else: x0 = x
    c.set_source_rgba(*col)
    c.move_to(x0, y)
    c.show_text(s)
    return e.x_advance

def wrap(c, s, size, maxw, bold=True):
    s = T(s)
    font(c, size, bold)
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if c.text_extents(t).x_advance <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def pop(c, cx, cy, s):
    """cx,cy атрофида масштаблаш (pop-in)."""
    c.translate(cx, cy); c.scale(max(s, 1e-3), max(s, 1e-3)); c.translate(-cx, -cy)

_KEEP = []
def load_img(path, premult=True):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    if premult:
        a[..., :3] *= a[..., 3:4] / 255.0
    bgra = a[..., [2, 1, 0, 3]].astype(np.uint8).copy()
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride // 4, 4), np.uint8); buf[:, :w] = bgra
    surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, w, h, stride)
    _KEEP.append(buf)  # хотирада сақлаш
    return surf

def draw_img(c, surf, x, y, w, h, alpha=1.0, cover=True, zoom=1.0, pan=(0.5, 0.5)):
    iw, ih = surf.get_width(), surf.get_height()
    s = (max if cover else min)(w / iw, h / ih) * zoom
    c.save()
    c.rectangle(x, y, w, h); c.clip()
    dx = x + (w - iw * s) * pan[0]; dy = y + (h - ih * s) * pan[1]
    c.translate(dx, dy); c.scale(s, s)
    c.set_source_surface(surf, 0, 0)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint_with_alpha(alpha)
    c.restore()

def shadow_card(c, x, y, w, h, r, fill=WHITE, a=1.0):
    for i, (o, al) in enumerate([(14, 0.05), (8, 0.06), (3, 0.07)]):
        c.set_source_rgba(0.04, 0.15, 0.4, al * a)
        rrect(c, x - o / 2, y + o, w + o, h + o / 2, r + o / 2); c.fill()
    c.set_source_rgba(fill[0], fill[1], fill[2], fill[3] * a)
    rrect(c, x, y, w, h, r); c.fill()

def pill(c, s, cx, cy, size, bg, fg, a=1.0, padx=34, pady=20):
    s = T(s)
    font(c, size); e = c.text_extents(s)
    w, h = e.x_advance + padx * 2, size + pady * 2
    c.set_source_rgba(bg[0], bg[1], bg[2], bg[3] * a)
    rrect(c, cx - w / 2, cy - h / 2, w, h, h / 2); c.fill()
    text(c, s, cx, cy + size * 0.36, size, (fg[0], fg[1], fg[2], fg[3] * a))
    return w

def check_mark(c, x, y, s, col, lw=None):
    c.set_source_rgba(*col); c.set_line_width(lw or s * 0.22)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x - s * 0.45, y); c.line_to(x - s * 0.1, y + s * 0.35); c.line_to(x + s * 0.5, y - s * 0.4)
    c.stroke()

def bolt(c, x, y, s, ang, col):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.move_to(0, -1); c.line_to(0.35, -0.1); c.line_to(0.05, -0.05); c.line_to(0.3, 1)
    c.line_to(-0.35, 0.05); c.line_to(-0.05, 0.0); c.close_path()
    c.set_source_rgba(*col); c.fill(); c.restore()

def glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a)
    g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def title(c, s, t, y=300, size=72, col=NAVY):
    p = ease(prog(t, 0.15, 0.6))
    c.save(); c.translate(0, (1 - p) * 40)
    lines = wrap(c, s, size, 940)
    for i, ln in enumerate(lines):
        text(c, ln, W / 2, y + i * size * 1.15, size, (col[0], col[1], col[2], p))
    # остидаги олтин чизиқ
    lw = 160 * ease(prog(t, 0.4, 0.9))
    c.set_source_rgba(*GOLD); rrect(c, W / 2 - lw / 2, y + (len(lines) - 1) * size * 1.15 + 28, lw, 10, 5); c.fill()
    c.restore()

# ---------- ассетлар ----------
LOGO = load_img(os.path.join(ROOT, "assets/logos/logo-gold-spine.png"))
PHOTOS = [load_img(os.path.join(ROOT, "assets/photos", p), premult=False) for p in
          ["kinesio-room.jpg", "doctor-tecar-device.jpg", "patient-happy-tms.jpg"]]

# ---------- овоз ва вақтлар ----------
PRE, POST = 0.45, 0.95
durs, sents = [], []
for i in range(1, 8):
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", os.path.join(HERE, f"{AUDIO}/s{i}.mp3")]))
    durs.append(d)
    sents.append(json.load(open(os.path.join(HERE, f"{AUDIO}/s{i}.json"))))
SCENE_LEN = [d + PRE + POST for d in durs]
SCENE_LEN[-1] += 1.8
STARTS = [sum(SCENE_LEN[:i]) for i in range(7)]
TOTAL = sum(SCENE_LEN)

# Экрандаги субтитрлар (кирилл) — ҳар бир гап учун; узун гаплар иккига бўлинади.
CYR = [
    [["Белингиз тез-тез оғрийдими?"], ["Эрталаб эгилиш қийинми?"], ["Бу бел остеохондрози", "белгиси бўлиши мумкин."]],
    [["Умуртқалар орасида", "юмшоқ дисклар бор."], ["Улар амортизатор", "вазифасини бажаради."]],
    [["Йиллар ўтиб, диск сувини", "йўқотади, юпқалашади."], ["Умуртқалар яқинлашиб, нерв қисилади", "ва оғриқ пайдо бўлади."]],
    [["Асосий сабаблари: узоқ ўтириш,", "оғир юк кўтариш,", "||", "кам ҳаракат", "ва ортиқча вазн."]],
    [["Белгилари: белдаги оғриқ,", "оёққа тарқаладиган оғриқ,", "||", "увишиш ва", "ҳаракат чекланиши."]],
    [["Ҳабибулло Шамс клиникасида", "кинезиотерапия, массаж,", "||", "лазер ва ТЕКАР терапияси", "оғриқни камайтириб,", "||",
      "ҳаракатни тиклашга", "ёрдам беради."]],
    [["Оғриқни кутиб ўтирманг!"], ["Ҳозироқ қўнғироқ қилинг."], ["Жонга шифо ҳам оро!"]],
]
LATCAP = [
    [[f"Belingiz tez-tez og{A}riydimi?"], ["Ertalab egilish qiyinmi?"], ["Bu bel osteoxondrozi", f"belgisi bo{A}lishi mumkin."]],
    [["Umurtqalar orasida", "yumshoq disklar bor."], ["Ular amortizator", "vazifasini bajaradi."]],
    [[f"Yillar o{A}tib, disk suvini", f"yo{A}qotadi, yupqalashadi."], ["Umurtqalar yaqinlashib, nerv qisiladi", f"va og{A}riq paydo bo{A}ladi."]],
    [[f"Asosiy sabablari: uzoq o{A}tirish,", f"og{A}ir yuk ko{A}tarish,", "||", "kam harakat", "va ortiqcha vazn."]],
    [[f"Belgilari: beldagi og{A}riq,", f"oyoqqa tarqaladigan og{A}riq,", "||", "uvishish va", "harakat cheklanishi."]],
    [["Habibullo Shams klinikasida", "kineziterapiya, massaj,", "||", "lazer va TEKAR terapiyasi", f"og{A}riqni kamaytirib,", "||",
      "harakatni tiklashga", "yordam beradi."]],
    [[f"Og{A}riqni kutib o{A}tirmang!"], [f"Hoziroq qo{A}ng{A}iroq qiling."], ["Jonga shifo ham oro!"]],
]
if LANG == "lat": CYR = LATCAP
CAPS = []  # (start, end, [lines])
for si in range(7):
    base = STARTS[si] + PRE
    for (a, b, _), cyr in zip(sents[si], CYR[si]):
        parts, cur = [], []
        for ln in cyr:
            if ln == "||": parts.append(cur); cur = []
            else: cur.append(ln)
        parts.append(cur)
        n = sum(len(" ".join(p)) for p in parts); acc = 0
        for p in parts:
            l = len(" ".join(p))
            s0 = a + (b - a) * acc / n; acc += l; s1 = a + (b - a) * acc / n
            CAPS.append([base + s0, base + s1, p])
for i in range(len(CAPS) - 1):  # орадаги бўшлиқни ёпиш
    if CAPS[i + 1][0] - CAPS[i][1] < 0.6: CAPS[i][1] = CAPS[i + 1][0]
CAPS[-1][1] = TOTAL - 0.6

def word_time(si, word_frac):
    """Гап ичидаги тахминий вақт (саҳнанинг маҳаллий вақтида)."""
    a, b = sents[si][0][0], sents[si][-1][1]
    return PRE + a + (b - a) * word_frac

def frac_of(si, needle):
    full = " ".join(s[2] for s in sents[si])
    i = full.find(needle)
    return i / len(full)

SFX = []  # (global time, file, volume)
def sfx(t, f, v=0.35): SFX.append((t, f, v))

# ---------- фон ва доимий элементлар ----------
def background(c, T):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hx("DCEBFF")); g.add_color_stop_rgba(0.55, *hx("F4F9FF")); g.add_color_stop_rgba(1, *hx("E3F1E6"))
    c.set_source(g); c.paint()
    # секин сузувчи доиралар
    for i, (bx, by, r, col) in enumerate([(160, 520, 190, BLUE), (950, 820, 240, GREEN), (880, 1420, 160, GOLD), (120, 1250, 130, BLUE)]):
        x = bx + 30 * math.sin(T * 0.35 + i * 1.7); y = by + 25 * math.cos(T * 0.3 + i)
        c.set_source_rgba(col[0], col[1], col[2], 0.07); c.arc(x, y, r, 0, 2 * math.pi); c.fill()

def header(c, T):
    shadow_card(c, 40, 46, 1000, 140, 40)
    c.save(); c.translate(64, 56); draw_img(c, LOGO, 0, 0, 120, 120, cover=False); c.restore()
    text(c, "Ҳабибулло Шамс", 204, 112, 46, NAVY, "l")
    text(c, "физиотерапия ва реабилитация клиникаси", 206, 156, 26, GREY, "l", bold=False)

def captions(c, T):
    for s0, s1, lines in CAPS:
        if s0 - 0.05 <= T < s1:
            p = ease(prog(T, s0, s0 + 0.25)); q = 1 - ease(prog(T, s1 - 0.12, s1))
            a = min(p, q)
            size = 50
            allines = []
            for ln in lines: allines += wrap(c, ln, size, 900)
            h = len(allines) * size * 1.25 + 60
            y = 1745 - h / 2
            c.save(); c.translate(0, (1 - p) * 20)
            c.set_source_rgba(NAVY[0], NAVY[1], NAVY[2], 0.93 * a)
            rrect(c, 60, y, 960, h, 36); c.fill()
            c.set_source_rgba(*GOLD[:3], a); rrect(c, 60, y + 22, 10, h - 44, 5); c.fill()
            for i, ln in enumerate(allines):
                text(c, ln, W / 2, y + 30 + size * 0.95 + i * size * 1.25, size, (1, 1, 1, a))
            c.restore()

# ---------- одам (S1) ----------
def person(c, t, cx, cy):
    lean = math.radians(28 + 4 * math.sin(t * 2.2))
    hip = (cx - 30, cy + 120)
    def up(p, L, ang): return (p[0] + L * math.sin(ang), p[1] - L * math.cos(ang))
    neck = up(hip, 300, lean); head = up(neck, 100, lean + 0.15)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # оёқлар
    c.set_source_rgba(*NAVY); c.set_line_width(52)
    for dx in (-18, 22):
        c.move_to(hip[0] + dx * 0.3, hip[1]); c.line_to(hip[0] + dx + 20, hip[1] + 190); c.line_to(hip[0] + dx + 6, hip[1] + 370); c.stroke()
        c.move_to(hip[0] + dx + 6, hip[1] + 370); c.line_to(hip[0] + dx + 70, hip[1] + 375); c.stroke()
    # тана
    c.set_source_rgba(*BLUE); c.set_line_width(110)
    c.move_to(*hip); c.line_to(*neck); c.stroke()
    # оғриқ нуқтаси (бел)
    lb = up(hip, 70, lean); back_dir = (-math.cos(lean), -math.sin(lean))
    pain = (lb[0] + back_dir[0] * 50, lb[1] + back_dir[1] * 50)
    pulse = 0.5 + 0.5 * math.sin(t * 7)
    glow(c, pain[0], pain[1], 120 + 40 * pulse, RED, 0.55 + 0.25 * pulse)
    # қўл белда
    sh = up(hip, 260, lean)
    hand = (pain[0] + 8, pain[1] - 6)
    elbow = ((sh[0] + hand[0]) / 2 - 120, (sh[1] + hand[1]) / 2 + 10)
    c.set_source_rgba(*hx("F2C9A0")); c.set_line_width(40)
    c.move_to(*sh); c.line_to(*elbow); c.line_to(*hand); c.stroke()
    c.arc(hand[0], hand[1], 26, 0, 2 * math.pi); c.fill()
    # бош
    c.set_source_rgba(*hx("F2C9A0")); c.arc(head[0], head[1], 78, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*hx("3B2A20")); c.arc(head[0] - 8, head[1] - 12, 80, math.pi * 0.95, math.pi * 1.95); c.fill()
    # юз: оғриқдан қисилган кўз ва оғиз
    ex, ey = head[0] + 40, head[1] + 2
    c.set_source_rgba(0.15, 0.1, 0.1, 1); c.set_line_width(7)
    c.move_to(ex - 14, ey - 8); c.line_to(ex + 6, ey); c.line_to(ex - 14, ey + 8); c.stroke()
    c.move_to(ex - 10, ey + 36); c.curve_to(ex, ey + 28, ex + 12, ey + 40, ex + 22, ey + 32); c.stroke()
    # тер томчиси
    dp = (t * 0.9) % 1.0
    dx_, dy_ = head[0] - 40, head[1] - 60 + dp * 60
    c.set_source_rgba(0.45, 0.75, 1, 1 - dp)
    c.move_to(dx_, dy_ - 22); c.curve_to(dx_ + 16, dy_, dx_ + 12, dy_ + 14, dx_, dy_ + 14)
    c.curve_to(dx_ - 12, dy_ + 14, dx_ - 16, dy_, dx_, dy_ - 22); c.fill()
    # чақмоқлар
    for k in range(3):
        ph = (t * 1.4 + k / 3) % 1.0
        ang = -2.4 + k * 0.7
        r = 120 + 70 * ph
        bolt(c, pain[0] + r * math.cos(ang), pain[1] + r * math.sin(ang), 42, ang + math.pi / 2,
             (RED[0], RED[1], RED[2], math.sin(ph * math.pi)))
    return pain

def scene1(c, t, D):
    title(c, "Белингиз оғрийдими?", t, y=340, size=80)
    a = ease(prog(t, 0.3, 0.9))
    c.save(); c.translate(0, (1 - a) * 80)
    c.push_group(); person(c, t, 560, 860); c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()
    tb = word_time(0, frac_of(0, "Bu bel"))
    p = back(prog(t, tb + 0.6, tb + 1.1))
    if p > 0:
        c.save(); pop(c, W / 2, 1420, p)
        pill(c, "БЕЛ ОСТЕОХОНДРОЗИ", W / 2, 1420, 54, RED, WHITE)
        c.restore()

# ---------- умуртқа поғонаси (S2, S3) ----------
def spine(c, t, cx, top, disc_h, disc_col, nucleus_s, drop=None, labels=True, nerve=0.0, squeeze=0.0):
    """5 та бел умуртқаси (ён томондан). disc_h, disc_col — 4 та диск учун рўйхат."""
    VH, VW = 132, 300
    ys = []; y = top
    for i in range(5):
        ys.append(y); y += VH + (disc_h[i] if i < 4 else 0)
    # нерв (орқа томонда, дисклар орасидан чиқади)
    if nerve > 0:
        ny = ys[3] + VH + disc_h[3] / 2
        x0 = cx + VW / 2 - 10
        col = lerpc(GOLD, RED, squeeze)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        if squeeze > 0:
            glow(c, x0 + 30, ny, 140 * squeeze + 40, RED, 0.45 * squeeze * (0.7 + 0.3 * math.sin(t * 8)))
        c.set_source_rgba(col[0], col[1], col[2], nerve); c.set_line_width(lerp(22, 12, squeeze))
        L = ease(nerve)
        c.set_line_width(lerp(20, 12, squeeze))
        c.move_to(x0 - 30, ny)
        c.curve_to(x0 + 120 * L, ny + 40 * L, x0 + 200 * L, ny + 200 * L, x0 + 230 * L, ny + 420 * L)
        c.stroke()
    for i in range(5):
        y = ys[i]
        # орқа ўсимта (спиноз)
        c.set_source_rgba(*BONE)
        c.move_to(cx + VW / 2 - 20, y + 20); c.line_to(cx + VW / 2 + 110, y + 40)
        c.line_to(cx + VW / 2 + 120, y + VH - 30); c.line_to(cx + VW / 2 - 20, y + VH - 10); c.close_path()
        c.fill_preserve(); c.set_source_rgba(*BONE_D); c.set_line_width(5); c.stroke()
        # тана
        g = cairo.LinearGradient(cx - VW / 2, 0, cx + VW / 2, 0)
        g.add_color_stop_rgba(0, *hx("FFF6E4")); g.add_color_stop_rgba(1, *BONE)
        c.set_source(g); rrect(c, cx - VW / 2, y, VW, VH, 30); c.fill_preserve()
        c.set_source_rgba(*BONE_D); c.set_line_width(6); c.stroke()
        text(c, f"L{i + 1}", cx - 20, y + VH / 2 + 14, 38, (*BONE_D[:3], 0.9))
        if i < 4:
            dh = disc_h[i]; dy = y + VH
            col = disc_col[i]
            c.set_source_rgba(*col); rrect(c, cx - VW / 2 + 12, dy - 4, VW - 24, dh + 8, min(22, dh / 2 + 4)); c.fill()
            ns = nucleus_s[i]
            if ns > 0.05:
                c.save(); c.translate(cx - 10, dy + dh / 2); c.scale(80 * ns, max(dh * 0.32, 1))
                c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
                c.set_source_rgba(*DISC_N[:3], 0.9 * ns); c.fill()
    return ys

def label_arrow(c, s, tx, ty, px, py, a, col=NAVY, size=40, bg=WHITE):
    if a <= 0: return
    s = T(s)
    font(c, size); e = c.text_extents(s)
    w, h = e.x_advance + 44, size + 34
    c.set_source_rgba(col[0], col[1], col[2], a); c.set_line_width(5)
    c.move_to(tx, ty); c.line_to(px, py); c.stroke()
    c.arc(px, py, 10, 0, 2 * math.pi); c.fill()
    shadow_card(c, tx - w / 2, ty - h / 2, w, h, h / 2, bg, a)
    text(c, s, tx, ty + size * 0.36, size, (col[0], col[1], col[2], a))

def scene2(c, t, D):
    title(c, "Умуртқа ва диск", t, y=320)
    n = [ease(prog(t, 0.3 + 0.15 * i, 0.8 + 0.15 * i)) for i in range(5)]
    tA = word_time(1, frac_of(1, "Ular"))
    # амортизатор: юклама ва пружина
    comp = 0.0
    if t > tA + 0.3:
        k = t - (tA + 0.3)
        comp = 0.32 * abs(math.sin(k * 2.6)) * math.exp(-0.25 * k)
    dp = [ease(prog(t, 1.4 + 0.15 * i, 1.8 + 0.15 * i)) for i in range(4)]
    dh = [44 * dp[i] * (1 - comp) + 4 for i in range(4)]
    c.save()
    c.push_group()
    spine(c, t, 470, 460 - 24 * comp, dh, [DISC] * 4, [d * (1 - comp * 0.5) for d in dp])
    c.pop_group_to_source(); c.paint_with_alpha(min(n))
    c.restore()
    # юк ўқи
    if t > tA:
        a = ease(prog(t, tA, tA + 0.4))
        y = 380 + 18 * math.sin((t - tA) * 2.6)
        c.set_source_rgba(*GOLD[:3], a)
        c.move_to(420, y - 40); c.line_to(520, y - 40); c.line_to(520, y); c.line_to(560, y); c.line_to(470, y + 60)
        c.line_to(380, y); c.line_to(420, y); c.close_path(); c.fill()
    label_arrow(c, "Умуртқа", 860, 560, 640, 540, ease(prog(t, 1.0, 1.4)))
    label_arrow(c, "Диск", 860, 900, 600, 880, ease(prog(t, 2.0, 2.4)), BLUE)
    p = back(prog(t, tA + 0.2, tA + 0.7))
    if p > 0:
        c.save(); pop(c, W / 2, 1450, p)
        pill(c, "Диск = амортизатор", W / 2, 1450, 52, GREEN, WHITE); c.restore()

def scene3(c, t, D):
    title(c, "Диск нима бўлади?", t, y=320)
    tN = word_time(2, frac_of(2, "Umurtqalar"))
    d = ease_io(prog(t, 0.8, 4.0))
    dh = [44, 44, 44 - 18 * d, 44 - 30 * d]
    col = [DISC, DISC, lerpc(DISC, DRY, d * 0.6), lerpc(DISC, DRY, d)]
    ns = [1, 1, 1 - 0.4 * d, 1 - 0.95 * d]
    nerve = ease(prog(t, tN - 0.6, tN + 0.2))
    sq = ease(prog(t, tN + 0.8, tN + 1.6))
    zoom = lerp(1.0, 1.12, ease_io(prog(t, 0.0, 4.0)))
    c.save(); pop(c, 540, 1000, zoom)
    ys = spine(c, t, 470, 470, dh, col, ns, nerve=nerve, squeeze=sq)
    # сув томчилари
    py = ys[3] + 132 + dh[3] / 2
    for k in range(8):
        st = 0.9 + k * 0.33
        ph = prog(t, st, st + 1.3)
        if 0 < ph < 1:
            ang = math.pi + (k % 4 - 1.5) * 0.35 + (0.0 if k < 4 else math.pi)
            ang = math.pi * (0.85 + 0.3 * (k % 4) / 3) if k % 2 == 0 else -math.pi * 0.0 + (k % 3 - 1) * 0.3
            r = 60 + 220 * ease(ph)
            x = 470 + (-1 if k % 2 == 0 else 1) * (150 + r * 0.8); y = py - 30 + 120 * ph * ph - 40 * math.sin(ph * math.pi)
            a = 1 - ph
            c.set_source_rgba(0.3, 0.65, 1, a)
            c.move_to(x, y - 26); c.curve_to(x + 18, y, x + 14, y + 16, x, y + 16)
            c.curve_to(x - 14, y + 16, x - 18, y, x, y - 26); c.fill()
    c.restore()
    label_arrow(c, "Диск сувсизланади", 300, 1400, 400, ys[3] + 160, ease(prog(t, 1.5, 2.0)), RED, 40)
    if sq > 0:
        for k in range(3):
            ph = (t * 1.3 + k / 3) % 1
            bolt(c, 790 + 60 * math.cos(k * 2.1), py * 1.0 + 60 + 50 * math.sin(k * 2.1) - 40, 36, k, (RED[0], RED[1], RED[2], sq * math.sin(ph * math.pi)))
        label_arrow(c, "Нерв қисилади!", 800, 1430, 760, py + 150, ease(prog(t, tN + 1.0, tN + 1.5)), RED, 40)

# ---------- сабаблар (S4) ----------
def icon_chair(c, x, y, t):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(18); c.set_source_rgba(*hx("8D5A3B"))
    c.move_to(x - 70, y - 110); c.line_to(x - 60, y + 20); c.line_to(x + 70, y + 20); c.stroke()
    c.move_to(x - 55, y + 20); c.line_to(x - 60, y + 110); c.stroke(); c.move_to(x + 65, y + 20); c.line_to(x + 70, y + 110); c.stroke()
    # соат
    cx, cy = x + 70, y - 80
    c.set_source_rgba(*WHITE); c.arc(cx, cy, 52, 0, 2 * math.pi); c.fill_preserve()
    c.set_source_rgba(*NAVY); c.set_line_width(8); c.stroke()
    for ang, L in ((t * 3, 36), (t * 0.25, 24)):
        c.move_to(cx, cy); c.line_to(cx + L * math.sin(ang), cy - L * math.cos(ang)); c.stroke()

def icon_box(c, x, y, t):
    sh = 6 * math.sin(t * 9)
    c.set_source_rgba(*hx("A86B3C")); rrect(c, x - 90 + sh * 0.3, y - 60, 180, 150, 14); c.fill()
    c.set_source_rgba(*hx("D9A066")); c.rectangle(x - 90 + sh * 0.3, y - 10, 180, 20); c.fill()
    text(c, "50 кг", x + sh * 0.3, y + 60, 40, WHITE)
    c.set_source_rgba(*RED)
    for dx in (-50, 50):
        yy = y - 110 + 10 * math.sin(t * 6)
        c.move_to(x + dx - 18, yy - 20); c.line_to(x + dx + 18, yy - 20); c.line_to(x + dx, yy + 8); c.close_path(); c.fill()

def icon_sofa(c, x, y, t):
    c.set_source_rgba(*hx("7E57C2"))
    rrect(c, x - 130, y - 40, 260, 90, 24); c.fill()
    rrect(c, x - 150, y - 10, 50, 110, 20); c.fill(); rrect(c, x + 100, y - 10, 50, 110, 20); c.fill()
    c.set_source_rgba(*hx("9575CD")); rrect(c, x - 100, y + 30, 200, 60, 16); c.fill()
    for k in range(3):
        ph = (t * 0.7 + k / 3) % 1
        text(c, "Z", x + 40 + ph * 80, y - 70 - ph * 90, 30 + 20 * ph, (*NAVY[:3], math.sin(ph * math.pi)))

def icon_scale(c, x, y, t):
    c.set_source_rgba(*hx("90A4AE")); rrect(c, x - 110, y - 50, 220, 160, 30); c.fill()
    c.set_source_rgba(*WHITE); c.arc(x, y + 10, 60, math.pi, 2 * math.pi); c.fill()
    ang = -math.pi / 2 + 1.1 + 0.25 * math.sin(t * 5)
    c.set_source_rgba(*RED); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y + 10); c.line_to(x + 52 * math.sin(ang), y + 10 - 52 * math.cos(ang)); c.stroke()
    text(c, "+кг", x, y - 80, 44, RED)

def scene4(c, t, D):
    title(c, "Асосий сабаблари", t, y=320)
    items = [("Узоқ ўтириш", icon_chair, "uzoq"), ("Оғир юк кўтариш", icon_box, "og'ir"),
             ("Кам ҳаракат", icon_sofa, "kam"), ("Ортиқча вазн", icon_scale, "ortiqcha")]
    for k, (lab, ic, key) in enumerate(items):
        tk = word_time(3, frac_of(3, key)) - 0.15
        p = back(prog(t, tk, tk + 0.45))
        if p <= 0: continue
        cx = 290 + (k % 2) * 500; cy = 620 + (k // 2) * 560
        c.save(); pop(c, cx, cy, p)
        shadow_card(c, cx - 225, cy - 230, 450, 490, 44)
        ic(c, cx, cy - 50, t)
        text(c, lab, cx, cy + 200, 42, NAVY)
        c.restore()

# ---------- белгилар (S5) ----------
def body_back(c, x, y, t, pain, leg, numb):
    sk = hx("BFD9F7"); st = hx("7FA7D6")
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # оёқлар
    c.set_source_rgba(*sk); c.set_line_width(70)
    for dx in (-45, 45):
        c.move_to(x + dx, y + 330); c.line_to(x + dx * 1.2, y + 640); c.line_to(x + dx * 1.25, y + 880); c.stroke()
    # қўллар
    c.set_line_width(48)
    for s_ in (-1, 1):
        c.move_to(x + s_ * 120, y + 40); c.line_to(x + s_ * 165, y + 250); c.line_to(x + s_ * 180, y + 430); c.stroke()
    # тана ва бош
    rrect(c, x - 125, y - 10, 250, 380, 80); c.fill()
    c.arc(x, y - 90, 70, 0, 2 * math.pi); c.fill()
    # умуртқа чизиғи
    c.set_source_rgba(*st)
    for k in range(11):
        c.arc(x, y + 20 + k * 30, 9, 0, 2 * math.pi); c.fill()
    # бел оғриғи
    if pain > 0:
        pl = 0.5 + 0.5 * math.sin(t * 7)
        glow(c, x, y + 300, (90 + 30 * pl) * pain, RED, 0.75 * pain)
    # оёққа тарқалувчи оғриқ
    if leg > 0:
        pts = [(x - 20, y + 300), (x - 45, y + 380), (x - 50, y + 500), (x - 54, y + 640), (x - 56, y + 760), (x - 57, y + 880)]
        n = leg * (len(pts) - 1)
        c.set_source_rgba(*RED); c.set_line_width(14)
        c.move_to(*pts[0])
        for i in range(1, len(pts)):
            f = clamp(n - (i - 1))
            if f <= 0: break
            px = lerp(pts[i - 1][0], pts[i][0], f); py = lerp(pts[i - 1][1], pts[i][1], f)
            c.line_to(px + 8 * math.sin(i * 3 + t * 10), py)
        c.stroke()
    if numb > 0:
        for k in range(10):
            ph = (t * 1.7 + k * 0.137) % 1
            px = x - 56 + 40 * math.sin(k * 2.3); py = y + 720 + 150 * ((k * 0.37) % 1)
            c.set_source_rgba(*GOLD[:3], numb * math.sin(ph * math.pi)); c.arc(px, py, 7 + 5 * ph, 0, 2 * math.pi); c.fill()

def scene5(c, t, D):
    title(c, "Белгилари", t, y=320)
    keys = ["beldagi", "oyoqqa", "uvishish", "harakat"]
    tk = [word_time(4, frac_of(4, k)) - 0.1 for k in keys]
    a = ease(prog(t, 0.2, 0.7))
    c.push_group()
    body_back(c, 270, 560, t, ease(prog(t, tk[0], tk[0] + 0.5)), ease_io(prog(t, tk[1], tk[1] + 1.6)), ease(prog(t, tk[2], tk[2] + 0.5)))
    c.pop_group_to_source(); c.paint_with_alpha(a)
    labs = ["Белдаги оғриқ", "Оёққа тарқалувчи оғриқ", "Увишиш", "Ҳаракат чекланиши"]
    for k, lab in enumerate(labs):
        p = back(prog(t, tk[k], tk[k] + 0.45))
        if p <= 0: continue
        cy = 560 + k * 200
        c.save(); pop(c, 760, cy, p)
        shadow_card(c, 520, cy - 80, 510, 160, 34)
        c.set_source_rgba(*RED); c.arc(580, cy, 34, 0, 2 * math.pi); c.fill()
        text(c, "!", 580, cy + 17, 46, WHITE)
        lines = wrap(c, lab, 38, 380)
        for i, ln in enumerate(lines):
            text(c, ln, 634, cy + 14 + (i - (len(lines) - 1) / 2) * 46, 38, NAVY, "l")
        c.restore()
    if t > tk[3]:
        # ҳаракат чекланиши: тана атрофида қулф белгиси
        p = back(prog(t, tk[3] + 0.3, tk[3] + 0.8))
        c.save(); pop(c, 270, 470, p)
        c.set_source_rgba(*NAVY); c.set_line_width(12); c.arc(270, 450, 34, math.pi, 2 * math.pi); c.stroke()
        rrect(c, 222, 450, 96, 74, 14); c.fill()
        c.restore()

# ---------- даволаш (S6) ----------
def scene6(c, t, D):
    title(c, "Клиникада даволаш", t, y=320)
    a = ease(prog(t, 0.2, 0.7))
    x, y, w, h = 80, 400, 920, 620
    c.save(); c.translate(0, (1 - a) * 60)
    shadow_card(c, x - 10, y - 10, w + 20, h + 20, 46, WHITE, a)
    c.save(); rrect(c, x, y, w, h, 38); c.clip()
    seg = D / 3
    for k, ph in enumerate(PHOTOS):
        s0 = k * seg
        al = ease(prog(t, s0 - 0.4, s0 + 0.2)) if k else 1.0
        if t < s0 - 0.4: continue
        z = 1.05 + 0.08 * prog(t, s0 - 0.4, s0 + seg)
        draw_img(c, ph, x, y, w, h, alpha=al * a, zoom=z, pan=(0.5, 0.35 + 0.1 * (k % 2)))
    c.restore(); c.restore()
    chips = [("Кинезиотерапия", "kinezi"), ("Массаж", "massaj"), ("Лазер терапия", "lazer"), ("ТЕКАР терапия", "TEKAR")]
    for k, (lab, key) in enumerate(chips):
        tk = word_time(5, frac_of(5, key)) - 0.1
        p = back(prog(t, tk, tk + 0.4))
        if p <= 0: continue
        cx = 290 + (k % 2) * 500; cy = 1110 + (k // 2) * 130
        c.save(); pop(c, cx, cy, p)
        c.set_source_rgba(*GREEN); rrect(c, cx - 235, cy - 52, 470, 104, 52); c.fill()
        c.set_source_rgba(*WHITE); c.arc(cx - 180, cy, 30, 0, 2 * math.pi); c.fill()
        check_mark(c, cx - 180, cy, 32, GREEN, 8)
        text(c, lab, cx + 25, cy + 14, 38, WHITE)
        c.restore()
    tr = word_time(5, frac_of(5, "og'riqni"))
    p = ease(prog(t, tr, tr + 0.5))
    if p > 0:
        text(c, "Оғриқ камаяди  •  Ҳаракат тикланади", W / 2, 1405, 40, (*NAVY[:3], p))
        text(c, "Даволаш усулини шифокор кўрикдан сўнг белгилайди", W / 2, 1462, 28, (*GREY[:3], p), bold=False)

# ---------- якун (S7) ----------
def phone_icon(c, x, y, s, col):
    c.save(); c.translate(x, y); c.rotate(-0.5); c.scale(s, s)
    c.set_source_rgba(*col)
    rrect(c, -0.35, -0.75, 0.7, 0.4, 0.18); c.fill(); rrect(c, -0.35, 0.35, 0.7, 0.4, 0.18); c.fill()
    c.set_line_width(0.3); c.move_to(-0.15, -0.5); c.curve_to(-0.55, -0.2, -0.55, 0.2, -0.15, 0.5); c.stroke()
    c.restore()

def scene7(c, t, D):
    p = back(prog(t, 0.2, 0.9))
    cy = 560
    if p > 0:
        # олтин нурлар
        c.save(); c.translate(W / 2, cy); c.rotate(t * 0.3)
        for k in range(16):
            c.rotate(math.pi / 8)
            c.set_source_rgba(*GOLD[:3], 0.18 * min(p, 1)); c.move_to(0, 0); c.line_to(-40, -330); c.line_to(40, -330); c.close_path(); c.fill()
        c.restore()
        c.save(); pop(c, W / 2, cy, p)
        c.set_source_rgba(*WHITE); c.arc(W / 2, cy, 210, 0, 2 * math.pi); c.fill()
        draw_img(c, LOGO, W / 2 - 190, cy - 190, 380, 380, cover=False)
        c.restore()
    q = ease(prog(t, 0.6, 1.1))
    c.save(); c.translate(0, (1 - q) * 40)
    text(c, "Оғриқни кутиб ўтирманг!", W / 2, 900, 66, (*NAVY[:3], q))
    c.restore()
    tc = word_time(6, frac_of(6, "Hoziroq"))
    p2 = back(prog(t, tc, tc + 0.5))
    if p2 > 0:
        pulse = 1 + 0.03 * math.sin(t * 6)
        c.save(); pop(c, W / 2, 1040, p2 * pulse)
        c.set_source_rgba(*GOLD); rrect(c, 110, 965, 860, 150, 75); c.fill()
        phone_icon(c, 200, 1040, 70, NAVY)
        text(c, "+998 93 963 10 95", W / 2 + 40, 1062, 64, NAVY)
        c.restore()
    p3 = ease(prog(t, tc + 0.6, tc + 1.1))
    if p3 > 0:
        text(c, "Бухоро вил., Вобкент тумани, Зиё кўчаси", W / 2, 1200, 36, (*NAVY[:3], p3), bold=False)
        text(c, "Мўлжал: Вобкент ТТБ, 888 Аптека", W / 2, 1250, 32, (*GREY[:3], p3), bold=False)
        pill(c, "t.me/HabibulloShams", W / 2, 1335, 38, BLUE, WHITE, p3)
    ts = word_time(6, frac_of(6, "Jonga"))
    p4 = back(prog(t, ts, ts + 0.5))
    if p4 > 0:
        c.save(); pop(c, W / 2, 1460, p4)
        text(c, "«Жонга шифо ҳам оро!»", W / 2, 1480, 62, GREEN)
        c.restore()

SCENES = [scene1, scene2, scene3, scene4, scene5, scene6, scene7]

# ---------- товуш эффектлари режаси ----------
def plan_sfx():
    for i in range(1, 7):
        sfx(STARTS[i] - 0.1, "swoosh_transition_1.mp3" if i % 2 else "whoosh_1.mp3", 0.3)
    sfx(STARTS[0] + word_time(0, frac_of(0, "Bu bel")) + 0.6, "pop_1.mp3", 0.4)
    for i in range(4):
        sfx(STARTS[1] + 1.4 + 0.15 * i, "click_1.mp3", 0.25)
    sfx(STARTS[1] + word_time(1, frac_of(1, "Ular")) + 0.2, "pop_2.mp3", 0.4)
    sfx(STARTS[2] + 0.9, "water_stream_1.mp3", 0.18)
    sfx(STARTS[2] + word_time(2, frac_of(2, "Umurtqalar")) + 0.8, "bone_crack_2.mp3", 0.5)
    for key in ["uzoq", "og'ir", "kam", "ortiqcha"]:
        sfx(STARTS[3] + word_time(3, frac_of(3, key)) - 0.15, "pop_1.mp3", 0.4)
    for key in ["beldagi", "oyoqqa", "uvishish", "harakat"]:
        sfx(STARTS[4] + word_time(4, frac_of(4, key)) - 0.1, "pop_2.mp3", 0.45)
    for key in ["kinezi", "massaj", "lazer", "TEKAR"]:
        sfx(STARTS[5] + word_time(5, frac_of(5, key)) - 0.1, "ding_success_1.mp3", 0.25)
    sfx(STARTS[6] - 1.2, "riser_1.mp3", 0.25)
    sfx(STARTS[6] + 0.25, "sparkle_1.mp3", 0.4)
    sfx(STARTS[6] + word_time(6, frac_of(6, "Hoziroq")), "pop_1.mp3", 0.45)
    sfx(STARTS[6] + word_time(6, frac_of(6, "Jonga")), "chime_1.mp3", 0.35)

def scene_at(T):
    for i in range(6, -1, -1):
        if T >= STARTS[i]: return i
    return 0

def render_frame(c, T):
    background(c, T)
    i = scene_at(T); t = T - STARTS[i]; D = SCENE_LEN[i]
    # саҳнага кириш/чиқиш
    ain = ease(prog(t, 0, 0.35)); aout = 1 - ease(prog(t, D - 0.3, D)) if i < 6 else 1.0
    c.push_group()
    c.translate((1 - ain) * 90 - (1 - aout) * 90, 0)
    SCENES[i](c, t, D)
    c.pop_group_to_source(); c.paint_with_alpha(min(ain, aout))
    header(c, T)
    captions(c, T)

def main():
    out = os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True)
    plan_sfx()
    nframes = int(TOTAL * FPS)
    only = sys.argv[1:]  # синов: render.py still 3.5 12 ...
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if only and only[0] == "still":
        for s in only[1:]:
            T = float(s); c = cairo.Context(surf); render_frame(c, T)
            surf.write_to_png(os.path.join(out, f"still_{T:05.1f}.png"))
        return
    silent = os.path.join(out, "_video_" + OUTNAME)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    for f in range(nframes):
        c = cairo.Context(surf); render_frame(c, f / FPS); surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
        if f % 150 == 0: print(f"{f}/{nframes}", flush=True)
    ff.stdin.close(); ff.wait()
    # овоз: ҳикоя + эффектлар
    inputs, filt, labels = [], [], []
    for i in range(7):
        inputs += ["-i", os.path.join(HERE, f"{AUDIO}/s{i + 1}.mp3")]
        ms = int((STARTS[i] + PRE) * 1000)
        filt.append(f"[{i + 1}:a]adelay={ms}|{ms},volume=1.0[n{i}]"); labels.append(f"[n{i}]")
    sfxdir = os.path.join(ROOT, "assets/sfx")
    for k, (t0, fn, v) in enumerate(SFX):
        j = 8 + k
        inputs += ["-i", os.path.join(sfxdir, fn)]
        ms = max(0, int(t0 * 1000))
        filt.append(f"[{j}:a]atrim=0:2.5,afade=t=out:st=2.0:d=0.5,adelay={ms}|{ms},volume={v}[e{k}]"); labels.append(f"[e{k}]")
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,"
                "aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]")
    final = os.path.join(out, OUTNAME)
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", silent] + inputs +
                          ["-filter_complex", ";".join(filt), "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                           "-c:a", "aac", "-b:a", "192k", "-t", f"{TOTAL:.2f}", "-movflags", "+faststart", final])
    os.remove(silent)
    print("OK", final, f"{TOTAL:.1f}s")

if __name__ == "__main__":
    main()
