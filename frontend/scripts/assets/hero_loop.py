"""Render the phone hero loop: the chair turntable swivelling over the dark backdrop.

Usage (from frontend/): python scripts/assets/hero_loop.py public/scene public/scene
Needs pillow and imageio-ffmpeg (ships an ffmpeg binary).
Writes hero-loop.mp4 (H.264, muted, faststart) and hero-loop-poster.webp (first frame).
"""
import math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
import imageio_ffmpeg

scene, out = Path(sys.argv[1]), Path(sys.argv[2])
W, H, FPS = 720, 800, 30
frames_dir = scene / "chair-turntable" / "960"
N = len(list(frames_dir.glob("*.webp")))
chairs = [Image.open(frames_dir / f"{i:03d}.webp").convert("RGBA") for i in range(N)]

# background: backdrop (blurred interior) darkened, a warm glow behind the chair, vignette
bd = Image.open(scene / "backdrop.webp").convert("RGB")
s = H / bd.height * 1.15
bd = bd.resize((round(bd.width * s), round(bd.height * s)), Image.LANCZOS)
x0 = int(bd.width * 0.70 - W / 2)
bd = bd.crop((x0, 0, x0 + W, H))
bd = ImageEnhance.Brightness(bd).enhance(0.5)
base = Image.new("RGB", (W, H), (10, 10, 10))
base = Image.blend(base, bd, 0.75).convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse((W * 0.12, H * 0.18, W * 0.88, H * 0.82), fill=(233, 198, 100, 38))
base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(90)))
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(shadow).ellipse((W * 0.2, H * 0.86, W * 0.8, H * 0.95), fill=(0, 0, 0, 170))
base.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)))

cw = int(W * 0.84)
ch = round(cw * chairs[0].height / chairs[0].width)
cx, cy = (W - cw) // 2, int(H * 0.93) - ch
chairs = [c.resize((cw, ch), Image.LANCZOS) for c in chairs]

def ease(t):  # ease-in-out (sine)
    return 0.5 - 0.5 * math.cos(math.pi * t)

# timeline in seconds: hold front, turn away, hold, turn back
hold_front, turn, hold_back = 1.2, 2.2, 0.6
plan = []
plan += [0.0] * round(hold_front * FPS)
plan += [ease(i / (turn * FPS)) for i in range(round(turn * FPS))]
plan += [1.0] * round(hold_back * FPS)
plan += [1 - ease(i / (turn * FPS)) for i in range(round(turn * FPS))]

def frame_at(p):
    f = p * (N - 1)
    a, b = int(math.floor(f)), min(N - 1, int(math.floor(f)) + 1)
    t = f - a
    return chairs[a] if t < 1e-3 else Image.blend(chairs[a], chairs[b], t)

ff = imageio_ffmpeg.get_ffmpeg_exe()
out.mkdir(parents=True, exist_ok=True)
mp4 = out / "hero-loop.mp4"
proc = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264",
                         "-profile:v", "main", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p",
                         "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
for k, p in enumerate(plan):
    img = base.copy()
    img.alpha_composite(frame_at(p), (cx, cy))
    rgb = img.convert("RGB")
    if k == 0:
        rgb.save(out / "hero-loop-poster.webp", quality=78)
    proc.stdin.write(rgb.tobytes())
proc.stdin.close()
proc.wait()
print(f"{len(plan)} frames, {len(plan) / FPS:.1f}s, {mp4.stat().st_size / 1024:.0f} KB,"
      f" poster {(out / 'hero-loop-poster.webp').stat().st_size / 1024:.0f} KB")
