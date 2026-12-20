"""«Bel ogʻrigʻi: 5 ta xato» — қизил/яшил услубдаги анимацион видео (1080x1920, 30 fps).

Овоз: audio/voice.mp3 («Клиника Вобкент», ElevenLabs eleven_v4), вақтлари audio/timing.json.
Овоз гапларга бўлиниб, орасига пауза қўйилади (ўқиш учун вақт).
Ишга тушириш: python3 render.py   -> out/bel-5-xato.mp4
PREVIEW=1 бўлса фақат назорат кадрлари (out/frames/*.png) чиқади.
"""
import json, math, os, subprocess
import cairo
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
FONT = "Inter"
A = "\u02bb"  # oʻ, gʻ

# ---------------- ранглар ----------------
def hx(s, a=1.0):
    s = s.lstrip("#")
    return (int(s[0:2], 16) / 255, int(s[2:4], 16) / 255, int(s[4:6], 16) / 255, a)
NAVY, BLUE, GREEN, GOLD = hx("0B3A8C"), hx("1E73D8"), hx("2E9E3F"), hx("F5C518")
WHITE, INK = hx("FFFFFF"), hx("12203A")
RED_T, RED_B = hx("D32F2F"), hx("7F1414")       # қизил фон (юқори, паст)
GRN_T, GRN_B = hx("2E9E3F"), hx("0F4F22")       # яшил фон
DARK_T, DARK_B = hx("1B2333"), hx("0A0F1A")     # илгак
NAV_T, NAV_B = hx("1E73D8"), hx("0B2A6B")       # якун
RED_TXT, GRN_TXT = hx("FF5252"), hx("7CFF8F")
CREAM = hx("FFF3DC")

# ---------------- ёрдамчилар ----------------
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

def font(c, size, weight="bold"):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if weight == "bold" else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text(c, s, x, y, size, col, align="c", weight="bold", shadow=False):
    font(c, size, weight)
    e = c.text_extents(s)
    x0 = x - e.x_advance / 2 if align == "c" else (x - e.x_advance if align == "r" else x)
    if shadow:
        c.set_source_rgba(0, 0, 0, 0.28 * col[3]); c.move_to(x0 + 4, y + 6); c.show_text(s)
    c.set_source_rgba(*col); c.move_to(x0, y); c.show_text(s)
    return e.x_advance

def fit_size(c, s, size, maxw):
    font(c, size)
    w = c.text_extents(s).x_advance
    return size * min(1.0, maxw / w) if w > 0 else size

def pop(c, cx, cy, s):
    c.translate(cx, cy); c.scale(max(s, 1e-3), max(s, 1e-3)); c.translate(-cx, -cy)

_KEEP = []
def load_img(path):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    a[..., :3] *= a[..., 3:4] / 255.0
    bgra = a[..., [2, 1, 0, 3]].astype(np.uint8).copy()
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride // 4, 4), np.uint8); buf[:, :w] = bgra
    surf = cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_ARGB32, w, h, stride)
    _KEEP.append(buf)
    return surf

def draw_img(c, surf, x, y, w, h, alpha=1.0):
    iw, ih = surf.get_width(), surf.get_height()
    s = min(w / iw, h / ih)
    c.save()
    c.translate(x + (w - iw * s) / 2, y + (h - ih * s) / 2); c.scale(s, s)
    c.set_source_surface(surf, 0, 0)
    c.get_source().set_filter(cairo.FILTER_BEST)
    c.paint_with_alpha(alpha)
    c.restore()

LOGO = load_img(os.path.join(ROOT, "assets/logos/logo-gold-spine.png"))
QR = load_img(os.path.join(ROOT, "video/clinic-promo/img/qr.jpg"))

# ---------------- овоз вақтлари ва пауза ----------------
TM = json.load(open(os.path.join(HERE, "audio/timing.json")))
LINES = TM["lines"]          # [start, end, text] — асл овоздаги вақт
WORDS = TM["words"]          # [word, start, end]
# ҳар гапдан кейинги пауза (сония): илгак, (хато, тўғри) x5, якун
GAPS = [0.8] + [0.7, 1.1] * 5 + [0.0]
LEAD = 0.4
TAIL = 4.2
SEG = []                     # (асл_бошланиш, асл_тугаш, янги_бошланиш)
t = LEAD
for i, (s, e, _) in enumerate(LINES):
    SEG.append((s, e, t))
    t += (e - s) + GAPS[i]
DUR = SEG[-1][2] + (SEG[-1][1] - SEG[-1][0]) + TAIL
def seg_start(i): return SEG[i][2]
def seg_end(i): return SEG[i][2] + SEG[i][1] - SEG[i][0]

# экранда кўринадиган субтитр (рақамлар рақам билан)
SUBS = [
    f"Belingiz og{A}riyaptimi? Ehtimol, har kuni shu 5 ta xatoni qilyapsiz.",
    f"Birinchi xato: og{A}ir narsani engashib ko{A}tarish.",
    f"To{A}g{A}risi: tizzani bukib, yukni tanaga yaqin tutib ko{A}taring.",
    f"Ikkinchi xato: soatlab qimirlamay o{A}tirish.",
    f"Har 30–40 daqiqada turib, 2–3 daqiqa yuring.",
    f"Uchinchi xato: og{A}riqda kunlab faqat yotish.",
    f"Yengil harakat va mutaxassis tavsiya qilgan mashqlar foydali.",
    f"To{A}rtinchi xato: telefonga engashib, bukchayib o{A}tirish.",
    f"Ekranni ko{A}z darajasida tuting, belga tayanch qo{A}ying.",
    f"Beshinchi xato: og{A}riq qoldiruvchi ichib, sababini tekshirmaslik.",
    f"Og{A}riq 2 haftadan oshsa yoki oyoqqa tarqalsa, mutaxassisga ko{A}rining.",
    f"Habibullo Shams klinikasi belingizni sog{A}lom saqlashga yordam beradi. Obuna bo{A}ling!",
]
KEY = [None,
       ("ENGASHIB", f"KO{A}TARISH"), ("TIZZANI", "BUKING"),
       ("SOATLAB", f"O{A}TIRISH"), ("HAR 30", "DAQIQADA"),
       ("FAQAT", "YOTISH"), ("YENGIL", "HARAKAT"),
       ("BUKCHAYISH", None), (f"TIK", f"O{A}TIRING"),
       ("FAQAT", "DORI"), ("SABABINI", "ANIQLANG"), None]
TOPS = [None, "Og{A}ir yuk", "Og{A}ir yuk", "Uzoq o{A}tirish", "Uzoq o{A}tirish", "Dam olish", "Dam olish",
        "Telefon", "Telefon", "Og{A}riq qoldiruvchi", "Og{A}riq qoldiruvchi", None]
TOPS = [s.replace("{A}", A) if s else s for s in TOPS]

# ҳар субтитр сўзининг вақти (асл овоз сўзларига мослаб, сўнг янги вақтга)
def build_word_times():
    res = []
    wi = 0
    for i, (s, e, _) in enumerate(LINES):
        ws = []
        while wi < len(WORDS) and WORDS[wi][1] < e - 1e-3:
            ws.append(WORDS[wi]); wi += 1
        sub = SUBS[i].split()
        off = seg_start(i) - s
        if len(ws) == len(sub):
            res.append([(w, a + off) for w, (_, a, _) in zip(sub, ws)])
        else:  # рақам туфайли сўз сони фарқ қилса — узунликка мутаносиб
            tot = sum(len(w) + 1 for w in sub); acc = 0; lst = []
            for w in sub:
                lst.append((w, seg_start(i) + (e - s) * acc / tot)); acc += len(w) + 1
            res.append(lst)
    return res
WT = build_word_times()

# ---------------- фон ----------------
def bg(c, top, bot):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *bot)
    c.set_source(g); c.paint()
    # юмшоқ ёруғлик доғи
    r = cairo.RadialGradient(W / 2, 760, 50, W / 2, 760, 820)
    r.add_color_stop_rgba(0, 1, 1, 1, 0.13); r.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(r); c.paint()

def scene_colors(i):
    if i == 0: return DARK_T, DARK_B
    if i == 11: return NAV_T, NAV_B
    return (RED_T, RED_B) if i % 2 == 1 else (GRN_T, GRN_B)

# ---------------- одамча ----------------
L_T, R_HEAD, L_TH, L_SH, L_UA, L_FA = 190, 46, 135, 135, 105, 100
def vdown(a):  # 0 = пастга, мусбат = олдинга (ўнгга)
    r = math.radians(a); return math.sin(r), math.cos(r)
def vup(a):    # 0 = юқорига, мусбат = олдинга
    r = math.radians(a); return math.sin(r), -math.cos(r)

POSES = {
    "stand":   dict(torso=0, curve=0, neck=0, th1=-4, sh1=0, th2=6, sh2=0, ua1=-12, fa1=-6, ua2=14, fa2=24),
    "bendbad": dict(torso=86, curve=55, neck=40, th1=-6, sh1=0, th2=6, sh2=0, ua1=-6, fa1=-4, ua2=6, fa2=6),
    "liftbad": dict(torso=60, curve=45, neck=30, th1=-6, sh1=0, th2=6, sh2=0, ua1=-4, fa1=-4, ua2=4, fa2=4),
    "squat":   dict(torso=22, curve=0, neck=-10, th1=84, sh1=-28, th2=92, sh2=-22, ua1=24, fa1=96, ua2=30, fa2=100),
    "standbox":dict(torso=0, curve=0, neck=0, th1=-3, sh1=0, th2=4, sh2=0, ua1=18, fa1=100, ua2=24, fa2=104),
    "sitslump":dict(torso=18, curve=40, neck=45, th1=88, sh1=2, th2=92, sh2=4, ua1=20, fa1=70, ua2=26, fa2=76),
    "sitstraight":dict(torso=-2, curve=0, neck=0, th1=88, sh1=2, th2=92, sh2=4, ua1=50, fa1=150, ua2=56, fa2=156),
    "phonebad":dict(torso=28, curve=60, neck=60, th1=88, sh1=2, th2=92, sh2=4, ua1=18, fa1=60, ua2=24, fa2=66),
    "armsup":  dict(torso=0, curve=0, neck=-8, th1=-4, sh1=0, th2=6, sh2=0, ua1=168, fa1=172, ua2=176, fa2=180),
    "reach":   dict(torso=28, curve=8, neck=10, th1=-4, sh1=0, th2=6, sh2=0, ua1=80, fa1=84, ua2=88, fa2=92),
    "holdback":dict(torso=8, curve=20, neck=20, th1=-4, sh1=0, th2=6, sh2=0, ua1=-40, fa1=40, ua2=10, fa2=20),
}
def mix(p1, p2, x):
    return {k: lerp(p1[k], p2[k], x) for k in p1}

def figure_points(p):
    hip = (0.0, 0.0)
    tx, ty = vup(p["torso"]); neck = (tx * L_T, ty * L_T)
    hx_, hy_ = vup(p["torso"] + p["neck"]); head = (neck[0] + hx_ * (R_HEAD + 14), neck[1] + hy_ * (R_HEAD + 14))
    sh = (hip[0] + tx * L_T * 0.86, hip[1] + ty * L_T * 0.86)
    def limb(base, a1, a2, l1, l2):
        x1, y1 = vdown(a1); k = (base[0] + x1 * l1, base[1] + y1 * l1)
        x2, y2 = vdown(a2); e = (k[0] + x2 * l2, k[1] + y2 * l2)
        return k, e
    k1, f1 = limb(hip, p["th1"], p["sh1"], L_TH, L_SH)
    k2, f2 = limb(hip, p["th2"], p["sh2"], L_TH, L_SH)
    e1, h1 = limb(sh, p["ua1"], p["fa1"], L_UA, L_FA)
    e2, h2 = limb(sh, p["ua2"], p["fa2"], L_UA, L_FA)
    # белнинг эгрилиги учун назорат нуқтаси (орқага бўртиш)
    mx, my = (hip[0] + neck[0]) / 2, (hip[1] + neck[1]) / 2
    nx, ny = -ty, tx   # торсга перпендикуляр (олдинга)
    ctrl = (mx - nx * p["curve"], my - ny * p["curve"])
    return dict(hip=hip, neck=neck, head=head, sh=sh, k1=k1, f1=f1, k2=k2, f2=f2,
                e1=e1, h1=h1, e2=e2, h2=h2, ctrl=ctrl)

def draw_figure(c, x, ground, p, col=WHITE, scale=1.0, back_glow=None, glow_t=0.0, ground_feet=True, hip_y=None, face=1):
    pts = figure_points(p)
    if ground_feet:
        low = max(pts["f1"][1], pts["f2"][1])
        oy = ground - low * scale
    else:
        oy = hip_y
    c.save()
    c.translate(x, oy); c.scale(scale * face, scale)
    lw = 30
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def seg(a, b, w=lw, colr=col):
        c.set_source_rgba(*colr); c.set_line_width(w)
        c.move_to(*a); c.line_to(*b); c.stroke()
    def poly(a, b, d, w=lw, colr=col):
        c.set_source_rgba(*colr); c.set_line_width(w)
        c.move_to(*a); c.line_to(*b); c.line_to(*d); c.stroke()
    far = lerpc(col, (0, 0, 0, col[3]), 0.22)
    poly(pts["sh"], pts["e2"], pts["h2"], colr=far)      # орқа қўл
    poly(pts["hip"], pts["k2"], pts["f2"], colr=far)     # орқа оёқ
    poly(pts["hip"], pts["k1"], pts["f1"])               # олд оёқ
    # торс (эгри)
    c.set_source_rgba(*col); c.set_line_width(lw + 8)
    c.move_to(*pts["hip"]); c.curve_to(pts["ctrl"][0], pts["ctrl"][1], pts["ctrl"][0], pts["ctrl"][1], *pts["neck"]); c.stroke()
    # бел нуқтаси (оғриқ ёки соғлом)
    if back_glow is not None:
        bx = lerp(pts["hip"][0], pts["ctrl"][0], 0.55); by = lerp(pts["hip"][1], pts["ctrl"][1], 0.55)
        pul = 0.5 + 0.5 * math.sin(glow_t * 7)
        rr = 40 + 18 * pul
        g = cairo.RadialGradient(bx, by, 4, bx, by, rr * 1.8)
        g.add_color_stop_rgba(0, back_glow[0], back_glow[1], back_glow[2], 0.95)
        g.add_color_stop_rgba(0.45, back_glow[0], back_glow[1], back_glow[2], 0.55)
        g.add_color_stop_rgba(1, back_glow[0], back_glow[1], back_glow[2], 0)
        c.set_source(g); c.arc(bx, by, rr * 1.8, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*back_glow); c.arc(bx, by, 16, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 1); c.arc(bx, by, 7, 0, 2 * math.pi); c.fill()
    # бош
    c.set_source_rgba(*col); c.arc(pts["head"][0], pts["head"][1], R_HEAD, 0, 2 * math.pi); c.fill()
    seg(pts["neck"], pts["head"], w=lw - 4)
    poly(pts["sh"], pts["e1"], pts["h1"])                # олд қўл
    c.restore()
    # дунё координатасидаги муҳим нуқталар (props учун)
    def wp(q): return (x + q[0] * scale * face, oy + q[1] * scale)
    return {k: wp(v) for k, v in pts.items()}

# ---------------- реквизитлар ----------------
def box(c, cx, cy, s=1.0, a=1.0):
    w, h = 150 * s, 120 * s
    c.save()
    rrect(c, cx - w / 2, cy - h / 2, w, h, 12 * s)
    c.set_source_rgba(0.85, 0.62, 0.35, a); c.fill_preserve()
    c.set_source_rgba(0.45, 0.28, 0.12, a); c.set_line_width(6 * s); c.stroke()
    c.set_source_rgba(0.45, 0.28, 0.12, a); c.set_line_width(5 * s)
    c.move_to(cx - w / 2, cy - h * 0.18); c.line_to(cx + w / 2, cy - h * 0.18); c.stroke()
    c.set_font_size(34 * s); font(c, 34 * s)
    text(c, "20 kg", cx, cy + 28 * s, 32 * s, (0.35, 0.2, 0.08, a))
    c.restore()

def ground_line(c, y, a=0.35):
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(6)
    c.move_to(140, y + 3); c.line_to(W - 140, y + 3); c.stroke()

def chair(c, x, seat_y, a=1.0, col=CREAM):
    c.set_source_rgba(col[0], col[1], col[2], a); c.set_line_width(18)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - 120, seat_y); c.line_to(x + 60, seat_y); c.stroke()            # ўриндиқ
    c.move_to(x - 110, seat_y); c.line_to(x - 110, seat_y + 170); c.stroke()     # оёқ
    c.move_to(x + 50, seat_y); c.line_to(x + 50, seat_y + 170); c.stroke()
    c.move_to(x - 120, seat_y); c.line_to(x - 140, seat_y - 230); c.stroke()     # суянчиқ

def clock(c, cx, cy, r, t, speed=6.0, a=1.0):
    c.set_source_rgba(1, 1, 1, a); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*INK[:3], a); c.set_line_width(8); c.arc(cx, cy, r, 0, 2 * math.pi); c.stroke()
    for k in range(12):
        an = k * math.pi / 6
        c.set_line_width(5); c.move_to(cx + math.sin(an) * r * 0.78, cy - math.cos(an) * r * 0.78)
        c.line_to(cx + math.sin(an) * r * 0.9, cy - math.cos(an) * r * 0.9); c.stroke()
    m = t * speed; h_ = m / 12
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(10); c.move_to(cx, cy); c.line_to(cx + math.sin(h_) * r * 0.45, cy - math.cos(h_) * r * 0.45); c.stroke()
    c.set_source_rgba(*RED_T[:3], a); c.set_line_width(7)
    c.move_to(cx, cy); c.line_to(cx + math.sin(m) * r * 0.7, cy - math.cos(m) * r * 0.7); c.stroke()

def bed(c, x, y, a=1.0):
    c.set_source_rgba(1, 1, 1, 0.92 * a)
    rrect(c, x - 330, y, 660, 70, 20); c.fill()
    c.set_source_rgba(*CREAM[:3], a); rrect(c, x - 320, y - 46, 150, 56, 26); c.fill()   # ёстиқ
    c.set_source_rgba(1, 1, 1, 0.92 * a); c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - 320, y + 60); c.line_to(x - 320, y + 170); c.stroke()
    c.move_to(x + 320, y + 60); c.line_to(x + 320, y + 170); c.stroke()
    c.move_to(x - 330, y - 120); c.line_to(x - 330, y + 70); c.stroke()

def phone(c, cx, cy, ang=0, s=1.0, a=1.0):
    c.save(); c.translate(cx, cy); c.rotate(math.radians(ang)); c.scale(s, s)
    rrect(c, -34, -60, 68, 120, 14); c.set_source_rgba(*INK[:3], a); c.fill()
    rrect(c, -27, -50, 54, 98, 8); c.set_source_rgba(0.45, 0.75, 1.0, a); c.fill()
    c.restore()

def pill(c, cx, cy, ang, s=1.0, a=1.0):
    c.save(); c.translate(cx, cy); c.rotate(ang); c.scale(s, s)
    rrect(c, -46, -20, 92, 40, 20); c.set_source_rgba(1, 1, 1, a); c.fill()
    c.rectangle(0, -20, 46, 40); c.clip()
    rrect(c, -46, -20, 92, 40, 20); c.set_source_rgba(1.0, 0.75, 0.2, a); c.fill()
    c.restore()

def spine_icon(c, cx, cy, s=1.0, a=1.0, hi=None):
    """Умуртқа поғонаси (вертикал). hi — ёритилган умуртқа индекси."""
    for k in range(9):
        y = cy - 260 * s + k * 62 * s
        xo = math.sin(k * 0.55 + 0.6) * 22 * s
        w = (78 + k * 5) * s
        col = (1, 1, 1, a)
        if hi is not None and k == hi:
            col = (GRN_TXT[0], GRN_TXT[1], GRN_TXT[2], a)
        rrect(c, cx + xo - w / 2, y, w, 44 * s, 14 * s); c.set_source_rgba(*col); c.fill()
        if k < 8:
            c.set_source_rgba(0.55, 0.85, 1.0, a * 0.9)
            rrect(c, cx + xo - w * 0.36, y + 46 * s, w * 0.72, 12 * s, 6 * s); c.fill()

def magnifier(c, cx, cy, r, a=1.0):
    c.set_source_rgba(1, 1, 1, 0.18 * a); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(16); c.arc(cx, cy, r, 0, 2 * math.pi); c.stroke()
    c.set_line_width(28); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(cx + r * 0.72, cy + r * 0.72); c.line_to(cx + r * 1.45, cy + r * 1.45); c.stroke()

def bolt(c, cx, cy, s, a=1.0):
    if s <= 1e-3: return
    c.save(); c.translate(cx, cy); c.scale(s, s)
    c.move_to(10, -60); c.line_to(-26, 6); c.line_to(2, 6); c.line_to(-12, 60); c.line_to(30, -12); c.line_to(2, -12); c.close_path()
    c.set_source_rgba(1, 0.85, 0.1, a); c.fill_preserve()
    c.set_source_rgba(0.5, 0.1, 0.0, a); c.set_line_width(4); c.stroke()
    c.restore()

def stamp(c, cx, cy, ok, k):
    """Катта ✗ ёки ✓ муҳри. k — пайдо бўлиш (0..1)."""
    if k <= 0: return
    s = back(k)
    c.save(); pop(c, cx, cy, s)
    col = GRN_T if ok else RED_T
    c.set_source_rgba(1, 1, 1, 1); c.arc(cx, cy, 78, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(*col); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if ok:
        c.move_to(cx - 36, cy + 2); c.line_to(cx - 8, cy + 30); c.line_to(cx + 40, cy - 28); c.stroke()
    else:
        c.move_to(cx - 32, cy - 32); c.line_to(cx + 32, cy + 32); c.stroke()
        c.move_to(cx + 32, cy - 32); c.line_to(cx - 32, cy + 32); c.stroke()
    c.restore()

# ---------------- ҳар саҳнанинг иллюстрацияси ----------------
GROUND = 1110
FX = W / 2
ILS = 1.15  # иллюстрация масштаби

def illus(c, i, lt):
    """i — саҳна, lt — саҳна бошидан ўтган вақт."""
    red = i % 2 == 1
    glow = RED_TXT if red else GRN_TXT
    ground_line(c, GROUND)
    if i == 0:   # илгак: белини ушлаган одам, атрофида 5 та ✗
        p = POSES["holdback"]
        draw_figure(c, FX, GROUND, p, back_glow=RED_TXT, glow_t=lt)
        bolt(c, FX - 170, 760, 1.1 * back(prog(lt, 0.2, 0.6)))
        return
    if i == 1:   # энгашиб кўтариш
        cyc = (math.sin(lt * 2.4 - 1.6) + 1) / 2
        p = mix(POSES["bendbad"], POSES["liftbad"], ease_io(cyc))
        pts = draw_figure(c, FX - 60, GROUND, p, back_glow=RED_TXT, glow_t=lt)
        hx_, hy_ = pts["h1"]
        box(c, hx_ + 20, min(hy_ + 60, GROUND - 60))
        if lt > 0.6: bolt(c, FX - 190, 700, 0.9 + 0.1 * math.sin(lt * 9))
    elif i == 2:  # тиззани букиб кўтариш
        cyc = (math.sin(lt * 1.9 - 1.6) + 1) / 2
        p = mix(POSES["squat"], POSES["standbox"], ease_io(cyc))
        pts = draw_figure(c, FX - 70, GROUND, p, back_glow=GRN_TXT, glow_t=lt)
        hx_, hy_ = pts["h1"]
        box(c, hx_ + 40, hy_ + 10)
    elif i == 3:  # соатлаб ўтириш
        p = POSES["sitslump"]
        seat = GROUND - 175
        chair(c, FX - 40, seat)
        pts = draw_figure(c, FX - 40, 0, p, back_glow=RED_TXT, glow_t=lt, ground_feet=False, hip_y=seat - 18)
        clock(c, FX + 250, 690, 95, lt + 1.0, speed=9.0)
        hours = 1 + int(clamp(lt / 3.6) * 4)
        text(c, f"{hours} soat", FX + 250, 850, 54, WHITE, shadow=True)
    elif i == 4:  # юриш
        ph = lt * 6.0
        sw = math.sin(ph)
        p = dict(POSES["stand"])
        p.update(th1=22 * sw, sh1=max(0, -18 * sw) + 4, th2=-22 * sw, sh2=max(0, 18 * sw) + 4,
                 ua1=-24 * sw, fa1=-24 * sw + 18, ua2=24 * sw, fa2=24 * sw + 18)
        bob = abs(math.cos(ph)) * 8
        draw_figure(c, FX - 120, GROUND - bob, p, back_glow=GRN_TXT, glow_t=lt)
        # ер чизиқлари орқага сирғанади
        c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(8)
        for k in range(6):
            x0 = ((k * 200 - lt * 260) % 1200) - 60
            c.move_to(x0, GROUND + 26); c.line_to(x0 + 70, GROUND + 26); c.stroke()
        # таймер
        cx, cy = FX + 260, 690
        c.set_source_rgba(1, 1, 1, 1); rrect(c, cx - 150, cy - 70, 300, 140, 36); c.fill()
        text(c, "30:00", cx, cy + 22, 66, GRN_B)
    elif i == 5:  # ётиш (каравотда)
        by = GROUND - 150
        bed(c, FX, by)
        c.save(); c.translate(FX - 60, by - 50); c.rotate(-math.pi / 2)
        draw_figure(c, 0, 0, POSES["stand"], back_glow=RED_TXT, glow_t=lt, ground_feet=False, hip_y=0, scale=0.95)
        c.restore()
        # Zzz
        for k in range(3):
            tt = (lt * 0.8 + k / 3) % 1
            text(c, "z", FX - 300 + tt * 90 + k * 10, by - 150 - tt * 170, 44 + k * 14, (1, 1, 1, 1 - tt), shadow=True)
        # календар
        day = 1 + int(clamp(lt / 3.6) * 4)
        cx, cy = FX + 250, 680
        c.set_source_rgba(1, 1, 1, 1); rrect(c, cx - 110, cy - 100, 220, 200, 24); c.fill()
        c.set_source_rgba(*RED_T); rrect(c, cx - 110, cy - 100, 220, 60, 24); c.fill()
        c.rectangle(cx - 110, cy - 64, 220, 24); c.fill()
        text(c, f"{day}", cx, cy + 70, 100, INK)
        text(c, "kun", cx, cy - 56, 34, WHITE)
    elif i == 6:  # енгил машқ
        cyc = (math.sin(lt * 1.8 - 1.6) + 1) / 2
        p = mix(POSES["armsup"], POSES["reach"], ease_io(cyc) * 0.85)
        draw_figure(c, FX - 40, GROUND, p, back_glow=GRN_TXT, glow_t=lt)
        # гилам
        c.set_source_rgba(0.55, 0.85, 1.0, 0.9); rrect(c, FX - 260, GROUND - 4, 440, 26, 13); c.fill()
    elif i == 7:  # телефонга энгашиш
        seat = GROUND - 175
        chair(c, FX - 40, seat)
        pts = draw_figure(c, FX - 40, 0, POSES["phonebad"], back_glow=RED_TXT, glow_t=lt, ground_feet=False, hip_y=seat - 18)
        hx_, hy_ = pts["h1"]
        phone(c, hx_ + 18, hy_ - 30, ang=-35)
        # бўйин ва белга оғирлик
        text(c, "!", FX + 250, 760, 140, hx("FFD54F"), shadow=True)
    elif i == 8:  # тик ўтириш, телефон кўз даражасида, белда ёстиқ
        seat = GROUND - 175
        chair(c, FX - 40, seat)
        c.set_source_rgba(*hx("7CFF8F")[:3], 1); rrect(c, FX - 150, seat - 150, 50, 120, 22); c.fill()  # ёстиқча
        pts = draw_figure(c, FX - 40, 0, POSES["sitstraight"], back_glow=GRN_TXT, glow_t=lt, ground_feet=False, hip_y=seat - 18)
        hx_, hy_ = pts["h1"]
        phone(c, hx_ + 26, hy_ - 10, ang=8)
        # кўз чизиғи
        c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(5); c.set_dash([14, 12])
        hd = pts["head"]; c.move_to(hd[0] + 30, hd[1]); c.line_to(hx_ + 10, hy_ - 10); c.stroke(); c.set_dash([])
    elif i == 9:  # фақат дори
        draw_figure(c, FX - 120, GROUND, POSES["holdback"], back_glow=RED_TXT, glow_t=lt)
        for k in range(5):
            tt = prog(lt, 0.3 + k * 0.35, 0.8 + k * 0.35)
            if tt <= 0: continue
            ang = k * 1.1 + lt * 0.6
            x = FX + 170 + math.cos(k * 1.7) * 140
            y = 660 + math.sin(k * 2.3) * 110 + (1 - back(tt)) * 60
            pill(c, x, y, ang, s=1.2 * back(tt))
        text(c, "?", FX - 230, 640, 150, WHITE, shadow=True)
    elif i == 10:  # мутахассисга кўриниш, сабабини аниқлаш
        spine_icon(c, FX - 60, 780, s=1.05, hi=6)
        k = ease(prog(lt, 0.2, 1.2))
        mx = lerp(FX + 300, FX - 40, k); my = lerp(560, 1080 - 210, k)
        magnifier(c, mx, my, 105)
        # клиника хочи
        cx, cy = FX + 270, 680
        c.set_source_rgba(1, 1, 1, 1); c.arc(cx, cy, 80, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(*GRN_T); rrect(c, cx - 18, cy - 52, 36, 104, 8); c.fill(); rrect(c, cx - 52, cy - 18, 104, 36, 8); c.fill()

# ---------------- матн блоклари ----------------
def top_label(c, i, lt):
    if i in (0, 11): return
    red = i % 2 == 1
    n = (i + 1) // 2
    k = back(prog(lt, 0.0, 0.35))
    # чап: «1-XATO» ёки «TOʻGʻRISI» тугмаси
    lab = f"{n}-XATO" if red else f"TO{A}G{A}RISI"
    c.save(); pop(c, 250, 205, k)
    font(c, 46); w = c.text_extents(lab).x_advance + 64
    c.set_source_rgba(1, 1, 1, 1); rrect(c, 250 - w / 2, 165, w, 84, 42); c.fill()
    text(c, lab, 250, 224, 46, RED_T if red else GRN_B)
    c.restore()
    # ўнг: мавзу
    a = prog(lt, 0.15, 0.5)
    text(c, TOPS[i], W - 110, 222, 44, (1, 1, 1, 0.92 * a), align="r", weight="normal")
    # 5 нуқта — қайси хато
    for k2 in range(5):
        cx = W / 2 - 120 + k2 * 60
        done = k2 < n - 1 or (k2 == n - 1 and not red)
        cur = k2 == n - 1
        c.set_source_rgba(1, 1, 1, 1 if (done or cur) else 0.35)
        c.arc(cx, 310, 14 if cur else 10, 0, 2 * math.pi); c.fill()

def subtitle(c, i, t):
    """Кичик субтитр: сўзлар айтилган сари оқ бўлиб боради."""
    words = WT[i]
    if t < seg_start(i) - 0.1: return
    y0 = 1205
    size = 44
    font(c, size, "bold")
    maxw = W - 180
    lines, cur, curw = [], [], 0
    sp = c.text_extents(" ").x_advance
    for w, wt in words:
        ww = c.text_extents(w).x_advance
        if cur and curw + sp + ww > maxw:
            lines.append((cur, curw)); cur, curw = [], 0
        cur.append((w, wt, ww)); curw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append((cur, curw))
    for li, (ln, lw) in enumerate(lines):
        x = W / 2 - lw / 2
        y = y0 + li * 60
        for w, wt, ww in ln:
            said = t >= wt - 0.02
            col = (1, 1, 1, 1.0) if said else (1, 1, 1, 0.42)
            font(c, size, "bold" if said else "normal")
            c.set_source_rgba(0, 0, 0, 0.25 * col[3]); c.move_to(x + 2, y + 3); c.show_text(w)
            c.set_source_rgba(*col); c.move_to(x, y); c.show_text(w)
            x += ww + sp

def keyword(c, i, lt):
    kw = KEY[i]
    if not kw: return
    red = i % 2 == 1
    col = WHITE if red else hx("D7FFDC")
    k = prog(lt, 0.45, 0.85)
    if k <= 0: return
    s = back(k)
    c.save(); pop(c, W / 2, 1430, s)
    l1, l2 = kw
    if l2:
        sz = min(fit_size(c, l1, 132, W - 140), fit_size(c, l2, 132, W - 140))
        text(c, l1, W / 2, 1400, sz, col, shadow=True)
        text(c, l2, W / 2, 1400 + sz * 1.02, sz, col, shadow=True)
    else:
        sz = fit_size(c, l1, 140, W - 120)
        text(c, l1, W / 2, 1460, sz, col, shadow=True)
    c.restore()

def score_of(t):
    s = 0
    for n in range(5):
        gi = 2 + n * 2
        if t >= seg_start(gi) + 0.9: s += 20
    return s

def score_bar(c, i, t):
    if i in (0, 11): return
    sc = score_of(t)
    # анимацион рақам
    prev = sc
    for n in range(5):
        gi = 2 + n * 2
        a = seg_start(gi) + 0.9
        if a <= t < a + 0.5:
            prev = sc - 20 + int(20 * ease(prog(t, a, a + 0.5)))
    y = 1610
    c.set_source_rgba(0, 0, 0, 0.25); rrect(c, 150, y, W - 300, 110, 55); c.fill()
    text(c, "BELINGIZ", 205, y + 71, 40, (1, 1, 1, 0.9), align="l")
    # 5 бўлакли шкала
    bx, bw = 440, 300
    for n in range(5):
        x = bx + n * (bw / 5)
        filled = prev >= (n + 1) * 20
        c.set_source_rgba(*(GRN_TXT if filled else (1, 1, 1, 0.25)))
        rrect(c, x + 4, y + 40, bw / 5 - 8, 30, 10); c.fill()
    text(c, f"{prev}", W - 200, y + 74, 54, hx("FFE082") if prev < 100 else GRN_TXT, align="r")
    text(c, "/100", W - 200, y + 74, 30, (1, 1, 1, 0.7), align="l")
    # «+20» учиб чиқади
    for n in range(5):
        gi = 2 + n * 2
        a = seg_start(gi) + 0.9
        k = prog(t, a, a + 1.0)
        if 0 < k < 1:
            text(c, "+20", W - 250, y - 8 - 34 * ease(k), 52, (GRN_TXT[0], GRN_TXT[1], GRN_TXT[2], 1 - k), shadow=True)

# ---------------- илгак ва якун ----------------
def hook(c, t):
    lt = t - seg_start(0)
    a = prog(t, 0.0, 0.4)
    text(c, f"BEL OG{A}RIG{A}I", W / 2, 230, 58, (1, 1, 1, 0.85 * a), weight="normal")
    c.save(); c.translate(FX, GROUND); c.scale(ILS, ILS); c.translate(-FX, -GROUND)
    illus(c, 0, max(lt, 0)); c.restore()
    # «5 TA XATO»
    k = prog(t, seg_start(0) + 2.2, seg_start(0) + 2.7)
    if k > 0:
        c.save(); pop(c, W / 2, 1480, back(k))
        text(c, "5 TA", W / 2, 1440, 150, WHITE, shadow=True)
        text(c, "XATO", W / 2, 1590, 170, RED_TXT, shadow=True)
        c.restore()
    # бешта қизил ✗
    for n in range(5):
        kk = prog(t, seg_start(0) + 2.8 + n * 0.18, seg_start(0) + 3.1 + n * 0.18)
        if kk <= 0: continue
        cx = W / 2 - 240 + n * 120
        c.save(); pop(c, cx, 1720, back(kk))
        c.set_source_rgba(*RED_T); c.arc(cx, 1720, 44, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, 1); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(cx - 16, 1704); c.line_to(cx + 16, 1736); c.stroke()
        c.move_to(cx + 16, 1704); c.line_to(cx - 16, 1736); c.stroke()
        c.restore()

def outro(c, t):
    t0 = seg_start(11)
    lt = t - t0
    # логотип оқ доирада
    k = back(prog(lt, 0.0, 0.6))
    c.save(); pop(c, W / 2, 470, k)
    c.set_source_rgba(1, 1, 1, 1); c.arc(W / 2, 470, 245, 0, 2 * math.pi); c.fill()
    draw_img(c, LOGO, W / 2 - 215, 470 - 215, 430, 430)
    c.restore()
    a = prog(lt, 0.5, 1.0)
    text(c, "Physiotherapy  •  Vobkent", W / 2, 790, 40, (1, 1, 1, 0.85 * a), weight="normal")
    a2 = prog(lt, 1.0, 1.5)
    text(c, f"Belingizni sog{A}lom", W / 2, 900, 66, (1, 1, 1, a2), shadow=True)
    text(c, "saqlashga yordam beramiz", W / 2, 975, 58, (1, 1, 1, a2), shadow=True)
    # телефон тугмаси (пульс)
    a3 = prog(lt, 1.6, 2.1)
    if a3 > 0:
        pul = 1 + 0.03 * math.sin(lt * 5)
        c.save(); pop(c, W / 2, 1110, back(a3) * pul)
        c.set_source_rgba(*GOLD); rrect(c, W / 2 - 360, 1050, 720, 120, 60); c.fill()
        text(c, "+998 93 963 10 95", W / 2, 1131, 60, INK)
        c.restore()
    # QR ва Telegram
    a4 = prog(lt, 2.3, 2.8)
    if a4 > 0:
        c.save(); pop(c, 330, 1370, back(a4))
        c.set_source_rgba(1, 1, 1, 1); rrect(c, 330 - 140, 1370 - 140, 280, 280, 24); c.fill()
        draw_img(c, QR, 330 - 120, 1370 - 120, 240, 240)
        c.restore()
        text(c, "Telegram:", 520, 1330, 42, (1, 1, 1, a4), align="l", weight="normal")
        text(c, "@HabibulloShams", 520, 1392, 50, (1, 1, 1, a4), align="l")
        text(c, f"Vobkent tumani, Ziyo ko{A}chasi", 520, 1446, 34, (1, 1, 1, 0.8 * a4), align="l", weight="normal")
    # «Obuna boʻling» тугмаси ва бармоқ босиши
    a5 = prog(lt, 3.4, 3.9)
    if a5 > 0:
        pressed = lt > 4.9
        c.save(); pop(c, W / 2, 1620, back(a5) * (0.94 if 4.8 < lt < 5.0 else 1.0))
        c.set_source_rgba(*(WHITE if pressed else RED_T)); rrect(c, W / 2 - 290, 1565, 580, 110, 55); c.fill()
        lab = f"Obuna boʻldingiz ✓" if pressed else f"Obuna bo{A}ling"
        lab = lab.replace("ʻ", A)
        text(c, lab, W / 2, 1640, 52, GRN_B if pressed else WHITE)
        c.restore()
        # бармоқ (курсор)
        kk = ease(prog(lt, 4.0, 4.8))
        if lt < 5.8:
            fx = lerp(W / 2 + 330, W / 2 + 120, kk); fy = lerp(1800, 1640, kk)
            c.set_source_rgba(1, 1, 1, 1 - prog(lt, 5.4, 5.8))
            c.arc(fx, fy, 30, 0, 2 * math.pi); c.fill()
            if 4.8 < lt < 5.3:
                rr = 30 + 80 * prog(lt, 4.8, 5.3)
                c.set_source_rgba(1, 1, 1, 0.6 * (1 - prog(lt, 4.8, 5.3))); c.set_line_width(6)
                c.arc(fx, fy, rr, 0, 2 * math.pi); c.stroke()
    a6 = prog(lt, 2.0, 2.5)
    text(c, "Mutaxassis bilan maslahatlashing", W / 2, 1760, 32, (1, 1, 1, 0.7 * a6), weight="normal")

# ---------------- кадр ----------------
def scene_at(t):
    i = 0
    for k in range(len(SEG)):
        if t >= seg_start(k) - 0.15: i = k
    return i

def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    i = scene_at(t)
    st = seg_start(i) - 0.15
    lt = t - st
    top, bot = scene_colors(i)
    bg(c, top, bot)
    # ранг алмашиши: олдинги ранг доира бўлиб қисқаради (хато→тўғри) ёки юқорига сирғанади
    if i > 0:
        k = prog(lt, 0.0, 0.35)
        if k < 1:
            pt, pb = scene_colors(i - 1)
            c.save()
            if i % 2 == 0 and i != 11:    # қизилдан яшилга: доира кенгаяди
                c.rectangle(0, 0, W, H)
                c.arc_negative(W / 2, 800, ease(k) * 1400, 2 * math.pi, 0)
                c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip()
            else:                          # кейинги хатога: пастдан юқорига
                c.rectangle(0, 0, W, H * (1 - ease(k))); c.clip()
            bg(c, pt, pb)
            c.restore()
    if i == 0:
        hook(c, t)
    elif i == 11:
        outro(c, t)
    else:
        c.save()
        # иллюстрация кириши: енгил сирғаниш
        k = ease(prog(lt, 0.0, 0.4))
        c.translate(0, (1 - k) * 60)
        c.translate(FX, GROUND); c.scale(ILS, ILS); c.translate(-FX, -GROUND)
        illus(c, i, lt)
        c.restore()
        stamp(c, W - 170, 430, i % 2 == 0, prog(lt, 0.3, 0.6))
        top_label(c, i, lt)
        keyword(c, i, lt)
        score_bar(c, i, t)
    if i != 11:
        subtitle(c, i, t)
    else:
        pass
    # бутун видео бошида қорадан чиқиш
    if t < 0.3:
        c.set_source_rgba(0, 0, 0, 1 - t / 0.3); c.paint()
    return surf

# ---------------- товуш ----------------
SFX = os.path.join(ROOT, "assets/sfx")
def build_audio(path):
    """Овоз бўлакларини паузалар билан жойлаштириш + SFX."""
    voice = os.path.join(HERE, "audio/voice.mp3")
    inputs = ["-i", voice]
    filt = []
    labels = []
    for k, (s, e, ns) in enumerate(SEG):
        d = int(ns * 1000)
        filt.append(f"[0:a]atrim={s:.3f}:{min(e + 0.12, LINES[k+1][0] if k + 1 < len(LINES) else e + 0.4):.3f},asetpts=PTS-STARTPTS,adelay={d}|{d}[v{k}]")
        labels.append(f"[v{k}]")
    # SFX рўйхати: (файл, вақт, овоз баландлиги)
    ev = [("riser_1.mp3", 0.1, 0.35), ("pop_1.mp3", seg_start(0) + 2.2, 0.8)]
    for n in range(5):
        ev.append(("ding_success_1.mp3", seg_start(0) + 2.8 + n * 0.18, 0.0))  # жойни сақлаш учун (0)
    for k in range(1, 11):
        st = seg_start(k) - 0.15
        if k % 2 == 1:
            ev.append(("whoosh_1.mp3", st - 0.05, 0.55))
            ev.append(("WRONG", st + 0.3, 0.55))
        else:
            ev.append(("swoosh_transition_1.mp3", st - 0.05, 0.5))
            ev.append(("ding_success_1.mp3", st + 0.3, 0.6))
            ev.append(("pop_2.mp3", seg_start(k) + 0.9, 0.6))
        ev.append(("pop_1.mp3", st + 0.45, 0.45))
    t0 = seg_start(11)
    ev += [("whoosh_2.mp3", t0 - 0.2, 0.55), ("sparkle_1.mp3", t0 + 0.05, 0.6), ("click_1.mp3", t0 + 4.85, 0.9),
           ("chime_1.mp3", t0 + 4.95, 0.5)]
    ev = [e for e in ev if e[2] > 0]
    # «хато» товуши — иккита паст тон (ўзимиз ясаймиз)
    wrong = os.path.join(OUT, "wrong.wav")
    if not os.path.exists(wrong):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                        "aevalsrc='0.5*sgn(sin(2*PI*196*t))*exp(-3*t)*lt(t,0.18)+0.5*sgn(sin(2*PI*147*t))*exp(-3*(t-0.2))*gt(t,0.2)':d=0.55:s=44100",
                        "-af", "lowpass=f=1800,volume=0.5", "-ac", "2", wrong], check=True)
    for n, (f, at, vol) in enumerate(ev):
        src = wrong if f == "WRONG" else os.path.join(SFX, f)
        inputs += ["-i", src]
        d = max(0, int(at * 1000))
        idx = len(inputs) // 2 - 1
        filt.append(f"[{idx}:a]aformat=channel_layouts=stereo,volume={vol},adelay={d}|{d}[s{n}]")
        labels.append(f"[s{n}]")
    inputs += ["-f", "lavfi", "-t", f"{DUR:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]
    labels.insert(0, f"[{inputs.count('-i') - 1}:a]")
    filt.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first,alimiter=limit=0.95:level=false,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.79:level=false[out]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt),
                    "-map", "[out]", "-ar", "44100", "-ac", "2", path], check=True)

def main():
    if os.environ.get("PREVIEW"):
        fd = os.path.join(OUT, "frames"); os.makedirs(fd, exist_ok=True)
        ts = [float(x) for x in os.environ["PREVIEW"].split(",")] if os.environ["PREVIEW"] != "1" else \
             [seg_start(k) + 2.0 for k in range(12)] + [DUR - 0.5]
        for t in ts:
            frame(t).write_to_png(os.path.join(fd, f"f_{t:06.2f}.png"))
        print("DUR", DUR); return
    wav = os.path.join(OUT, "mix.wav")
    build_audio(wav)
    out = os.path.join(OUT, "bel-5-xato.mp4")
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for f in range(n):
        s = frame(f / FPS)
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close(); p.wait()
    print("OK", out, DUR)

if __name__ == "__main__":
    main()
