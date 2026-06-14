#!/usr/bin/env python3
"""
Blueprint Finance — Graphic Motion Ad
Brand-compliant animated logo ad (1080x1080, 30fps).
Colours, logo and type per BPF Brand Guideline 2024 / Brand Kit.
"""
import os, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# ---------- Brand ----------
OXFORD1 = (0, 8, 36)        # #000824
OXFORD2 = (13, 32, 69)      # #0D2045
VERDIGRIS = (56, 174, 183)  # #38AEB7
VERD_LT = (122, 205, 211)
PLATINUM = (221, 221, 221)  # #DDDDDD
WHITE = (255, 255, 255)

W = H = 1080
FPS = 30
DUR = 11.0
N = int(FPS * DUR)

R = "assets"
OUT = "blueprint_finance_motion_ad"
os.makedirs("frames", exist_ok=True)

# ---------- Assets ----------
icon_src = Image.open(f"{R}/icon.png").convert("RGBA")
word_src = Image.open(f"{R}/wordmark.png").convert("RGBA")

def font(name, size):
    return ImageFont.truetype(f"{R}/{name}.ttf", size)

# ---------- Helpers ----------
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)

def seg(now, start, end):
    """0..1 progress within [start,end] seconds."""
    if now <= start: return 0.0
    if now >= end: return 1.0
    return (now - start) / (end - start)

def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3

def fit(img, target_w):
    w, h = img.size
    s = target_w / w
    return img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)

def paste_alpha(base, img, cx, cy, alpha=1.0):
    if alpha <= 0: return
    if alpha < 1.0:
        a = img.split()[3].point(lambda p: int(p * alpha))
        img = img.copy(); img.putalpha(a)
    x = int(cx - img.width / 2); y = int(cy - img.height / 2)
    base.alpha_composite(img, (x, y))

# ---------- Pre-rendered background gradient ----------
def make_gradient():
    top = np.array(OXFORD1, float); bot = np.array(OXFORD2, float)
    g = np.linspace(0, 1, H)[:, None]
    # add a soft radial lift toward centre for depth
    grad = (top[None, None, :] * (1 - g[:, None]) + bot[None, None, :] * g[:, None])
    grad = np.repeat(grad, W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - W/2)**2 + (yy - H*0.42)**2) / (W*0.75)
    lift = np.clip(1 - d, 0, 1)[:, :, None] * np.array([10, 18, 30])
    grad = np.clip(grad + lift, 0, 255).astype(np.uint8)
    return Image.fromarray(grad, "RGB").convert("RGBA")

BG = make_gradient()

# Glow sprite for the icon (verdigris bloom)
def make_glow(icon):
    base = fit(icon, 720)
    a = base.split()[3]
    glow = Image.new("RGBA", base.size, VERDIGRIS + (0,))
    glow.putalpha(a)
    glow = glow.filter(ImageFilter.GaussianBlur(38))
    return glow

GLOW = make_glow(icon_src)

# Faint blueprint arcs layer (echoing the logo U), drifting outward
def arcs_layer(phase):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = W / 2, H * 0.40
    for i in range(5):
        prog = (phase + i / 5.0) % 1.0
        r = 120 + prog * 620
        a = int(26 * (1 - prog) * (prog * 4 if prog < 0.25 else 1))
        if a <= 0: continue
        bbox = [cx - r, cy - r, cx + r, cy + r]
        d.arc(bbox, start=20, end=160, fill=VERDIGRIS + (a,), width=3)
    return layer

# Drifting particles ("plans taking shape")
rng = np.random.default_rng(7)
PARTS = rng.uniform(0, 1, size=(28, 3))  # x, y0, speed

def particles_layer(now):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x0, y0, sp in PARTS:
        y = (y0 - (now * (0.02 + sp * 0.05))) % 1.0
        px = x0 * W
        py = y * H
        rad = 1.5 + sp * 2.5
        a = int(40 * (0.4 + 0.6 * math.sin(now * 1.5 + x0 * 9)))
        a = max(0, a)
        col = VERD_LT if sp > 0.5 else PLATINUM
        d.ellipse([px - rad, py - rad, px + rad, py + rad], fill=col + (a,))
    return layer

# Rounded pill button
def pill(draw, box, fill, radius):
    draw.rounded_rectangle(box, radius=radius, fill=fill)

# ---------- Layout constants ----------
ICON_HERO_Y = H * 0.46
ICON_HERO_W = 360
ICON_FINAL_Y = H * 0.275
ICON_FINAL_W = 224

WORD_Y = H * 0.46
TAG_Y = H * 0.60
PILL_Y = H * 0.74

f_tag = font("Poppins-Medium", 46)
f_tag_b = font("Poppins-SemiBold", 46)
f_url = font("Poppins-SemiBold", 34)
f_kick = font("Poppins-Medium", 26)

def text_w(draw, s, fnt, tracking=0):
    if tracking == 0:
        return draw.textlength(s, font=fnt)
    return sum(draw.textlength(c, font=fnt) + tracking for c in s) - tracking

def draw_tracked(draw, s, fnt, x, y, fill, tracking):
    for c in s:
        draw.text((x, y), c, font=fnt, fill=fill)
        x += draw.textlength(c, font=fnt) + tracking

# ---------- Frame render ----------
def render_frame(i):
    now = i / FPS
    frame = BG.copy()

    # background motion
    frame.alpha_composite(arcs_layer((now * 0.06) % 1.0))
    frame.alpha_composite(particles_layer(now))

    # --- Icon: hero -> docked ---
    p_in = ease_out(seg(now, 0.2, 2.0))           # scale/fade in
    p_move = smooth(seg(now, 2.4, 3.7))            # move up + shrink
    icon_w = ICON_HERO_W + (ICON_FINAL_W - ICON_HERO_W) * p_move
    icon_y = ICON_HERO_Y + (ICON_FINAL_Y - ICON_HERO_Y) * p_move
    icon_scale_in = 0.82 + 0.18 * p_in
    cur_w = int(icon_w * icon_scale_in)
    icon_img = fit(icon_src, cur_w)
    icon_alpha = p_in

    # glow breathing
    breathe = 0.5 + 0.5 * math.sin(now * 1.6)
    glow_w = int(cur_w * 2.0)
    glow = fit(GLOW, glow_w)
    glow_a = (0.45 * p_in) * (0.6 + 0.4 * breathe) * (1 - 0.35 * p_move)
    paste_alpha(frame, glow, W / 2, icon_y, glow_a)
    paste_alpha(frame, icon_img, W / 2, icon_y, icon_alpha)

    # --- Wordmark ---
    p_word = ease_out(seg(now, 3.5, 4.5))
    if p_word > 0:
        word = fit(word_src, 560)
        rise = (1 - p_word) * 30
        paste_alpha(frame, word, W / 2, WORD_Y + rise, p_word)

    # --- Tagline + accent line ---
    p_tag = ease_out(seg(now, 4.6, 5.6))
    if p_tag > 0:
        d = ImageDraw.Draw(frame)
        s1, s2 = "Where plans ", "take shape"
        w1 = text_w(d, s1, f_tag); w2 = text_w(d, s2, f_tag_b)
        total = w1 + w2
        x = W / 2 - total / 2
        ty = TAG_Y - (1 - p_tag) * 22
        a = int(255 * p_tag)
        d.text((x, ty), s1, font=f_tag, fill=PLATINUM + (a,))
        d.text((x + w1, ty), s2, font=f_tag_b, fill=VERD_LT + (a,))
        # accent underline draws in
        p_line = smooth(seg(now, 5.2, 6.1))
        if p_line > 0:
            ly = ty + 70
            half = (total / 2 + 6) * p_line
            d.line([(W/2 - half, ly), (W/2 + half, ly)], fill=VERDIGRIS + (int(220*p_tag),), width=3)

    # --- Website pill (CTA) ---
    p_pill = ease_out(seg(now, 6.2, 7.2))
    if p_pill > 0:
        d = ImageDraw.Draw(frame)
        url = "www.blueprintfinance.co.nz"
        uw = d.textlength(url, font=f_url)
        pad_x, pad_h = 56, 80
        pw = uw + pad_x * 2
        pulse = 1 + 0.015 * math.sin(now * 2.4)
        pw_c = pw * pulse
        cy = PILL_Y + (1 - p_pill) * 24
        box = [W/2 - pw_c/2, cy - pad_h/2, W/2 + pw_c/2, cy + pad_h/2]
        # soft shadow/glow under pill
        sh = Image.new("RGBA", (W, H), (0,0,0,0))
        ds = ImageDraw.Draw(sh)
        ds.rounded_rectangle([box[0], box[1]+6, box[2], box[3]+6], radius=pad_h/2, fill=VERDIGRIS+(int(70*p_pill),))
        sh = sh.filter(ImageFilter.GaussianBlur(16))
        frame.alpha_composite(sh)
        d = ImageDraw.Draw(frame)
        fill_a = int(255 * p_pill)
        d.rounded_rectangle(box, radius=pad_h/2, fill=VERDIGRIS + (fill_a,))
        d.text((W/2 - uw/2, cy - f_url.size*0.66), url, font=f_url, fill=OXFORD1 + (fill_a,))

    return frame.convert("RGB")

# ---------- Render all frames ----------
print(f"Rendering {N} frames @ {W}x{H} {FPS}fps ...")
for i in range(N):
    render_frame(i).save(f"frames/f{i:04d}.png")
    if i % 30 == 0: print(f"  {i}/{N}")
print("Frames done.")

# ---------- Encode ----------
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()

mp4 = f"{OUT}.mp4"
cmd = [FF, "-y", "-framerate", str(FPS), "-i", "frames/f%04d.png",
       "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
       "-movflags", "+faststart", "-preset", "slow", mp4]
subprocess.run(cmd, check=True, capture_output=True)
print("MP4:", mp4)

# GIF preview (downscaled, 15fps)
gif = f"{OUT}.gif"
pal = "frames_pal.png"
subprocess.run([FF, "-y", "-i", mp4, "-vf", "fps=15,scale=480:-1:flags=lanczos,palettegen", pal],
               check=True, capture_output=True)
subprocess.run([FF, "-y", "-i", mp4, "-i", pal, "-lavfi",
                "fps=15,scale=480:-1:flags=lanczos[x];[x][1:v]paletteuse", gif],
               check=True, capture_output=True)
print("GIF:", gif)

# Poster frame (final hold)
render_frame(N-1).save(f"{OUT}_poster.png")
print("Poster saved.")
