"""Render the phone/tablet loops for the chapters after the hero (static scene).

Usage (from frontend/): python scripts/assets/chapter_loops.py public/scene public/scene
Needs pillow and imageio-ffmpeg (ships an ffmpeg binary).
Writes loop-<stage>.mp4 (H.264, muted, faststart, seamless loop) and loop-<stage>-poster.webp
for the stages products, feature, orbit and cta.
"""
import math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import imageio_ffmpeg

scene, out = Path(sys.argv[1]), Path(sys.argv[2])
W = H = 720
FPS = 30
BG = (10, 10, 10)
GOLD = (233, 198, 100)
FF = imageio_ffmpeg.get_ffmpeg_exe()


def load(name):
    return Image.open(scene / name).convert("RGBA")


def fit(img, h):
    return img.resize((max(1, round(img.width * h / img.height)), round(h)), Image.LANCZOS)


def base(glow_alpha=34):
    img = Image.new("RGBA", (W, H), BG + (255,))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((W * 0.15, H * 0.15, W * 0.85, H * 0.85), fill=GOLD + (glow_alpha,))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
    return img


def shadow(img, cx, y, w, alpha=150):
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(s).ellipse((cx - w / 2, y - w * 0.07, cx + w / 2, y + w * 0.07), fill=(0, 0, 0, alpha))
    img.alpha_composite(s.filter(ImageFilter.GaussianBlur(14)))


def paste(img, obj, cx, cy, angle=0.0, scale=1.0):
    o = obj if scale == 1 else obj.resize((max(1, round(obj.width * scale)), max(1, round(obj.height * scale))), Image.BICUBIC)
    if angle:
        o = o.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(o, (round(cx - o.width / 2), round(cy - o.height / 2)))


def ease(t):  # ease-in-out (sine)
    return 0.5 - 0.5 * math.cos(math.pi * t)


def write(name, seconds, draw):
    n = round(seconds * FPS)
    mp4 = out / f"loop-{name}.mp4"
    proc = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264",
                             "-profile:v", "main", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p",
                             "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
    for k in range(n):
        rgb = draw(k / n).convert("RGB")  # t in [0, 1): frame n would equal frame 0
        if k == 0:
            rgb.save(out / f"loop-{name}-poster.webp", quality=78)
        proc.stdin.write(rgb.tobytes())
    proc.stdin.close()
    proc.wait()
    print(f"loop-{name}: {n} frames, {mp4.stat().st_size / 1024:.0f} KB,"
          f" poster {(out / f'loop-{name}-poster.webp').stat().st_size / 1024:.0f} KB")


TAU = 2 * math.pi

# ── products: the four tools floating, each on its own phase ──
tools = {
    "comb": (fit(load("comb.webp"), H * 0.34), 0.50, 0.30, -6, 0.0),
    "clipper": (fit(load("clipper.webp"), H * 0.48), 0.20, 0.52, -14, 0.25),
    "scissors": (fit(load("scissors.webp"), H * 0.44), 0.80, 0.50, 18, 0.55),
    "bottle": (fit(load("bottle.webp"), H * 0.30), 0.50, 0.70, 0, 0.8),
}
products_bg = base()


def products(t):
    img = products_bg.copy()
    for obj, x, y, rot, ph in tools.values():
        a = TAU * (t + ph)
        shadow(img, W * x, H * 0.90, obj.width * 0.9, 90)
        paste(img, obj, W * x, H * y + 14 * math.sin(a), rot + 3 * math.sin(a + 1.0))
    return img


# ── feature: the large scissors swaying, a light sweep across the blades ──
sc = fit(load("scissors-large.webp"), H * 0.78)
feature_bg = base(40)


def feature(t):
    img = feature_bg.copy()
    a = TAU * t
    obj = sc.rotate(5 * math.sin(a), resample=Image.BICUBIC, expand=True)
    s = 1 + 0.03 * math.sin(a)
    obj = obj.resize((round(obj.width * s), round(obj.height * s)), Image.BICUBIC)
    # gloss: a bright diagonal band that crosses once per loop, clipped to the scissors
    band = Image.new("L", obj.size, 0)
    pos = -0.6 + 2.2 * t
    bx = pos * obj.width
    ImageDraw.Draw(band).polygon([(bx, 0), (bx + obj.width * 0.18, 0), (bx - obj.width * 0.22, obj.height),
                                  (bx - obj.width * 0.40, obj.height)], fill=120)
    band = band.filter(ImageFilter.GaussianBlur(18))
    alpha = obj.getchannel("A")
    shine = Image.new("RGBA", obj.size, (255, 240, 205, 0))
    shine.putalpha(Image.composite(band, Image.new("L", obj.size, 0), alpha))
    shadow(img, W / 2, H * 0.92, W * 0.5, 110)
    img.alpha_composite(obj, (round(W / 2 - obj.width / 2), round(H / 2 - obj.height / 2 + 8 * math.sin(a))))
    img.alpha_composite(shine, (round(W / 2 - obj.width / 2), round(H / 2 - obj.height / 2 + 8 * math.sin(a))))
    return img


# ── orbit: the chair, three tools circling it (behind it on the far side) ──
frames = scene / "chair-turntable" / "960"
chair = fit(Image.open(frames / "000.webp").convert("RGBA"), H * 0.62)
orbiters = [(fit(load(n), H * 0.28), r, a0) for n, r, a0 in
            (("clipper.webp", -14, 0.0), ("scissors.webp", 18, 1 / 3), ("comb.webp", -6, 2 / 3))]
orbit_bg = base(42)


def orbit(t):
    img = orbit_bg.copy()
    placed = []
    for obj, rot, a0 in orbiters:
        a = TAU * (t + a0)
        depth = math.sin(a)  # > 0: in front of the chair
        x, y = W / 2 + W * 0.38 * math.cos(a), H * 0.52 + H * 0.08 * depth
        placed.append((depth, obj, x, y, rot + 20 * math.cos(a), 0.78 + 0.22 * (depth + 1) / 2))
    for depth, obj, x, y, r, s in sorted(placed, key=lambda p: p[0]):
        if depth >= 0:
            continue
        paste(img, obj, x, y, r, s)
    shadow(img, W / 2, H * 0.86, chair.width * 0.7, 160)
    paste(img, chair, W / 2, H * 0.86 - chair.height / 2)
    for depth, obj, x, y, r, s in sorted(placed, key=lambda p: p[0]):
        if depth >= 0:
            paste(img, obj, x, y, r, s)
    return img


# ── cta: the chair swivelling inside a pulsing gold ring ──
n_frames = len(list(frames.glob("*.webp")))
turn = [fit(Image.open(frames / f"{i:03d}.webp").convert("RGBA"), H * 0.56) for i in range(n_frames)]
cta_bg = base(30)
R = W * 0.36


def cta(t):
    img = cta_bg.copy()
    pulse = 0.5 - 0.5 * math.cos(TAU * t)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((W / 2 - R, H / 2 - R, W / 2 + R, H / 2 + R), outline=GOLD + (round(90 + 90 * pulse),), width=10)
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(img).ellipse((W / 2 - R, H / 2 - R, W / 2 + R, H / 2 + R), outline=(201, 164, 92, 255), width=3)
    # hold front, turn away, turn back (like the hero loop)
    p = 0.0 if t < 0.2 else ease((t - 0.2) / 0.4) if t < 0.6 else 1 - ease((t - 0.6) / 0.4)
    f = p * (n_frames - 1)
    a, b = int(f), min(n_frames - 1, int(f) + 1)
    ch = turn[a] if f - a < 1e-3 else Image.blend(turn[a], turn[b], f - a)
    paste(img, ch, W / 2, H / 2 + H * 0.02)
    return img


out.mkdir(parents=True, exist_ok=True)
write("products", 4, products)
write("feature", 4, feature)
write("orbit", 6, orbit)
write("cta", 6, cta)
