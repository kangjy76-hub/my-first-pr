import math, os, json
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(BASE, "..", "fonts")
OUT = os.path.join(BASE, "frames"); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
K = (26, 26, 30)
CREAM = (253, 246, 236)
YEL = (255, 228, 92)
RED = (226, 38, 58)
WHITE = (255, 255, 255)

def F(name, size): return ImageFont.truetype(os.path.join(FD, name), size)
BOLD = lambda s: F("NotoKR-Bold.ttf", s)
BLACK = lambda s: F("NotoKR-Black.ttf", s)
HAN = lambda s: F("BlackHanSans.ttf", s)
EMOJI = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)

def emoji_img(ch, size):
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMOJI, embedded_color=True)
    bb = im.getbbox() or (0, 0, 1, 1)
    im = im.crop(bb)
    r = size / im.height
    return im.resize((max(1, int(im.width * r)), size), Image.LANCZOS)

def is_emoji(s): return any(ord(c) > 0x2600 and not (0xAC00 <= ord(c) <= 0xD7A3) and not (0x3000 <= ord(c) <= 0x9FFF) for c in s)

def rich_width(segs, font):
    w = 0
    for t, c in segs:
        w += (font.size + 8) if c == "emoji" else font.getlength(t)
    return w

def draw_rich(img, x, y, segs, font, center=False, stroke=0, stroke_fill=None):
    d = ImageDraw.Draw(img)
    if center: x = x - rich_width(segs, font) / 2
    for t, c in segs:
        if c == "emoji":
            e = emoji_img(t, int(font.size * 0.95))
            img.alpha_composite(e, (int(x), int(y + font.size * 0.18)))
            x += font.size + 8
        else:
            d.text((x, y), t, font=font, fill=c, stroke_width=stroke, stroke_fill=stroke_fill)
            x += font.getlength(t)

def rrect(d, box, r, fill, outline=K, width=6):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def shadow_box(img, box, fill, off=12, width=7, r=0):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0 + off, y0 + off, x1 + off, y1 + off), r, fill=K)
    d.rounded_rectangle(box, r, fill=fill, outline=K, width=width)

# ---------- backgrounds ----------
def burst(size, base, ray, center, n=36):
    im = Image.new("RGBA", size, base + (255,))
    d = ImageDraw.Draw(im)
    cx, cy = center; R = 2000
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = a0 + math.pi / n * 0.8
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=ray + (255,))
    dots = Image.new("RGBA", size, (0, 0, 0, 0)); dd = ImageDraw.Draw(dots)
    for yy in range(0, size[1], 26):
        for xx in range(0 if (yy // 26) % 2 else 13, size[0], 26):
            dd.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), fill=WHITE + (110,))
    im.alpha_composite(dots)
    return im

# ---------- drawing helpers on a 2x layer ----------
class Pen:
    def __init__(self, w, h, s=2):
        self.s = s; self.im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def _b(self, b): return [v * self.s for v in b]
    def E(self, b, fill, ow=7):
        self.d.ellipse(self._b(b), fill=fill, outline=K if ow else None, width=ow * self.s)
    def P(self, pts, fill, ow=7):
        p = [(x * self.s, y * self.s) for x, y in pts]
        self.d.polygon(p, fill=fill)
        if ow: self.d.line(p + [p[0]], fill=K, width=ow * self.s, joint="curve")
    def R(self, b, fill, r=10, ow=7):
        self.d.rounded_rectangle(self._b(b), r * self.s, fill=fill, outline=K if ow else None, width=ow * self.s)
    def arc(self, b, a0, a1, w=6):
        self.d.arc(self._b(b), a0, a1, fill=K, width=w * self.s)
    def line(self, pts, w=6, fill=K):
        self.d.line([(x * self.s, y * self.s) for x, y in pts], fill=fill, width=w * self.s, joint="curve")
    def eyes(self, lx, rx, y, r=20):
        for x in (lx, rx):
            self.E((x - r, y - r * 1.15, x + r, y + r * 1.15), K, 0)
            self.E((x - r * 0.55, y - r * 0.75, x - r * 0.05, y - r * 0.2), WHITE, 0)
    def blush(self, lx, rx, y, w=34, h=18):
        for x in (lx, rx): self.E((x - w, y - h, x + w, y + h), (255, 150, 160), 0)
    def smile(self, cx, y, w=34):
        self.arc((cx - w, y - w * 0.8, cx + w, y + w * 0.6), 20, 160, 6)
    def heart(self, cx, cy, r, fill=(255, 77, 109), ow=6):
        pts = []
        for i in range(60):
            t = 2 * math.pi * i / 60
            x = 16 * math.sin(t) ** 3
            y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.append((cx + x * r / 16, cy + y * r / 16))
        self.P(pts, fill, ow)
        self.E((cx - r * 0.55, cy - r * 0.55, cx - r * 0.25, cy - r * 0.28), (255, 255, 255, 200), 0)
    def get(self):
        return self.im.resize((self.im.width // self.s, self.im.height // self.s), Image.LANCZOS)

def sparkle(img, cx, cy, r, fill=(255, 240, 150)):
    p = Pen(int(r * 2.4), int(r * 2.4)); c = r * 1.2
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.28
        pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
    p.P(pts, fill, 4)
    img.alpha_composite(p.get(), (int(cx - c), int(cy - c)))

def heart_at(img, cx, cy, r, fill=(255, 77, 109)):
    p = Pen(int(r * 2.6), int(r * 2.6)); p.heart(r * 1.3, r * 1.3, r, fill)
    img.alpha_composite(p.get(), (int(cx - r * 1.3), int(cy - r * 1.3)))

# ---------- characters (box 600x700) ----------
def wool(p, cx, cy, rx, ry, n, r, col):
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        p.E((x - r, y - r, x + r, y + r), col)
    p.E((cx - rx, cy - ry, cx + rx, cy + ry), col, 0)

def sheep(arm=True, heart=True):
    p = Pen(600, 700); PINK = (248, 165, 181); FACE = (255, 233, 214); HORN = (214, 170, 120)
    wool(p, 300, 560, 170, 90, 12, 60, PINK)                 # body
    if arm:
        p.line([(450, 520), (540, 400)], 26, K); p.line([(450, 520), (540, 400)], 14, FACE)
        p.E((515, 365, 565, 415), FACE, 6)
    for x in (130, 470):                                       # horns
        p.E((x - 48, 250, x + 48, 346), HORN); p.E((x - 22, 276, x + 22, 320), (190, 140, 95), 5)
    wool(p, 300, 190, 150, 85, 12, 58, PINK)                 # head wool
    p.E((165, 175, 435, 445), FACE)                           # face
    wool(p, 300, 175, 110, 40, 9, 42, PINK)                   # fringe
    p.eyes(245, 355, 300, 19); p.blush(205, 395, 352); p.smile(300, 360, 30)
    if heart: p.heart(540, 340, 46)
    return p.get()

def horse(prop="ring"):
    p = Pen(600, 700); BR = (216, 154, 94); DK = (92, 52, 32); MZ = (242, 207, 160)
    p.P([(130, 520), (60, 610), (95, 650), (170, 560)], DK)   # tail
    for x in (190, 255, 345, 410): p.R((x - 28, 560, x + 28, 690), BR, 8); p.R((x - 28, 655, x + 28, 690), DK, 6)
    p.E((140, 430, 470, 650), BR)                             # body
    p.P([(175, 120), (150, 20), (245, 85)], BR); p.P([(425, 120), (450, 20), (355, 85)], BR)
    p.E((130, 60, 470, 410), BR)                              # head
    p.P([(200, 85), (230, 40), (300, 25), (370, 40), (400, 85), (360, 110), (330, 90), (300, 112), (270, 90), (240, 110)], DK)
    p.E((175, 240, 425, 420), MZ)
    p.E((250, 300, 274, 330), K, 0); p.E((326, 300, 350, 330), K, 0)
    p.smile(300, 368, 28)
    p.eyes(245, 355, 200, 20); p.blush(175, 425, 270)
    if prop == "ring":
        p.E((440, 420, 560, 540), None, 0)
        p.d.ellipse([v * 2 for v in (455, 440, 545, 530)], outline=(255, 205, 60), width=22)
        p.d.ellipse([v * 2 for v in (448, 433, 552, 537)], outline=K, width=8)
        p.d.ellipse([v * 2 for v in (466, 451, 534, 519)], outline=K, width=8)
        p.P([(500, 395), (530, 425), (500, 455), (470, 425)], (180, 235, 255), 6)
    return p.get()

def pig(prop="balloon"):
    p = Pen(600, 700); PK = (248, 178, 192); DPK = (238, 132, 156)
    if prop == "balloon":
        p.line([(470, 470), (520, 300), (510, 200)], 5)
        p.heart(510, 150, 75)
    for x in (210, 270, 330, 390): p.R((x - 26, 580, x + 26, 680), PK, 10)
    p.E((140, 440, 460, 650), PK)                             # body
    p.line([(462, 520), (500, 500), (490, 540), (520, 525)], 6)  # curly tail
    p.P([(150, 150), (140, 40), (240, 100)], DPK); p.P([(450, 150), (460, 40), (360, 100)], DPK)
    p.E((110, 70, 490, 460), PK)                              # head
    p.E((215, 270, 385, 380), DPK)                            # snout
    p.E((252, 305, 284, 345), (120, 50, 70), 0); p.E((316, 305, 348, 345), (120, 50, 70), 0)
    p.eyes(225, 375, 220, 19); p.blush(170, 430, 300)
    p.smile(300, 415, 26)
    return p.get()

def rooster(prop="letter"):
    p = Pen(600, 700); WH = (255, 248, 236); RD = (230, 55, 60); YL = (255, 196, 40)
    for i, col in enumerate([(70, 160, 90), (40, 110, 200), (230, 80, 60)]):   # tail
        p.E((380 + i * 30, 300 + i * 40, 520 + i * 25, 420 + i * 45), col)
    p.R((235, 600, 255, 680), YL, 4); p.R((335, 600, 355, 680), YL, 4)
    p.line([(215, 680), (275, 680)], 10, K); p.line([(315, 680), (375, 680)], 10, K)
    p.E((140, 380, 470, 640), WH)                             # body
    p.E((160, 450, 300, 560), (245, 232, 210))                # wing
    for i, x in enumerate((230, 290, 350)): p.E((x - 42, 30 + (i % 2) * 15, x + 42, 120 + (i % 2) * 10), RD)  # comb
    p.E((150, 80, 450, 390), WH)                              # head
    p.P([(270, 250), (330, 250), (300, 305)], YL)             # beak
    p.E((280, 300, 320, 360), RD)                             # wattle
    p.eyes(240, 360, 205, 18); p.blush(195, 405, 265, 28, 15)
    if prop == "letter":
        p.R((420, 440, 580, 550), (255, 255, 255), 10)
        p.line([(420, 445), (500, 500), (580, 445)], 6)
        p.heart(500, 515, 22)
    return p.get()

def mini(fn, h, **kw):
    im = fn(**kw); r = h / im.height
    return im.resize((int(im.width * r), h), Image.LANCZOS)

# ---------- UI parts ----------
def header(img, label, page):
    d = ImageDraw.Draw(img)
    f = BOLD(34); tw = f.getlength(label)
    d.rounded_rectangle((48, 44, 48 + tw + 50, 108), 32, fill=K)
    d.text((48 + 25, 49), label, font=f, fill=(255, 216, 77))
    d.rounded_rectangle((935, 44, 1030, 108), 32, fill=WHITE, outline=K, width=5)
    d.text((982, 76), page, font=BOLD(34), fill=K, anchor="mm")

def big_title(img, a, b, y=150):
    d = ImageDraw.Draw(img); f = HAN(130); x = 52
    for t, col in ((a, (255, 222, 70)), (b, WHITE)):
        d.text((x + 9, y + 9), t, font=f, fill=K, stroke_width=9, stroke_fill=K)
        d.text((x, y), t, font=f, fill=col, stroke_width=9, stroke_fill=K)
        x += f.getlength(t) + 18

def bubble(img, box, lines, tail, font=None):
    font = font or BLACK(54)
    p = Pen(W, H, 1); x0, y0, x1, y1 = box; tx, ty = tail
    cx = (x0 + x1) / 2
    p.P([(tx - 35, y1 - 6), (tx + 35, y1 - 6), (tx, ty)], WHITE, 7)
    img.alpha_composite(p.get())
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, 70, fill=WHITE, outline=K, width=7)
    d.polygon([(tx - 30, y1 - 9), (tx + 30, y1 - 9), (tx, ty - 10)], fill=WHITE)
    lh = font.size * 1.22; yy = (y0 + y1) / 2 - lh * len(lines) / 2
    for segs in lines:
        draw_rich(img, cx, yy, segs, font, center=True); yy += lh

def stamp(img, text, cx, cy, size=88, angle=6):
    f = HAN(size); tw = int(f.getlength(text)) + 60
    layer = Image.new("RGBA", (tw, size + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.text((30 + 6, 22 + 6), text, font=f, fill=K, stroke_width=8, stroke_fill=K)
    d.text((30, 22), text, font=f, fill=(255, 222, 70), stroke_width=8, stroke_fill=K)
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

def tag(img, text, x, y):
    d = ImageDraw.Draw(img); f = BOLD(40); tw = f.getlength(text)
    d.rounded_rectangle((x, y, x + tw + 44, y + 70), 14, fill=K)
    d.text((x + 22, y + 7), text, font=f, fill=WHITE)

def rows(img, items, y0=1300, h=108, gap=34):
    for i, segs in enumerate(items):
        y = y0 + i * (h + gap)
        shadow_box(img, (62, y, 1018, y + h), YEL if i == 0 else WHITE, off=9, width=6)
        draw_rich(img, 100, y + 22, segs, BOLD(46))

def sub_bar(img, text):
    d = ImageDraw.Draw(img); f = BLACK(46); tw = f.getlength(text)
    x0 = (W - tw) / 2 - 36; x1 = (W + tw) / 2 + 36
    d.rounded_rectangle((x0, 1742, x1, 1832), 22, fill=K, outline=(255, 216, 77), width=5)
    d.text((W / 2, 1786), text, font=f, fill=WHITE, anchor="mm")
    d.text((W / 2, 1880), "※ 전통 띠 궁합 통설로 보는 재미용 운세예요", font=BOLD(30), fill=(130, 120, 110), anchor="mm")

def panel(img, box, base, ray, center=None):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img); d.rectangle((x0 + 14, y0 + 14, x1 + 14, y1 + 14), fill=K)
    w, h = x1 - x0, y1 - y0
    bg = burst((w, h), base, ray, center or (w // 2, h // 2))
    img.alpha_composite(bg, (x0, y0))
    d.rectangle(box, outline=K, width=8)

def canvas():
    return Image.new("RGBA", (W, H), CREAM + (255,))

# ---------- scenes ----------
LABEL = "2027 정미년 연애운"
def r_(t): return (t, RED)
def k_(t): return (t, K)
def e_(t): return (t, "emoji")

def scene1():
    img = canvas(); header(img, LABEL, "1/6")
    panel(img, (52, 150, 1028, 1240), (255, 214, 64), (255, 232, 120), (488, 700))
    d = ImageDraw.Draw(img); f = HAN(150)
    for i, t in enumerate(["내년에", "인연 들어오는", "띠 TOP 3"]):
        ff = f if i != 1 else HAN(128)
        tw = ff.getlength(t); x = (W - tw) / 2; y = 200 + i * 165
        d.text((x + 10, y + 10), t, font=ff, fill=K, stroke_width=10, stroke_fill=K)
        d.text((x, y), t, font=ff, fill=WHITE if i != 1 else (255, 90, 120), stroke_width=10, stroke_fill=K)
    s = mini(sheep, 560); img.alpha_composite(s, ((W - s.width) // 2, 680))
    for (x, y, r) in [(140, 760, 40), (945, 830, 34), (170, 1080, 30), (900, 1010, 44), (120, 620, 26)]:
        heart_at(img, x, y, r)
    sparkle(img, 955, 975, 30); sparkle(img, 230, 930, 28)
    bubble(img, (760, 1080, 1000, 1170), [[k_("끝까지 봐요~")]], (800, 1060), BLACK(36))
    d.rectangle((52, 1270, 1028, 1440), fill=K)
    d.text((W / 2, 1318), "2027년 붉은 양의 해", font=BLACK(52), fill=(255, 216, 77), anchor="mm")
    d.text((W / 2, 1392), "내 띠도 인연이 들어올까?", font=BLACK(52), fill=WHITE, anchor="mm")
    return img

def scene2():
    img = canvas(); header(img, LABEL, "2/6")
    panel(img, (52, 150, 1028, 900), (255, 200, 210), (255, 222, 228), (300, 450))
    s = mini(sheep, 620, arm=False, heart=False); img.alpha_composite(s, (20, 270))
    bubble(img, (520, 200, 990, 400), [[k_("2027년은")], [r_("정미년(丁未年)"), k_("!")]], (590, 440), BLACK(54))
    shadow_box(img, (560, 600, 990, 760), WHITE, off=8, width=6)
    d = ImageDraw.Draw(img)
    d.text((590, 618), "60년 만의", font=BOLD(40), fill=K)
    draw_rich(img, 590, 672, [r_("붉은 양의 해"), k_("예요")], BOLD(40))
    sparkle(img, 140, 220, 30)
    # panel 2: red thread of fate
    panel(img, (52, 940, 1028, 1450), WHITE, (246, 244, 240), (540, 1195))
    m = [mini(horse, 250, prop=None), mini(pig, 250, prop=None), mini(rooster, 250, prop=None)]
    xs = [120, 420, 720]
    p = Pen(W, H, 1)
    p.line([(230, 1290), (380, 1360), (530, 1290), (680, 1360), (830, 1290)], 8, (226, 38, 58))
    img.alpha_composite(p.get())
    for im, x in zip(m, xs): img.alpha_composite(im, (x, 1000))
    for x in (380, 680): heart_at(img, x, 1360, 34)
    shadow_box(img, (62, 1490, 1018, 1680), YEL, off=9, width=6)
    draw_rich(img, W / 2, 1510, [k_("양과 "), r_("합(合)"), k_("을 이루는 띠에게")], BOLD(46), center=True)
    draw_rich(img, W / 2, 1585, [k_("→ "), r_("좋은 인연"), k_("이 찾아와요!")], BOLD(46), center=True)
    return img

def char_scene(page, a, b, base, ray, char, bubble_lines, tail_x, years, stamp_t, items):
    img = canvas(); header(img, LABEL, page); big_title(img, a, b)
    panel(img, (52, 272, 1028, 1268), base, ray, (560, 640))
    img.alpha_composite(char, (430, 1262 - char.height))
    bubble(img, (100, 330, 520, 520), bubble_lines, (390, 560), BLACK(54))
    sparkle(img, 215, 740, 34); sparkle(img, 905, 775, 34); sparkle(img, 855, 575, 24)
    heart_at(img, 175, 1035, 48); heart_at(img, 960, 470, 34)
    tag(img, years, 88, 1165)
    stamp(img, stamp_t, 870, 1185)
    rows(img, items)
    return img

def scene3():
    return char_scene("3/6", "첫 번째", "말띠", (255, 214, 170), (255, 232, 205), mini(horse, 720),
        [[k_("결혼 얘기")], [k_("솔솔~")]], 390, "1966·78·90·2002년생", "인연의 해",
        [[e_("🐴"), k_(" 양띠와 "), r_("육합(오·미)"), k_(" 짝꿍 관계")],
         [e_("💍"), k_(" 연애 중이라면 "), r_("결혼 이야기")],
         [e_("💕"), k_(" 솔로라면 "), r_("오래 갈 인연"), k_(" 등장")]])

def scene4():
    return char_scene("4/6", "두 번째", "돼지띠", (255, 196, 214), (255, 222, 232), mini(pig, 700),
        [[k_("삼재여도")], [r_("괜찮아!")]], 390, "1971·83·95·2007년생", "반전 연애운",
        [[e_("🐷"), k_(" 양띠와 "), r_("삼합(해·묘·미)"), k_(" + 귀인")],
         [e_("🌤"), k_(" 날삼재 마지막 해, "), r_("인연운은 UP")],
         [e_("💌"), k_(" 마음 열면 "), r_("기회"), k_("가 와요")]])

def scene5():
    return char_scene("5/6", "세 번째", "닭띠", (196, 226, 255), (222, 240, 255), mini(rooster, 700),
        [[k_("소개팅")], [k_("들어와요!")]], 390, "1969·81·93·2005년생", "귀인 소개",
        [[e_("🐔"), k_(" 2027년 "), r_("천을귀인"), k_("이 닭띠에게")],
         [e_("👫"), k_(" 친구 소개·모임에서 "), r_("인연")],
         [e_("📱"), k_(" 놓치지 말고 "), r_("먼저 연락"), k_("하기")]])

def scene6():
    img = canvas(); header(img, LABEL, "6/6")
    panel(img, (52, 150, 1028, 1100), (255, 222, 120), (255, 238, 170), (540, 640))
    s = mini(sheep, 560); img.alpha_composite(s, ((W - s.width) // 2, 410))
    for fn, x, kw in ((horse, 70, {"prop": None}), (pig, 750, {"prop": None})):
        m = mini(fn, 340, **kw); img.alpha_composite(m, (x, 1095 - m.height))
    m = mini(rooster, 270, prop=None); img.alpha_composite(m, ((W - m.width) // 2 - 20, 1095 - m.height))
    bubble(img, (110, 190, 640, 400), [[k_("내 띠도 있었어?")], [r_("댓글로 알려줘!")]], (470, 440), BLACK(54))
    heart_at(img, 900, 250, 40); heart_at(img, 140, 520, 32); sparkle(img, 720, 300, 30)
    d = ImageDraw.Draw(img)
    d.rectangle((52, 1130, 1028, 1290), fill=K)
    draw_rich(img, W / 2, 1140, [e_("🐴"), (" 말띠 · ", WHITE), e_("🐷"), (" 돼지띠 · ", WHITE), e_("🐔"), (" 닭띠", WHITE)], BOLD(46), center=True)
    d.text((W / 2, 1250), "2027년 연애운 주목!", font=BLACK(46), fill=(255, 216, 77), anchor="mm")
    shadow_box(img, (62, 1330, 1018, 1450), YEL, off=9, width=6)
    draw_rich(img, W / 2, 1352, [e_("⚠"), k_(" 쥐띠·소띠는 "), r_("연애 말다툼"), k_(" 주의")], BOLD(46), center=True)
    shadow_box(img, (62, 1490, 1018, 1680), WHITE, off=9, width=6)
    draw_rich(img, W / 2, 1510, [k_("인연은 운보다")], BOLD(46), center=True)
    draw_rich(img, W / 2, 1585, [r_("먼저 다가가는 용기"), k_("에서 시작돼요")], BOLD(46), center=True)
    return img

# narration-timed subtitles (seconds)
TIMELINE = [
    (scene1, [(1.8, "2027년, 솔로 탈출하는 띠가 있어요"), (2.2, "내 띠도 있는지 끝까지 보세요")]),
    (scene2, [(2.6, "2027년은 정미년, 붉은 양의 해예요"), (3.0, "양과 손잡는 띠에게 좋은 인연이 와요")]),
    (scene3, [(1.6, "첫 번째, 말띠!"), (2.6, "양띠와 육합, 짝꿍 관계예요"), (3.0, "연애 중이면 결혼 이야기가 나올 수도"), (3.0, "솔로라면 오래 갈 사람을 만나요")]),
    (scene4, [(1.6, "두 번째, 돼지띠!"), (2.6, "날삼재 마지막 해라 걱정되셨죠?"), (3.6, "삼합에 귀인까지, 인연운은 오히려 좋아요"), (2.4, "마음 열면 기회가 와요")]),
    (scene5, [(1.6, "세 번째, 닭띠!"), (2.8, "2027년 귀인이 닭띠에게 와요"), (3.6, "친구 소개나 모임 인연을 놓치지 마세요")]),
    (scene6, [(3.0, "쥐띠·소띠는 연애에서도 말 한마디 조심!"), (2.6, "내 띠 있었나요? 댓글로 알려주세요"), (3.4, "인연은 먼저 다가가는 용기에서 시작돼요")]),
]

LEAD, GAP, SCENE_GAP, TAIL = 0.3, 0.18, 0.4, 1.0
def apply_voice(path):
    lens = json.load(open(path))["lens"]; i = 0; starts = []; t = LEAD
    for si, (fn, subs) in enumerate(TIMELINE):
        new = []
        for k, (_, text) in enumerate(subs):
            last_in_scene = k == len(subs) - 1; last = last_in_scene and si == len(TIMELINE) - 1
            d = lens[i] + (TAIL if last else SCENE_GAP if last_in_scene else GAP)
            if i == 0: d += LEAD
            starts.append(t); t += lens[i] + (TAIL if last else SCENE_GAP if last_in_scene else GAP)
            new.append((d, text)); i += 1
        TIMELINE[si] = (fn, new)
    json.dump({"starts": starts, "total": t}, open(os.path.join(BASE, "starts.json"), "w"))

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1: apply_voice(sys.argv[1])
    lst = []; srt = []; t = 0.0; n = 0
    def ts(x):
        h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60
        return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"
    for si, (fn, subs) in enumerate(TIMELINE):
        base = fn()
        base.convert("RGB").save(os.path.join(OUT, f"card{si + 1}.png"))
        for dur, text in subs:
            im = base.copy(); sub_bar(im, text)
            name = f"f{n:02d}.png"; im.convert("RGB").save(os.path.join(OUT, name))
            lst.append((name, dur)); n += 1
            srt.append(f"{len(srt) + 1}\n{ts(t)} --> {ts(t + dur)}\n{text}\n"); t += dur
    with open(os.path.join(OUT, "list.txt"), "w") as f:
        for name, dur in lst: f.write(f"file '{name}'\nduration {dur}\n")
        f.write(f"file '{lst[-1][0]}'\n")
    with open(os.path.join(BASE, "ep3.srt"), "w") as f: f.write("\n".join(srt))
    print("total", round(t, 1), "s,", n, "frames")
