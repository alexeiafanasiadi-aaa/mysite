"""Renders the 2D motion-design animation frame by frame (PIL), then ffmpeg encodes it.

Principles demonstrated: keyframes + easing curves, squash & stretch, anticipation,
follow-through (trailing ribbon), arcs, and timing/spacing changes.
Usage: python3 make_animation.py <frames_dir>
"""
import math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 960, 540, 30, 8
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG, INK, ACC, BLUE = (244, 239, 230), (20, 20, 22), (255, 90, 31), (40, 90, 255)
GROUND = 430


def ease_in_out(t):
    return 0.5 - 0.5 * math.cos(math.pi * max(0, min(1, t)))


def ease_out_back(t, s=1.7):
    t -= 1
    return t * t * ((s + 1) * t + s) + 1


def ball_state(t):
    """Returns x, y, scale_x, scale_y for the hero ball at time t (seconds)."""
    if t < 0.6:  # anticipation: squash down before jump
        k = ease_in_out(t / 0.6)
        return 160, GROUND - 40 + 8 * k, 1 + 0.25 * k, 1 - 0.25 * k
    t2 = t - 0.6
    bounces = [(1.1, 260), (0.9, 170), (0.7, 100), (0.55, 50), (0.45, 20)]
    x0 = 160; elapsed = 0
    for i, (d, height) in enumerate(bounces):
        if t2 < elapsed + d:
            p = (t2 - elapsed) / d
            x = x0 + 130 * p
            y = GROUND - 40 - height * 4 * p * (1 - p)  # parabola arc
            v = abs(1 - 2 * p)  # speed proxy
            sy = 1 + 0.35 * (1 - v) * 0 + 0.25 * v ** 6
            sx = 1 / sy
            if p < 0.06 or p > 0.94:  # contact squash
                sx, sy = 1.3, 0.72
            return x, y, sx, sy
        elapsed += d; x0 += 130
    # settle and roll to rest
    p = min(1, (t2 - elapsed) / 1.2)
    return x0 + 60 * ease_in_out(p), GROUND - 40, 1, 1


def frame(i, trail):
    t = i / FPS
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.line([0, GROUND, W, GROUND], fill=INK, width=3)
    x, y, sx, sy = ball_state(t)
    trail.append((x, y))
    # follow-through ribbon: lags behind the ball
    pts = trail[-14:]
    for j in range(1, len(pts)):
        w = int(2 + j * 1.6)
        d.line([pts[j - 1], pts[j]], fill=BLUE, width=w)
    r = 40
    rx, ry = r * sx, r * sy
    cy = y + (r - ry)  # keep contact with ground when squashed
    d.ellipse([x - rx, cy - ry, x + rx, cy + ry], fill=ACC, outline=INK, width=3)
    # shadow scales with height
    hfac = max(0.2, 1 - (GROUND - 40 - y) / 300)
    d.ellipse([x - 44 * hfac, GROUND + 6, x + 44 * hfac, GROUND + 14], fill=(200, 192, 180))
    # title overshoot (ease-out-back) at the end
    if t > 5.4:
        p = min(1, (t - 5.4) / 0.8)
        s = ease_out_back(p)
        f = ImageFont.truetype(FONT, max(1, int(64 * s)))
        txt = "SQUASH & STRETCH"
        tw = d.textlength(txt, font=f)
        d.text(((W - tw) / 2, 120), txt, font=f, fill=INK)
        f2 = ImageFont.truetype(FONT, 22)
        if p >= 1:
            sub = "keyframes · easing · anticipation · follow-through · arcs"
            d.text(((W - d.textlength(sub, font=f2)) / 2, 205), sub, font=f2, fill=(90, 90, 96))
    # timeline ticks (shows spacing)
    d.text((24, 20), f"{t:4.2f}s", font=ImageFont.truetype(FONT, 18), fill=(120, 120, 126))
    return im


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    trail = []
    for i in range(FPS * DUR):
        frame(i, trail).save(out / f"f{i:04d}.png")
    print("frames", FPS * DUR)
