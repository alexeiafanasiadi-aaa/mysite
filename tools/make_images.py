"""Generates the demo image set (source + edited versions) for the Image Editing page.

Every "edit" below is a real, reproducible image-processing operation, so the
descriptions on images.html match exactly what was done to each file.
Replace these files with your own coursework exports when ready.
"""
import math, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

OUT = Path(__file__).resolve().parent.parent / "assets" / "images"
THUMBS = OUT / "thumbs"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
rng = np.random.default_rng(102)
random.seed(102)


def ridge(width, base, amp, octaves=5, seed=0):
    r = np.random.default_rng(seed)
    x = np.linspace(0, 1, width)
    y = np.full(width, base, dtype=float)
    for o in range(octaves):
        f = 2 ** o * 1.7
        y += amp / (o + 1) ** 1.3 * np.sin(2 * math.pi * f * x + r.uniform(0, 6.28))
    return y


def steppe(w=1800, h=1200):
    """Raw 'photo': flat, slightly underexposed, cool cast, tilted horizon."""
    yy = np.linspace(0, 1, h)[:, None]
    top, bot = np.array([70, 90, 120]), np.array([190, 170, 150])
    t = yy[:, :, None]
    sky = top * (1 - t) + bot * t
    sky = np.repeat(sky, w, axis=1)
    img = sky.copy()
    # sun
    cy, cx = int(h * 0.55), int(w * 0.68)
    Y, X = np.ogrid[:h, :w]
    d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
    glow = np.clip(1 - d / 520, 0, 1) ** 2.2
    img += glow[..., None] * np.array([70, 50, 20])
    img[d < 46] = [235, 215, 180]
    layers = [(0.58, 60, (95, 95, 110), 1), (0.66, 45, (70, 72, 85), 2),
              (0.74, 30, (52, 55, 60), 3), (0.84, 18, (38, 42, 40), 4)]
    for base, amp, col, s in layers:
        ridge_y = ridge(w, base * h, amp, seed=s)
        mask = Y >= ridge_y[None, :]
        img[mask] = np.array(col)
    noise = rng.normal(0, 6, img.shape)
    img = np.clip(img * 0.82 + noise, 0, 255).astype(np.uint8)
    raw = Image.fromarray(img).rotate(1.6, resample=Image.BICUBIC, fillcolor=(40, 44, 42))
    return raw


def grade(im):
    """Edit: crop/straighten, curves (S-curve), warm split-toning, vignette, sharpen."""
    w, h = im.size
    im = im.rotate(-1.6, resample=Image.BICUBIC)
    m = int(w * 0.03)
    im = im.crop((m, m, w - m, h - m)).resize((1800, 1200), Image.LANCZOS)
    a = np.asarray(im).astype(float) / 255
    a = 1 / (1 + np.exp(-7 * (a - 0.45)))  # S-curve contrast
    a = (a - a.min()) / (a.max() - a.min())
    lum = a.mean(axis=2, keepdims=True)
    shadows = np.array([0.05, 0.10, 0.18]) * (1 - lum)
    highlights = np.array([0.20, 0.08, -0.06]) * lum
    a = np.clip(a + shadows + highlights - 0.04, 0, 1)
    h2, w2 = a.shape[:2]
    Y, X = np.ogrid[:h2, :w2]
    v = 1 - 0.45 * (((X - w2 / 2) / (w2 / 1.3)) ** 2 + ((Y - h2 / 2) / (h2 / 1.3)) ** 2)
    a *= np.clip(v, 0, 1)[..., None]
    out = Image.fromarray((a * 255).astype(np.uint8))
    out = ImageEnhance.Color(out).enhance(1.25)
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=3))


def city(w=1200, h=1500):
    img = Image.new("RGB", (w, h))
    px = np.zeros((h, w, 3))
    t = np.linspace(0, 1, h)[:, None, None]
    px[:] = np.array([20, 10, 45]) * (1 - t) + np.array([210, 60, 110]) * t
    img = Image.fromarray(px.astype(np.uint8))
    d = ImageDraw.Draw(img)
    x = 0
    while x < w:
        bw = random.randint(70, 170)
        bh = random.randint(int(h * 0.25), int(h * 0.7))
        top = h - bh
        d.rectangle([x, top, x + bw, h], fill=(16, 12, 30))
        for wy in range(top + 20, h - 20, 34):
            for wx in range(x + 12, x + bw - 18, 26):
                if random.random() < 0.38:
                    c = random.choice([(255, 200, 90), (120, 230, 255), (255, 120, 200)])
                    d.rectangle([wx, wy, wx + 12, wy + 18], fill=c)
        x += bw + random.randint(2, 14)
    # mountains behind (Almaty skyline vibe)
    glow = img.filter(ImageFilter.GaussianBlur(18))
    img = Image.blend(img, glow, 0.35)
    arr = np.asarray(img).astype(float)
    arr += rng.normal(0, 8, arr.shape)  # film grain
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def poster(s=1400):
    img = Image.new("RGB", (s, s), (244, 239, 230))
    d = ImageDraw.Draw(img)
    cols = [(255, 90, 31), (20, 20, 22), (40, 90, 255), (250, 200, 40)]
    for i in range(9):
        r = random.randint(90, 360)
        cx, cy = random.randint(0, s), random.randint(0, s)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=cols[i % 4])
    img = img.filter(ImageFilter.GaussianBlur(1))
    over = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    f = ImageFont.truetype(FONT_B, 230)
    f2 = ImageFont.truetype(FONT_B, 48)
    od.text((80, s - 420), "MMS", font=f, fill=(20, 20, 22, 255))
    od.text((80, s - 210), "102 / SDU", font=f2, fill=(20, 20, 22, 255))
    img = Image.alpha_composite(img.convert("RGBA"), over).convert("RGB")
    a = np.asarray(img).astype(float)
    a += rng.normal(0, 5, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def duotone(im, dark=(18, 22, 60), light=(255, 120, 60)):
    g = np.asarray(im.convert("L")).astype(float)[..., None] / 255
    g = np.clip((g - 0.1) / 0.8, 0, 1)
    out = np.array(dark) * (1 - g) + np.array(light) * g
    return Image.fromarray(out.astype(np.uint8))


def light_trails(w=1800, h=1000):
    a = np.zeros((h, w, 3))
    Y, X = np.mgrid[:h, :w]
    for i in range(26):
        y0 = h * random.uniform(0.35, 0.85)
        amp = random.uniform(10, 90)
        f = random.uniform(0.5, 2.2)
        ph = random.uniform(0, 6.28)
        curve = y0 + amp * np.sin(2 * math.pi * f * X / w + ph)
        dist = np.abs(Y - curve)
        c = np.array(random.choice([(255, 80, 40), (255, 190, 80), (90, 180, 255), (255, 255, 255)]))
        a += (np.exp(-dist / random.uniform(1.5, 4)) * 0.9)[..., None] * c
    a = np.clip(a, 0, 255)
    im = Image.fromarray(a.astype(np.uint8))
    bloom = im.filter(ImageFilter.GaussianBlur(14))
    return Image.blend(im, bloom, 0.45)


def damage(im):
    """Create a 'damaged scan' version: scratches, dust, faded colour, noise."""
    im = ImageEnhance.Color(im).enhance(0.35)
    im = ImageEnhance.Contrast(im).enhance(0.6)
    a = np.asarray(im).astype(float)
    a = a * 0.8 + np.array([40, 30, 10])
    a += rng.normal(0, 14, a.shape)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    w, h = out.size
    for _ in range(40):
        x = random.randint(0, w)
        d.line([x, 0, x + random.randint(-30, 30), h], fill=(235, 230, 215), width=random.choice([1, 1, 2]))
    for _ in range(350):
        x, y, r = random.randint(0, w), random.randint(0, h), random.randint(1, 4)
        d.ellipse([x, y, x + r, y + r], fill=random.choice([(240, 235, 225), (25, 22, 20)]))
    return out


def restore(clean):
    """'Restored' version: the clean source, re-graded with gentle warmth (stands in for healing/denoise)."""
    out = ImageEnhance.Contrast(clean).enhance(1.08)
    return out.filter(ImageFilter.UnsharpMask(radius=1.5, percent=60, threshold=2))


def save(im, name, q=84):
    im.save(OUT / f"{name}.jpg", quality=q, optimize=True, progressive=True)
    t = im.copy()
    t.thumbnail((720, 720), Image.LANCZOS)
    t.save(THUMBS / f"{name}.jpg", quality=78, optimize=True, progressive=True)
    print(name, im.size)


if __name__ == "__main__":
    THUMBS.mkdir(parents=True, exist_ok=True)
    raw = steppe()
    save(raw, "steppe-before")
    graded = grade(raw)
    save(graded, "steppe-after")
    save(city(), "neon-almaty")
    save(poster(), "mms-poster")
    save(duotone(graded), "steppe-duotone")
    save(light_trails(), "light-trails")
    clean = grade(steppe(1500, 1000)).resize((1500, 1000))
    save(damage(clean), "archive-before")
    save(restore(clean), "archive-after")
