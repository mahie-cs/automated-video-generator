import math, base64, html, sys, os
W, H, FPS, DUR = 1080, 1920, 30, 10.0
LOGO = base64.b64encode(open("/home/claude/pub/Momentum/app/src/main/res/drawable-nodpi/ic_launcher.png", "rb").read()).decode()

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def e_out(x): return 1 - (1 - x) ** 3
def e_io(x): return 3 * x * x - 2 * x ** 3
def e_back(x, s=1.7):
    x -= 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2
def lerp(a, b, x): return a + (b - a) * x
def esc(s): return html.escape(s, quote=False)

def _c(c):
    if isinstance(c, str) and c.startswith("#") and len(c) == 9:
        return c[:7], int(c[7:9], 16) / 255
    return c, 1.0

def rr(x, y, w, h, r, fill, stroke=None, sw=1, op=1, extra=""):
    f, fa = _c(fill)
    st = ""
    if stroke:
        sc, sa = _c(stroke)
        st = f' stroke="{sc}" stroke-opacity="{sa:.3f}" stroke-width="{sw}"'
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{f}" fill-opacity="{fa:.3f}"{st} opacity="{op:.3f}" {extra}/>'
def circ(x, y, r, fill, op=1, stroke=None, sw=1):
    f, fa = _c(fill)
    st = ""
    if stroke:
        sc, sa = _c(stroke)
        st = f' stroke="{sc}" stroke-opacity="{sa:.3f}" stroke-width="{sw}"'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}" fill-opacity="{fa:.3f}" opacity="{op:.3f}"{st}/>'
def txt(x, y, s, size, fill, w=400, anchor="start", op=1, ls=0):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="Inter" font-size="{size}" font-weight="{w}" fill="{fill}" '
            f'text-anchor="{anchor}" opacity="{op:.3f}" letter-spacing="{ls}">{esc(s)}</text>')
def line(x1, y1, x2, y2, stroke, sw, cap="round", op=1):
    c, ca = _c(stroke)
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-opacity="{ca:.3f}" stroke-width="{sw}" stroke-linecap="{cap}" opacity="{op:.3f}"/>'

# ------------------------------------------------------------------ phone UI (360 x 740 space)
INK, MUT, BLUE, GREEN, PURPLE = "#1d1d1f", "#6e6e73", "#0071e3", "#248a3d", "#af52de"

def pill(x, y, w, h, label, color, size=11, op=1):
    return rr(x, y, w, h, h / 2, color, op=.14 * op) + txt(x + w / 2, y + h / 2 + size * .36, label, size, color, 600, "middle", op)

def ui_header(title, sub):
    s = txt(20, 70, title, 28, INK, 700, ls=-.8) + txt(20, 90, sub, 11, MUT)
    s += circ(322, 54, 19, "#fff", stroke="#e6e6ea") + circ(322, 54, 5, "none", stroke=INK, sw=1.6)
    for a in range(8):
        r = math.radians(a * 45)
        s += line(322 + 8 * math.cos(r), 54 + 8 * math.sin(r), 322 + 11 * math.cos(r), 54 + 11 * math.sin(r), INK, 1.5)
    return s

def rail_icon(i, cx, cy, col):
    if i == 0:
        return (f'<polygon points="{cx-12},{cy-3} {cx},{cy-9} {cx+12},{cy-3} {cx},{cy+3}" fill="{col}"/>'
                f'<polygon points="{cx-7},{cy+1} {cx},{cy+5} {cx+7},{cy+1} {cx+7},{cy+7} {cx},{cy+10} {cx-7},{cy+7}" fill="{col}"/>')
    if i == 1:
        return rr(cx - 8, cy - 10, 16, 20, 3, col) + line(cx - 4, cy - 2, cx + 4, cy - 2, "#fff", 1.6) + line(cx - 4, cy + 3, cx + 4, cy + 3, "#fff", 1.6)
    if i == 2:
        return rr(cx - 10, cy - 9, 20, 19, 3, col) + rr(cx - 6, cy - 1, 6, 6, 1, "#fff")
    return circ(cx, cy, 10, "none", stroke=col, sw=2) + line(cx, cy, cx, cy - 6, col, 2) + line(cx, cy, cx + 5, cy + 3, col, 2)

def ui_rail(sel_y):
    s = rr(10, 104, 62, 232, 31, "#fff", stroke="#00000012")
    s += rr(14, sel_y - 24, 54, 48, 24, "#e6e6ea")
    for i, cy in enumerate((136, 192, 248, 304)):
        s += rail_icon(i, 41, cy, INK if abs(cy - sel_y) < 26 else MUT)
    return s

def ui_nav():
    s = rr(14, 664, 332, 58, 29, "#ffffff", stroke="#00000010", op=.97)
    s += rr(20, 670, 104, 46, 23, "#e6e6ea")
    s += f'<polygon points="72,682 60,692 64,692 64,702 70,702 70,696 74,696 74,702 80,702 80,692 84,692" fill="{INK}"/>'
    s += txt(72, 712, "Home", 9, INK, 600, "middle")
    s += f'<polygon points="176,684 184,684 184,692 188,692 180,700 172,692 176,692" fill="{MUT}"/>' + rr(171, 702, 18, 2.5, 1, MUT)
    s += txt(180, 714, "Updates", 9, MUT, 600, "middle")
    s += circ(288, 692, 9, MUT) + rr(287, 691, 2, 6, 1, "#fff") + circ(288, 687.5, 1.2, "#fff")
    s += txt(288, 714, "About", 9, MUT, 600, "middle")
    return s

def card_front(x, y, w, h, lines, pillw, label, color=BLUE, op=1):
    s = rr(x, y, w, h, 20, "#fff", stroke="#0000001a", op=op)
    for i, l in enumerate(lines):
        s += txt(x + 16, y + 34 + i * 20, l, 16, INK, 650, op=op, ls=-.3)
    s += pill(x + 16, y + h - 38, pillw, 24, label, color, 11, op)
    return s

def ui_home(t):
    s = circ(92, 131, 5, BLUE) + txt(104, 136, "Upcoming Exams", 15, INK, 650, ls=-.3) + txt(350, 136, "2", 12, MUT, 600, "end")
    ang = math.pi * e_io(seg(t, 3.7, 4.4))
    sx = max(abs(math.cos(ang)), .001)
    cx, cy, cw, ch = 84, 148, 266, 118
    if ang < math.pi / 2:
        inner = card_front(cx, cy, cw, ch, ["Math In-Course", "Exam - 3"], 88, "1 Nov 2026")
    else:
        inner = rr(cx, cy, cw, ch, 20, "#fff", stroke="#0000001a")
        inner += txt(cx + 16, cy + 26, "Math In-Course Exam - 3", 13, INK, 650)
        inner += txt(cx + 16, cy + 46, "Covers Calculus, chapters 4 to 6.", 11, MUT) + txt(cx + 16, cy + 61, "Bring a calculator.", 11, MUT)
        inner += rr(cx + 16, cy + 76, 112, 26, 13, "#00000012")
        inner += rr(cx + 24, cy + 83, 11, 11, 2, "none", stroke=INK, sw=1.4) + line(cx + 24, cy + 87, cx + 35, cy + 87, INK, 1.4)
        inner += txt(cx + 41, cy + 94, "Add to calendar", 10.5, INK, 650)
        inner += rr(cx + 136, cy + 76, 78, 26, 13, "#00000012") + txt(cx + 175, cy + 94, "Show more", 10.5, INK, 650, "middle")
    s += f'<g transform="translate({cx + cw / 2},{cy + ch / 2}) scale({sx:.4f},1) translate({-(cx + cw / 2)},{-(cy + ch / 2)})">{inner}</g>'
    rp = seg(t, 4.65, 5.05)
    if 0 < rp < 1 and ang >= math.pi * .98:
        s += circ(cx + 80, cy + 89, 6 + 34 * e_out(rp), BLUE, op=.35 * (1 - rp))
    s += card_front(84, 280, 266, 118, ["CSE Assesment", "(Quiz) - 2"], 84, "Postponed")
    s += circ(92, 427, 5, GREEN) + txt(104, 432, "Ongoing Exams", 15, INK, 650, ls=-.3) + txt(84, 456, "No ongoing exams.", 12, MUT)
    s += circ(92, 491, 5, "#8e8e93") + txt(104, 496, "Past Exams", 15, INK, 650, ls=-.3) + txt(350, 496, "13", 12, MUT, 600, "end")
    s += rr(84, 510, 266, 120, 20, "#fff", stroke="#0000001a", op=.8)
    ta = e_back(seg(t, 4.95, 5.3)) * (1 - seg(t, 5.45, 5.6))
    if ta > .01:
        o = clamp(ta)
        yy = lerp(700, 604, o)
        s += rr(40, yy, 280, 46, 23, "#1d1d1f", op=o)
        s += circ(66, yy + 23, 12, "#30d158", op=o) + f'<polyline points="60,{yy+23:.1f} 65,{yy+28:.1f} 73,{yy+18:.1f}" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" opacity="{o:.2f}"/>'
        s += txt(88, yy + 28, "Added to your calendar", 13.5, "#fff", 650, op=o)
    return s

def week_rows(y0, op):
    s = rr(84, y0, 266, 330, 22, "#fff", stroke="#00000012", op=op)
    rows = [("Sun", [("Discrete Mathematics", "9:00-9:50", "Class"), ("Computer Fundamentals", "10:40-12:20", "Lab")]),
            ("Mon", [("Chemistry", "9:00-11:30", "Lab"), ("Computer Fundamentals", "11:30-12:20", "Class")]),
            ("Tue", [("Discrete Mathematics", "9:00-9:50", "Class"), ("Social Science", "9:50-11:30", "Class")])]
    y = y0
    for d, (day, items) in enumerate(rows):
        h = 110
        if day == "Mon":
            s += rr(85, y + 1, 264, h - 1, 0, BLUE, op=.07 * op)
        if d: s += line(84, y, 350, y, "#0000001a", 1, "butt", op)
        s += txt(98, y + 26, day, 13, BLUE if day == "Mon" else INK, 700, op=op)
        for i, (n, tm, k) in enumerate(items):
            yy = y + 24 + i * 44
            s += txt(138, yy, n, 12.5, INK, 650, op=op) + txt(138, yy + 16, tm, 10, MUT, 400, op=op)
            c = PURPLE if k == "Lab" else GREEN
            s += pill(138 + (len(tm) * 5.1 + 10), yy + 5, 34 if k == "Lab" else 40, 14, k, c, 8.5, op)
        y += h
    return s

def ui_schedule(t):
    k = e_io(seg(t, 6.9, 7.25))
    s = rr(84, 108, 266, 38, 19, "#e4e4e8")
    s += rr(87 + 130 * k, 111, 130, 32, 16, "#fff")
    s += txt(152, 132, "Today", 13, INK if k < .5 else MUT, 650, "middle") + txt(284, 132, "Whole week", 13, INK if k >= .5 else MUT, 650, "middle")
    a = 1 - k
    if a > .01:
        s += txt(88, 190, "Monday", 24, INK, 700, op=a, ls=-.6) + txt(88, 208, "14 Dec 2026", 12, MUT, op=a)
        s += rr(84, 224, 266, 156, 22, "#fff", stroke="#00000012", op=a)
        s += txt(100, 262, "Chemistry", 17, INK, 650, op=a, ls=-.3) + txt(100, 284, "9:00 – 11:30 AM", 11.5, MUT, op=a) + pill(190, 272, 38, 17, "Lab", PURPLE, 10, a)
        s += line(84, 302, 350, 302, "#0000001a", 1, "butt", a)
        s += rr(85, 303, 264, 76, 0, GREEN, op=.07 * a)
        s += txt(100, 336, "Computer Fundamentals", 17, INK, 650, op=a, ls=-.3) + txt(100, 358, "11:30 AM – 12:20 PM", 11.5, MUT, op=a)
        s += pill(214, 346, 44, 17, "Class", GREEN, 10, a) + pill(298, 346, 40, 17, "Now", GREEN, 10, a)
    if k > .01:
        s += week_rows(160, k)
    return s

def ui_notification(t):
    p = e_back(seg(t, 7.75, 8.3)) * (1 - seg(t, 9.15, 9.4))
    if p < .01: return ""
    y = lerp(-110, 22, clamp(p, 0, 1.08))
    s = rr(14, y + 6, 332, 88, 24, "#000", op=.12)
    s += rr(12, y, 336, 88, 24, "#ffffff", stroke="#00000014", op=.98)
    s += f'<clipPath id="lg"><rect x="26" y="{y+16:.1f}" width="40" height="40" rx="10"/></clipPath><image href="data:image/png;base64,{LOGO}" x="26" y="{y+16:.1f}" width="40" height="40" clip-path="url(#lg)"/>'
    s += txt(78, y + 34, "Schedule changed", 15, INK, 700) + txt(334, y + 34, "now", 11, MUT, 400, "end")
    s += txt(78, y + 54, "The class schedule was updated", 12, MUT) + txt(78, y + 71, "(Mon, Wed).", 12, MUT)
    return s

def phone(t):
    slide = 1 - e_back(seg(t, .9, 1.7))
    px = 520 + 700 * slide
    py = 548 + 12 * math.sin(t * 1.6)
    sc = 500 / 360
    pulse = 1 + .018 * math.sin(seg(t, 9.0, 9.8) * math.pi)
    home_a = 1 - seg(t, 5.6, 5.95)
    sched_a = seg(t, 5.6, 5.95)
    rail_y = lerp(136, 304, e_io(seg(t, 5.6, 6.1)))
    inner = rr(0, 0, 360, 740, 0, "#f5f5f7")
    inner += ui_header("Momentum", "Department of CSE · SIMT Engineering College")
    inner += ui_rail(rail_y)
    if home_a > .01: inner += f'<g opacity="{home_a:.3f}">{ui_home(t)}</g>'
    if sched_a > .01: inner += f'<g opacity="{sched_a:.3f}">{ui_schedule(t)}</g>'
    inner += ui_nav() + ui_notification(t)
    inner += txt(28, 28, "9:41", 12, INK, 650) + rr(150, 10, 60, 18, 9, "#0b0b10")
    body = rr(-16, -16, 392, 772, 52, "#0b0b10", stroke="#3a3a46", sw=3)
    shadow = rr(-6, 14, 392, 772, 52, "#000", op=.35)
    return (f'<g transform="translate({px:.1f},{py:.1f}) translate(180,370) scale({pulse:.4f}) translate(-180,-370) scale({sc:.4f})">'
            f'{shadow}{body}<clipPath id="scr"><rect x="0" y="0" width="360" height="740" rx="38"/></clipPath>'
            f'<g clip-path="url(#scr)">{inner}</g></g>')

# ------------------------------------------------------------------ the guy
SKIN, SKIN_D, HOOD, HOOD_D = "#e2a672", "#c98a5b", "#2d6cdf", "#2458b8"

def ik(sx, sy, tx, ty, l1=165, l2=150, flip=1):
    dx, dy = tx - sx, ty - sy
    d = clamp(math.hypot(dx, dy), 20, (l1 + l2) * .985)
    ang = math.atan2(dy, dx)
    a = math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1))
    ex, ey = sx + l1 * math.cos(ang + flip * a), sy + l1 * math.sin(ang + flip * a)
    hx, hy = sx + d * math.cos(ang), sy + d * math.sin(ang)
    return (ex, ey), (hx, hy)

KEYS = [(0.0, (430, 215)), (1.4, (505, 330)), (3.5, (500, 300)), (4.5, (505, 255)), (5.6, (500, 330)),
        (6.8, (505, 300)), (7.6, (470, 140)), (9.0, (430, 215)), (10.1, (430, 215))]

def hand_target(t):
    x, y = KEYS[0][1]
    for i in range(len(KEYS) - 1):
        t0, p0 = KEYS[i]; t1, p1 = KEYS[i + 1]
        if t0 <= t < t1 or i == len(KEYS) - 2:
            b = e_io(seg(t, t1 - .55, t1))
            x, y = lerp(p0[0], p1[0], b), lerp(p0[1], p1[1], b)
            break
    if (t < 1.4) or (t >= 9.0):
        x += 32 * math.sin(t * 9.5); y += 6 * math.sin(t * 4)
    else:
        y += 7 * math.sin(t * 3.1); x += 3 * math.sin(t * 2.3)
    j = max(0, 1 - abs(t - 4.65) / .14)
    return x + 14 * j, y + 10 * j

def guy(t):
    bob = 4 * math.sin(t * 2.2)
    tilt = 2.2 * math.sin(t * 1.3)
    talk = seg(t, .35, .6) * (1 - seg(t, 9.55, 9.8))
    m = abs(math.sin(t * 13 + 1.6 * math.sin(t * 3.1))) * (.55 + .45 * math.sin(t * 5.3) ** 2) * talk
    enter = 1 - e_back(seg(t, 0.05, .9))
    ox, oy = 40 - 420 * enter, 1020
    g = f'<g transform="translate({ox:.1f},{oy:.1f})">'
    g += f'<path d="M-10 900 L-10 570 Q-10 470 110 448 L330 448 Q450 470 450 570 L450 900 Z" fill="{HOOD}"/>'
    g += rr(130, 700, 180, 120, 26, HOOD_D, op=.55)
    g += f'<ellipse cx="220" cy="452" rx="92" ry="30" fill="{HOOD_D}"/>'
    sw = 6 * math.sin(t * 2.2)
    g += f'<polyline points="70,520 {52+sw*.4:.1f},640 {66+sw:.1f},735" fill="none" stroke="{HOOD}" stroke-width="74" stroke-linecap="round" stroke-linejoin="round"/>'
    g += circ(66 + sw, 750, 33, SKIN)
    g += f'<g transform="translate(0,{bob:.1f}) rotate({tilt:.2f} 220 380)">'
    g += rr(184, 340, 72, 120, 20, SKIN_D)
    g += circ(128, 262, 19, SKIN) + circ(312, 262, 19, SKIN)
    g += f'<ellipse cx="220" cy="250" rx="92" ry="108" fill="{SKIN}"/>'
    g += '<path d="M126 240 Q112 108 222 104 Q336 104 314 240 Q304 176 252 162 Q196 148 156 178 Q132 196 126 240 Z" fill="#1b1410"/>'
    g += '<path d="M150 150 Q190 92 262 112 Q300 124 306 168 Q250 130 150 150 Z" fill="#1b1410"/>'
    g += rr(146, 230, 66, 44, 17, "#0d0d12") + rr(228, 230, 66, 44, 17, "#0d0d12")
    g += line(212, 246, 228, 246, "#0d0d12", 6) + line(146, 242, 128, 238, "#0d0d12", 5) + line(294, 242, 312, 238, "#0d0d12", 5)
    g_in = seg(t, .9, 1.35) if t < 5 else seg(t, 9.25, 9.7)
    if 0 < g_in < 1:
        gx = lerp(130, 300, g_in)
        g += '<clipPath id="gl"><rect x="146" y="230" width="66" height="44" rx="17"/><rect x="228" y="230" width="66" height="44" rx="17"/></clipPath>'
        g += f'<g clip-path="url(#gl)"><polygon points="{gx:.1f},226 {gx+16:.1f},226 {gx-10:.1f},278 {gx-26:.1f},278" fill="#fff" opacity=".55"/></g>'
    g += rr(156, 238, 20, 5, 2.5, "#fff", op=.18) + rr(238, 238, 20, 5, 2.5, "#fff", op=.18)
    g += f'<path d="M219 276 Q211 300 224 304 Q231 305 235 299" fill="none" stroke="{SKIN_D}" stroke-width="5" stroke-linecap="round"/>'
    g += circ(168, 316, 16, "#ff8a7a", .18) + circ(272, 316, 16, "#ff8a7a", .18)
    if m < .06:
        g += '<path d="M198 332 Q220 348 242 332" fill="none" stroke="#6b3324" stroke-width="5" stroke-linecap="round"/>'
    else:
        ry = 4 + 15 * m
        g += (f'<clipPath id="mo"><ellipse cx="220" cy="336" rx="23" ry="{ry:.1f}"/></clipPath>'
              f'<ellipse cx="220" cy="336" rx="23" ry="{ry:.1f}" fill="#4a1a1a"/>'
              f'<g clip-path="url(#mo)"><rect x="196" y="{336-ry:.1f}" width="48" height="6" fill="#fff"/>'
              f'<ellipse cx="220" cy="{336+ry*.8:.1f}" rx="13" ry="{ry*.55:.1f}" fill="#d9626b"/></g>')
    g += "</g>"
    g += line(200, 470, 196, 560, "#e9eefc", 4) + line(240, 470, 244, 560, "#e9eefc", 4) + circ(196, 566, 6, "#e9eefc") + circ(244, 566, 6, "#e9eefc")
    S = (355, 505)
    T = hand_target(t)
    (ex, ey), (hx, hy) = ik(S[0], S[1], T[0], T[1], flip=1)
    g += f'<polyline points="{S[0]},{S[1]} {ex:.1f},{ey:.1f} {hx:.1f},{hy:.1f}" fill="none" stroke="{HOOD}" stroke-width="70" stroke-linecap="round" stroke-linejoin="round"/>'
    fx, fy = hx - ex, hy - ey
    fl = math.hypot(fx, fy) or 1
    ux, uy = fx / fl, fy / fl
    waving = (t < 1.4) or (t >= 9.0)
    g += circ(hx + ux * 14, hy + uy * 14, 31, SKIN)
    if not waving:
        g += line(hx + ux * 22, hy + uy * 22, hx + ux * 62, hy + uy * 62, SKIN, 20)
    g += "</g>"
    return g

# ------------------------------------------------------------------ captions + background
CAPS = [
    (0.15, 1.4, ["Meet Momentum."], "Your department calendar, in your pocket."),
    (1.4, 3.6, ["Every exam, assignment", "and event. One place."], "Upcoming, ongoing and past."),
    (3.6, 5.6, ["Add any date to your", "calendar in one tap."], "Details come along with it."),
    (5.6, 7.6, ["Your class schedule,", "today or all week."], "Classes and labs, clearly marked."),
    (7.6, 9.0, ["Know the moment", "anything changes."], "Notifications, even in the background."),
]

def caption(t):
    s = ""
    for a, b, lines, sub in CAPS:
        o = seg(t, a, a + .35) * (1 - seg(t, b - .3, b))
        if o <= .01: continue
        dy = 34 * (1 - e_out(seg(t, a, a + .45))) - 24 * seg(t, b - .3, b)
        for i, l in enumerate(lines):
            s += txt(540, 280 + dy + i * 88, l, 76, "#ffffff", 750, "middle", o, ls=-2.2)
        s += txt(540, 280 + dy + len(lines) * 88 - 2, sub, 36, "#9db4ff", 500, "middle", o)
    o = seg(t, 9.0, 9.5)
    if o > .01:
        dy = 40 * (1 - e_out(o))
        s += (f'<clipPath id="fl"><rect x="450" y="{105+dy:.1f}" width="180" height="180" rx="42"/></clipPath>'
              f'<image href="data:image/png;base64,{LOGO}" x="450" y="{105+dy:.1f}" width="180" height="180" clip-path="url(#fl)" opacity="{o:.3f}"/>')
        s += txt(540, 395 + dy, "Momentum", 108, "#fff", 800, "middle", o, ls=-4)
        s += txt(540, 452 + dy, "Now on Android. Get it on GitHub Releases.", 34, "#9db4ff", 500, "middle", o)
    return s

def brand(t):
    o = (1 - seg(t, 8.8, 9.2)) * seg(t, 0, .4)
    return (f'<clipPath id="bl"><rect x="60" y="86" width="72" height="72" rx="18"/></clipPath>'
            f'<image href="data:image/png;base64,{LOGO}" x="60" y="86" width="72" height="72" clip-path="url(#bl)" opacity="{o:.3f}"/>'
            + txt(150, 136, "Momentum", 46, "#fff", 750, op=o, ls=-1.2))

def background(t):
    s = ('<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#090912"/><stop offset="1" stop-color="#16163a"/></linearGradient>'
         '<radialGradient id="g1"><stop offset="0" stop-color="#2997ff" stop-opacity=".38"/><stop offset="1" stop-color="#2997ff" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="g2"><stop offset="0" stop-color="#af52de" stop-opacity=".30"/><stop offset="1" stop-color="#af52de" stop-opacity="0"/></radialGradient></defs>')
    s += f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
    s += f'<circle cx="{220+60*math.sin(t*.7):.1f}" cy="{420+40*math.cos(t*.6):.1f}" r="640" fill="url(#g1)"/>'
    s += f'<circle cx="{880+50*math.cos(t*.5):.1f}" cy="{1500+60*math.sin(t*.8):.1f}" r="760" fill="url(#g2)"/>'
    for i in range(14):
        x = (i * 173 + 40) % W
        y = (H - ((t * (30 + i * 6) + i * 211) % (H + 100)))
        s += circ(x, y, 2 + (i % 3), "#fff", .10 + .05 * (i % 3))
    return s

def frame(n):
    t = n / FPS
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + background(t) + brand(t) + caption(t) + phone(t) + guy(t) + "</svg>")

if __name__ == "__main__":
    import cairosvg
    out = sys.argv[1]
    for n in map(int, sys.argv[2:]):
        cairosvg.svg2png(bytestring=frame(n).encode(), write_to=f"{out}/f{n:04d}.png", output_width=W, output_height=H)
