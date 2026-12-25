"""
Momentum reel v4  -  20 s vertical (1080x1920) promo video, 60 fps, with 15s main scenes and 5s end pause.

What it does
  * 15 seconds of animated scenes with 3s per transition/scene, followed by a 5-second static hold/pause at the end.
  * Your four screenshots are shown inside the phone with smooth screen slides and tap ripples.
  * Uses your background music track (viacheslavstarostin-background-music-630835.mp3) looped to 20 seconds.
  * Pipes frames straight into ffmpeg.

Run:      python generate_reel_v4.py
"""
import argparse, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import imageio_ffmpeg

W, H, FPS, DUR = 1080, 1920, 60, 20.0
OUT_VIDEO, OUT_AUDIO = "momentum_reel_v4.mp4", "viacheslavstarostin-background-music-630835.mp3"

# ------------------------------------------------------------------------------------------ helpers
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def lerp(a, b, x): return a + (b - a) * x
def ease_out(x): return 1 - (1 - x) ** 3
def smooth(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)
def ease_back(x, s=1.55):
    x = clamp(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2

# ------------------------------------------------------------------------------------------ fonts
FONT_DIRS = ["fonts", "C:/Windows/Fonts", "/System/Library/Fonts/Supplemental", "/Library/Fonts",
             "/usr/share/fonts/truetype/google-fonts", "/usr/share/fonts/truetype/google-fonts/ofl/crimsontext",
             "/usr/share/fonts/truetype/dejavu"]
TITLE_FILES = ["Poppins-Bold.ttf", "segoeuib.ttf", "Arial Bold.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
ACCENT_FILES = ["CrimsonText-BoldItalic.ttf", "georgiaz.ttf", "Georgia Bold Italic.ttf", "timesbi.ttf", "DejaVuSerif-BoldItalic.ttf"]
BODY_FILES = ["Poppins-Regular.ttf", "segoeui.ttf", "Arial.ttf", "arial.ttf", "DejaVuSans.ttf"]
_font_cache = {}

def find_font(files):
    for f in files:
        for d in FONT_DIRS:
            p = os.path.join(d, f)
            if os.path.exists(p):
                return p
    return None

def font(kind, size):
    key = (kind, int(size))
    if key not in _font_cache:
        path = find_font({"title": TITLE_FILES, "accent": ACCENT_FILES, "body": BODY_FILES}[kind])
        try:
            _font_cache[key] = ImageFont.truetype(path, int(size)) if path else ImageFont.load_default()
        except Exception:
            _font_cache[key] = ImageFont.load_default()
    return _font_cache[key]

# ------------------------------------------------------------------------------------------ assets
SHOT_NAMES = ["1000752763.jpg", "1000752764.jpg", "1000752765.jpg", "1000752766.jpg"]
IMG_DIRS = ["referene-images", "reference-images", "."]

SC = 1.4
SW, SH = round(360 * SC), round(820 * SC)
M = round(16 * SC)
CASE_W, CASE_H = SW + 2 * M, SH + 2 * M
PAD = 110

def load_shots():
    shots = []
    for name in SHOT_NAMES:
        img = None
        for d in IMG_DIRS:
            p = os.path.join(d, name)
            if os.path.exists(p):
                img = Image.open(p).convert("RGB")
                break
        if img is None:
            img = Image.new("RGB", (1080, 2460), (245, 245, 247))
            ImageDraw.Draw(img).text((60, 60), "missing " + name, fill=(0, 0, 0), font=font("body", 48))
        s = max(SW / img.width, SH / img.height)
        img = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
        l, t = (img.width - SW) // 2, 0
        shots.append(img.crop((l, t, l + SW, t + SH)))
    return shots

def aa_round(size, box, radius, fill, ss=3):
    w, h = size
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([v * ss for v in box], radius * ss, fill=fill)
    return im.resize((w, h), Image.LANCZOS)

def build_phone_parts():
    outer = aa_round((CASE_W, CASE_H), (0, 0, CASE_W - 1, CASE_H - 1), round(58 * SC), (217, 217, 226, 255))
    bezel = aa_round((CASE_W, CASE_H), (4, 4, CASE_W - 5, CASE_H - 5), round(54 * SC), (11, 11, 16, 255))
    casing = Image.alpha_composite(outer, bezel)
    mask = aa_round((SW, SH), (0, 0, SW - 1, SH - 1), round(40 * SC), (255, 255, 255, 255)).split()[3]
    pill = Image.new("RGBA", (CASE_W, CASE_H), (0, 0, 0, 0))
    pw, ph = round(64 * SC), round(19 * SC)
    pill.alpha_composite(aa_round((pw, ph), (0, 0, pw - 1, ph - 1), ph // 2, (11, 11, 16, 255)), ((CASE_W - pw) // 2, M + round(9 * SC)))
    shadow = Image.new("RGBA", (CASE_W + 2 * PAD, CASE_H + 2 * PAD), (0, 0, 0, 0))
    shadow.paste(Image.new("RGBA", casing.size, (45, 58, 140, 120)), (PAD, PAD + 38), casing.split()[3])
    shadow = shadow.filter(ImageFilter.GaussianBlur(36))
    return casing, mask, pill, shadow

def build_banner():
    bw, bh, pad = round(336 * SC), round(92 * SC), 34
    im = Image.new("RGBA", (bw + 2 * pad, bh + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.paste(Image.new("RGBA", (bw, bh), (20, 24, 60, 90)), (pad, pad + 12), aa_round((bw, bh), (0, 0, bw - 1, bh - 1), round(26 * SC), (255, 255, 255, 255)).split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(aa_round((bw, bh), (0, 0, bw - 1, bh - 1), round(26 * SC), (255, 255, 255, 250)), (pad, pad))
    isz = round(42 * SC)
    icon = None
    for d in IMG_DIRS:
        for n in ("logo.png", "ic_launcher.png", "logo.jpg"):
            p = os.path.join(d, n)
            if icon is None and os.path.exists(p):
                icon = Image.open(p).convert("RGBA").resize((isz, isz), Image.LANCZOS)
    if icon is None:
        icon = aa_round((isz, isz), (0, 0, isz - 1, isz - 1), isz // 4, (66, 86, 240, 255))
        ImageDraw.Draw(icon).text((isz // 2, isz // 2), "M", fill="white", font=font("title", round(isz * .62)), anchor="mm")
    else:
        icon.putalpha(aa_round((isz, isz), (0, 0, isz - 1, isz - 1), isz // 4, 255).split()[3])
    ix, iy = pad + round(14 * SC), pad + round(16 * SC)
    im.alpha_composite(icon, (ix, iy))
    d = ImageDraw.Draw(im)
    tx = ix + isz + round(12 * SC)
    d.text((tx, pad + round(33 * SC)), "Schedule changed", font=font("title", round(15.5 * SC)), fill=(29, 29, 31, 255), anchor="ls")
    d.text((pad + bw - round(14 * SC), pad + round(33 * SC)), "now", font=font("body", round(11 * SC)), fill=(110, 110, 115, 255), anchor="rs")
    d.text((tx, pad + round(54 * SC)), "The class schedule was updated", font=font("body", round(12 * SC)), fill=(90, 90, 98, 255), anchor="ls")
    d.text((tx, pad + round(71 * SC)), "(Mon, Wed).", font=font("body", round(12 * SC)), fill=(90, 90, 98, 255), anchor="ls")
    return im, pad

SHOTS = load_shots()
CASING, SCREEN_MASK, PILL, SHADOW = build_phone_parts()
BANNER, BANNER_PAD = build_banner()

# ------------------------------------------------------------------------------------------ story (15s scenes + 5s hold)
BOUNDS = [0, 3, 6, 9, 12, 15]
SCREEN_OF_SCENE = [0, 1, 2, 2, 3]
TAPS = [(2.2, 47.7, 366.7), (5.2, 281.7, 151.3), (11.0, 287.0, 784.0)]
NOTIF_IN, NOTIF_OUT = (10.2, 10.9), (11.5, 11.8)

SCENES = [
    dict(a=0, b=3, pos="top", lines=[("Every *exam*, *assignment*", 84), ("and *event*. One place.", 84)], sub="Meet Momentum, your department calendar."),
    dict(a=3, b=6, pos="bottom", lines=[("Your *class schedule,*", 84), ("today at a glance.", 84)], sub="Classes and labs, clearly marked."),
    dict(a=6, b=9, pos="top", lines=[("Or plan the", 84), ("*whole week.*", 96)], sub="Every day, every class, one screen."),
    dict(a=9, b=12, pos="bottom", lines=[("Know the *moment*", 84), ("anything *changes.*", 84)], sub="Notifications, even in the background."),
    dict(a=12, b=15.0, pos="top", lines=[("*Momentum*", 150), ("for Android.", 84)], sub="Get it on GitHub Releases."),
]
INK, ACC, SUBC = (20, 20, 28), (61, 76, 224), (62, 64, 84)

def layout(t):
    t_eff = min(t, 15.0)  # freeze during end pause
    L, prog, sign = 0.0, 1.0, 1
    for i in range(1, 5):
        b = BOUNDS[i]
        if t_eff >= b:
            tgt, prev = i % 2, (i - 1) % 2
            prog = seg(t_eff, b, b + 1.1)
            L = lerp(prev, tgt, smooth(prog))
            sign = 1 if tgt == 1 else -1
    return L, prog, sign

def current_screens(t):
    t_eff = min(t, 15.0)
    cur, nxt, sp = SCREEN_OF_SCENE[0], SCREEN_OF_SCENE[0], 0.0
    for i in range(1, 5):
        b = BOUNDS[i]
        if t_eff >= b:
            cur, nxt = SCREEN_OF_SCENE[i - 1], SCREEN_OF_SCENE[i]
            sp = smooth(seg(t_eff, b + .15, b + 1.1))
            if sp >= 1: cur = nxt
    return cur, nxt, sp

# ------------------------------------------------------------------------------------------ phone
def touch(scr, t, t0, x, y):
    a = seg(t, t0 - .25, t0 - .1) * (1 - seg(t, t0 + .16, t0 + .5))
    if a <= .01: return
    k = ease_out(seg(t, t0 - .5, t0))
    fx, fy = (x + 26 * (1 - k)) * SC, (y + 38 * (1 - k)) * SC
    r = 24 * SC * (1 - .22 * seg(t, t0 - .05, t0 + .02))
    ss, R = 3, int(r * 2.8)
    patch = Image.new("RGBA", (2 * R * ss, 2 * R * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(patch)
    c = R * ss
    d.ellipse([c - r * ss, c - r * ss, c + r * ss, c + r * ss], fill=(30, 30, 45, int(80 * a)), outline=(255, 255, 255, int(255 * a)), width=int(2.6 * ss))
    rp = seg(t, t0, t0 + .5)
    if 0 < rp < 1:
        rr_ = r * (1 + 1.5 * ease_out(rp)) * ss
        d.ellipse([c - rr_, c - rr_, c + rr_, c + rr_], outline=(66, 86, 240, int(150 * (1 - rp))), width=int(3 * ss))
    patch = patch.resize((2 * R, 2 * R), Image.LANCZOS)
    scr.paste(patch, (int(fx - R), int(fy - R)), patch)

def phone_layer(t):
    cur, nxt, sp = current_screens(t)
    scr = SHOTS[cur].copy() if sp <= 0 or cur == nxt else Image.new("RGB", (SW, SH))
    if 0 < sp < 1 and cur != nxt:
        scr.paste(SHOTS[cur], (-int(sp * SW * .3), 0))
        shade = Image.new("RGB", (SW, SH), (0, 0, 0))
        scr = Image.blend(scr, shade, .14 * sp)
        scr.paste(SHOTS[nxt], (int((1 - sp) * SW), 0))
    elif sp >= 1:
        scr = SHOTS[nxt].copy()
    scr = scr.convert("RGBA")
    for t0, x, y in TAPS:
        touch(scr, t, t0, x, y)
    p = ease_back(seg(t, *NOTIF_IN)) * (1 - smooth(seg(t, *NOTIF_OUT)))
    if p > .01:
        bh = BANNER.height
        y = int(lerp(-bh, 14 * SC - BANNER_PAD, clamp(p, 0, 1.1)))
        scr.paste(BANNER, ((SW - BANNER.width) // 2, y), BANNER)
    case = CASING.copy()
    case.paste(scr.convert("RGB"), (M, M), SCREEN_MASK)
    case.alpha_composite(PILL)
    layer = SHADOW.copy()
    layer.alpha_composite(case, (PAD, PAD))
    return layer

# ------------------------------------------------------------------------------------------ background
LW, LH = 216, 384
_YY, _XX = np.mgrid[0:LH, 0:LW]
_PX, _PY = _XX / LW * W, _YY / LH * H
_NOISE = np.random.default_rng(7).integers(-1, 2, size=(H, W, 1), dtype=np.int16)
BLOBS = [
    ((143, 180, 255), 180, 380, 760, 150, 190, .55, 0.0, .78),
    ((214, 176, 255), 930, 640, 700, 120, 210, .43, 1.8, .72),
    ((255, 190, 214), 160, 1450, 760, 160, 170, .47, 3.1, .66),
    ((150, 238, 222), 920, 1620, 700, 130, 150, .60, 4.4, .60),
    ((255, 224, 176), 560, 980, 620, 170, 220, .36, 2.5, .38),
]

def background(t, L):
    base_t = (_PX / W * .35 + _PY / H * .65)[..., None]
    img = (np.array([249, 250, 254], float) * (1 - base_t) + np.array([243, 240, 251], float) * base_t)
    for col, x0, y0, r, ax, ay, sp, ph, st in BLOBS:
        cx = x0 + ax * math.sin(t * sp + ph)
        cy = y0 + ay * math.cos(t * sp * .8 + ph) - 150 * L
        a = (np.exp(-(((_PX - cx) ** 2 + (_PY - cy) ** 2) / r ** 2) * 1.5) * st)[..., None]
        img = img * (1 - a) + np.array(col, float) * a
    low = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").resize((W, H), Image.BICUBIC)
    arr = np.clip(np.asarray(low, dtype=np.int16) + _NOISE, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").convert("RGBA")

# ------------------------------------------------------------------------------------------ text
def rich_line(draw, y, text, size, alpha):
    parts, cur, acc = [], "", False
    for ch in text:
        if ch == "*":
            if cur: parts.append((cur, acc))
            cur, acc = "", not acc
        else:
            cur += ch
    if cur: parts.append((cur, acc))
    sz = size
    def widths(s): return [font("accent" if a else "title", s * (1.14 if a else 1)).getlength(t) for t, a in parts]
    ws = widths(sz)
    while sum(ws) > 940 and sz > 40:
        sz -= 2; ws = widths(sz)
    x = W / 2 - sum(ws) / 2
    for (t, a), w in zip(parts, ws):
        f = font("accent" if a else "title", sz * (1.14 if a else 1))
        draw.text((x, y), t, font=f, fill=(*(ACC if a else INK), int(255 * alpha)), anchor="ls")
        x += w

def text_layer(t):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for sc in SCENES:
        a, b, pos = sc["a"], sc["b"], sc["pos"]
        base = 265 if pos == "top" else 1470
        n = len(sc["lines"])
        ys = [base + i * 104 for i in range(n)] + [base + n * 104 - 22]
        for i, y in enumerate(ys):
            delay = (.4 if a == 0 else .18) + .1 * i
            pin = ease_out(seg(t, a + delay, a + delay + .7))
            pout = smooth(seg(t, b, b + .5)) if b < 15.0 else 0.0  # hold final scene during pause
            alpha = pin * (1 - pout)
            if alpha <= .004: continue
            dy = (-52 if pos == "top" else 52) * (1 - pin) + (-36 if pos == "top" else 36) * pout
            if i < n:
                rich_line(d, y + dy, sc["lines"][i][0], sc["lines"][i][1], alpha)
            else:
                d.text((W / 2, y + dy), sc["sub"], font=font("body", 39), fill=(*SUBC, int(255 * alpha)), anchor="ms")
    return layer

# ------------------------------------------------------------------------------------------ frame
def render_frame(n):
    t = n / FPS
    L, prog, sign = layout(t)
    bg = background(t, L)
    t_eff = min(t, 15.0)
    bump = math.sin(math.pi * prog) if 0 < prog < 1 else 0.0
    rot, dip = 2.3 * bump * sign, 1 - .04 * bump
    layer = phone_layer(t)
    if abs(dip - 1) > 1e-3:
        layer = layer.resize((round(layer.width * dip), round(layer.height * dip)), Image.BICUBIC)
    if abs(rot) > 1e-3:
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    screen_top = lerp(610, 160, smooth(L) if False else L)
    rise = (1 - ease_out(seg(t_eff, 0, 1.5))) * 1100
    cy = screen_top - M + CASE_H / 2 + rise + 7 * math.sin(t * 1.5) + PAD * 0
    bg.paste(layer, (round(W / 2 - layer.width / 2), round(cy - layer.height / 2)), layer)
    bg.alpha_composite(text_layer(t))
    return bg.convert("RGB")

# ------------------------------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true", help="write a few PNG frames to preview_v4/ and stop")
    ap.add_argument("--seconds", type=float, default=DUR, help="render only the first N seconds")
    args = ap.parse_args()

    if args.preview:
        os.makedirs("preview_v4", exist_ok=True)
        for t in (1.0, 3.5, 6.5, 9.5, 13.5, 18.0):
            render_frame(int(t * FPS)).save(f"preview_v4/t{t:04.1f}.png")
        print("Preview frames written to preview_v4/")
        return

    total = int(FPS * min(args.seconds, DUR))
    print(f"Generating {DUR}s v4 video with 15s scenes + 5s end pause...")
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
           "-stream_loop", "-1", "-i", OUT_AUDIO,
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-t", f"{total / FPS:.3f}",
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           "-c:a", "aac", "-b:a", "192k", OUT_VIDEO]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for n in range(total):
            proc.stdin.write(render_frame(n).tobytes())
            if n % (FPS * 2) == 0:
                print(f"  frame {n + 1}/{total}  ({n / FPS:.0f}s)", flush=True)
        proc.stdin.close()
        proc.wait()
    except BrokenPipeError:
        print("ffmpeg stopped early, see the error above.")
        sys.exit(1)
    print("Done:", OUT_VIDEO if proc.returncode == 0 else "ffmpeg failed (exit code %d)" % proc.returncode)

if __name__ == "__main__":
    main()
