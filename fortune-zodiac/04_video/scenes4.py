import os, sys, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import *   # helpers, characters, fonts from episode 3
import render as R

LABEL = "2027 정미년 삼재"

def rabbit(prop="coin"):
    p = Pen(600, 760); WH = (255, 252, 248); PK = (255, 180, 195)
    if prop == "coin":
        p.E((430, 470, 570, 610), (255, 205, 60)); p.E((455, 495, 545, 585), (255, 222, 110), 5)
        p.d.text((500 * 2, 540 * 2), "₩", font=BLACK(90), fill=(180, 120, 20), anchor="mm")
    for x in (230, 370): p.R((x - 30, 640, x + 30, 740), WH, 18)
    p.E((150, 480, 450, 720), WH)                                   # body
    p.E((440, 600, 490, 650), WH)                                   # tail
    for cx in (225, 375):                                           # ears
        p.E((cx - 50, 10, cx + 50, 300), WH); p.E((cx - 24, 50, cx + 24, 260), PK, 0)
    p.E((120, 200, 480, 520), WH)                                   # head
    p.eyes(240, 360, 340, 19); p.blush(185, 415, 405, 30, 16)
    p.P([(285, 392), (315, 392), (300, 410)], (240, 120, 140), 4)
    p.smile(300, 430, 24)
    return p.get()

def r_(t): return (t, RED)
def k_(t): return (t, K)
def e_(t): return (t, "emoji")

def scene1():
    img = canvas(); header(img, LABEL, "1/6")
    panel(img, (52, 150, 1028, 1240), (255, 214, 64), (255, 232, 120), (488, 700))
    d = ImageDraw.Draw(img)
    for i, (t, size, col) in enumerate([("2027년", 150, WHITE), ("삼재 띠", 170, (255, 90, 90)), ("총정리", 150, WHITE)]):
        f = HAN(size); tw = f.getlength(t); x = (W - tw) / 2; y = 190 + i * 170
        d.text((x + 10, y + 10), t, font=f, fill=K, stroke_width=10, stroke_fill=K)
        d.text((x, y), t, font=f, fill=col, stroke_width=10, stroke_fill=K)
    s = mini(sheep, 540, arm=True, heart=False); img.alpha_composite(s, ((W - s.width) // 2, 700))
    for x, y in [(150, 760), (930, 820), (170, 1100)]: sparkle(img, x, y, 32)
    bubble(img, (700, 1040, 1000, 1150), [[k_("내 띠도 삼재?")]], (760, 1015), BLACK(38))
    d.rectangle((52, 1270, 1028, 1440), fill=K)
    d.text((W / 2, 1318), "날삼재·들삼재 한 번에 정리", font=BLACK(52), fill=(255, 216, 77), anchor="mm")
    d.text((W / 2, 1392), "내 띠도 삼재일까?", font=BLACK(52), fill=WHITE, anchor="mm")
    return img

def scene2():
    img = canvas(); header(img, LABEL, "2/6")
    panel(img, (52, 150, 1028, 820), (210, 230, 255), (230, 242, 255), (300, 420))
    s = mini(sheep, 560, arm=False, heart=False); img.alpha_composite(s, (40, 250))
    bubble(img, (520, 200, 990, 400), [[k_("삼재(三災)가")], [r_("뭐예요?")]], (590, 440), BLACK(54))
    shadow_box(img, (560, 560, 990, 740), WHITE, off=8, width=6)
    draw_rich(img, 590, 580, [k_("12년마다 찾아오는")], BOLD(40))
    draw_rich(img, 590, 640, [r_("3년의 고비"), k_("예요")], BOLD(40))
    # three-step timeline
    d = ImageDraw.Draw(img)
    steps = [("들삼재", "2025", "들어옴", WHITE), ("눌삼재", "2026", "머묾", WHITE), ("날삼재", "2027", "나감", YEL)]
    for i, (a, y, b, col) in enumerate(steps):
        x0 = 62 + i * 330; box = (x0, 870, x0 + 290, 1150)
        shadow_box(img, box, col, off=9, width=6)
        d.text(((box[0] + box[2]) / 2, 930), a, font=HAN(64), fill=RED if i == 2 else K, anchor="mm")
        d.text(((box[0] + box[2]) / 2, 1020), y + "년", font=BLACK(54), fill=K, anchor="mm")
        d.text(((box[0] + box[2]) / 2, 1095), b, font=BOLD(40), fill=(110, 100, 95), anchor="mm")
        if i < 2:
            d.polygon([(x0 + 300, 990), (x0 + 330, 1010), (x0 + 300, 1030)], fill=K)
    shadow_box(img, (62, 1210, 1018, 1400), YEL, off=9, width=6)
    draw_rich(img, W / 2, 1230, [k_("2027년 "), r_("날삼재"), k_(" = 마지막 해")], BOLD(48), center=True)
    draw_rich(img, W / 2, 1305, [e_("🐷"), k_(" 돼지띠 · "), e_("🐰"), k_(" 토끼띠 · "), e_("🐑"), k_(" 양띠")], BOLD(48), center=True)
    return img

def scene6():
    img = canvas(); header(img, LABEL, "6/6")
    panel(img, (52, 150, 1028, 1100), (255, 222, 120), (255, 238, 170), (540, 640))
    s = mini(sheep, 540); img.alpha_composite(s, ((W - s.width) // 2, 450))
    m = mini(pig, 330, prop=None); img.alpha_composite(m, (70, 1095 - m.height))
    m = mini(rabbit, 360, prop=None); img.alpha_composite(m, (790, 1095 - m.height))
    bubble(img, (110, 190, 640, 400), [[k_("내 띠도 있었어?")], [r_("댓글로 알려줘!")]], (470, 440), BLACK(54))
    stamp(img, "삼재 끝!", 820, 330, 92, -6)
    for x, y in [(140, 540), (930, 560), (720, 470)]: sparkle(img, x, y, 30)
    d = ImageDraw.Draw(img)
    d.rectangle((52, 1130, 1028, 1290), fill=K)
    d.text((W / 2, 1172), "2028년 들삼재 예고", font=BLACK(46), fill=(255, 216, 77), anchor="mm")
    draw_rich(img, W / 2, 1210, [e_("🐯"), (" 호랑이띠 · ", WHITE), e_("🐴"), (" 말띠 · ", WHITE), e_("🐶"), (" 개띠", WHITE)], BOLD(46), center=True)
    shadow_box(img, (62, 1330, 1018, 1450), YEL, off=9, width=6)
    draw_rich(img, W / 2, 1352, [e_("📅"), k_(" 2027년 하반기부터 "), r_("미리 준비")], BOLD(46), center=True)
    shadow_box(img, (62, 1490, 1018, 1680), WHITE, off=9, width=6)
    draw_rich(img, W / 2, 1510, [k_("삼재는 겁낼 게 아니라")], BOLD(46), center=True)
    draw_rich(img, W / 2, 1585, [r_("미리 대비하라는 신호"), k_("예요")], BOLD(46), center=True)
    return img

def scene3():
    return char_scene("3/6", "첫 번째", "돼지띠", (255, 196, 214), (255, 222, 232), mini(pig, 700, prop=None),
        [[k_("드디어")], [r_("삼재 끝!")]], 390, "1971·83·95·2007년생", "날삼재",
        [[e_("🐷"), k_(" 날삼재, "), r_("삼재가 끝나는 해")],
         [e_("💕"), k_(" 삼합+귀인으로 "), r_("인연운은 UP")],
         [e_("✍"), k_(" 보증·큰돈 거래는 "), r_("신중하게")]])

def scene4():
    return char_scene("4/6", "두 번째", "토끼띠", (255, 236, 200), (255, 246, 222), mini(rabbit, 720),
        [[k_("부수입")], [k_("기회 와요!")]], 390, "1963·75·87·99년생", "날삼재",
        [[e_("🐰"), k_(" 날삼재, "), r_("마지막 고비")],
         [e_("💰"), k_(" 귀인 소개로 "), r_("부수입·추가 수익")],
         [e_("🐢"), k_(" 큰 투자는 "), r_("천천히")]])

def scene5():
    return char_scene("5/6", "세 번째", "양띠", (220, 240, 210), (236, 248, 230), mini(sheep, 700, arm=True, heart=False),
        [[k_("내 해인데")], [r_("삼재까지?")]], 390, "1967·79·91·2003년생", "본명년",
        [[e_("🐑"), k_(" 날삼재 + "), r_("본인의 해(본명년)")],
         [e_("🧹"), k_(" 묵은 일 "), r_("정리하기 좋은 해")],
         [e_("💪"), k_(" 건강·컨디션 "), r_("꼭 챙기기")]])

# patch header label used by char_scene
R.LABEL = LABEL

LINES = [
 ("이천이십칠 년, 삼재 띠는 누구일까요?", "2027년, 삼재 띠는 누구일까요?"),
 ("내 띠도 있는지, 끝까지 보세요.", "내 띠도 있는지 끝까지 보세요"),
 ("삼재는 십이 년마다 찾아오는, 삼 년의 고비예요.", "삼재는 12년마다 오는 3년의 고비"),
 ("들삼재, 눌삼재, 날삼재 순서로 지나가요.", "들삼재 → 눌삼재 → 날삼재"),
 ("이천이십칠 년은 돼지띠, 토끼띠, 양띠의 날삼재, 마지막 해예요.", "2027년은 돼지·토끼·양띠 날삼재"),
 ("첫 번째, 돼지띠.", "첫 번째, 돼지띠!"),
 ("드디어 삼재가 끝나는 해예요.", "드디어 삼재가 끝나는 해예요"),
 ("인연운은 좋지만, 보증이나 큰돈 거래는 신중하게 하세요.", "보증·큰돈 거래는 신중하게"),
 ("두 번째, 토끼띠.", "두 번째, 토끼띠!"),
 ("귀인 소개로 부수입이 생길 수 있어요.", "귀인 소개로 부수입이 생길 수 있어요"),
 ("다만 큰 투자는 천천히 하세요.", "다만 큰 투자는 천천히"),
 ("세 번째, 양띠.", "세 번째, 양띠!"),
 ("날삼재에 본인의 해까지 겹쳐요.", "날삼재에 본인의 해까지 겹쳐요"),
 ("묵은 일은 정리하고, 건강을 꼭 챙기세요.", "묵은 일 정리, 건강 꼭 챙기기"),
 ("그리고 이천이십팔 년엔 호랑이띠, 말띠, 개띠가 들삼재로 들어가요.", "2028년엔 호랑이·말·개띠 들삼재"),
 ("내 띠 있었나요? 댓글로 알려주세요.", "내 띠 있었나요? 댓글로 알려주세요"),
 ("삼재는 겁낼 게 아니라, 미리 대비하라는 신호예요.", "삼재는 미리 대비하라는 신호예요"),
]
SCENES = [(scene1, 2), (scene2, 3), (scene3, 3), (scene4, 3), (scene5, 3), (scene6, 3)]

if __name__ == "__main__":
    BASE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(BASE, "frames"); os.makedirs(OUT, exist_ok=True)
    lens_path = sys.argv[1] if len(sys.argv) > 1 else None
    lens = json.load(open(lens_path))["lens"] if lens_path else [2.5] * len(LINES)
    LEAD, GAP, SCENE_GAP, TAIL = 0.3, 0.2, 0.45, 1.6
    t = LEAD; starts = []; lst = []; srt = []; i = 0; clock = 0.0
    def ts(x):
        return f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(round((x%1)*1000))%1000:03d}"
    for si, (fn, n) in enumerate(SCENES):
        base = fn(); base.convert("RGB").save(os.path.join(OUT, f"card{si+1}.png"))
        for k in range(n):
            last_in = k == n - 1; last = last_in and si == len(SCENES) - 1
            step = lens[i] + (TAIL if last else SCENE_GAP if last_in else GAP)
            dur = step + (LEAD if i == 0 else 0)
            starts.append(t); t += step
            im = base.copy(); sub_bar(im, LINES[i][1]); name = f"f{i:02d}.png"; im.convert("RGB").save(os.path.join(OUT, name))
            lst.append((name, dur)); srt.append(f"{i+1}\n{ts(clock)} --> {ts(clock+dur)}\n{LINES[i][1]}\n"); clock += dur; i += 1
    with open(os.path.join(OUT, "list.txt"), "w") as f:
        for name, dur in lst: f.write(f"file '{name}'\nduration {dur}\n")
        f.write(f"file '{lst[-1][0]}'\n")
    open(os.path.join(BASE, "ep4.srt"), "w").write("\n".join(srt))
    json.dump({"starts": starts, "total": t}, open(os.path.join(BASE, "starts.json"), "w"))
    print("total", round(t, 1))
