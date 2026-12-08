#!/usr/bin/env python3
"""
Generate placeholder artwork for Harborlight Dental Studio.

All images are original, fictional, and license-free (generated locally).
Run with the bundled Python that includes Pillow + numpy:
    python3 tools/generate-assets.py

Output lands in assets/images/.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "assets", "images")
os.makedirs(IMG, exist_ok=True)

# ---------------------------------------------------------------- palette
TEAL_DEEP = (11, 84, 90)       # #0b545a
TEAL = (14, 138, 138)          # #0e8a8a
TEAL_SOFT = (36, 163, 163)     # #24a3a3
NAVY = (12, 37, 48)            # #0c2530
NAVY_SOFT = (24, 58, 74)       # #183a4a
CREAM = (253, 252, 249)        # #fdfcf9
SAND = (246, 243, 236)         # #f6f3ec
GOLD = (233, 185, 73)          # #e9b949
MIST = (234, 244, 244)         # #eaf4f4

SERVICE_COLORS = [
    (TEAL_DEEP, TEAL),        # preventive
    (NAVY, TEAL_SOFT),        # cosmetic
    (TEAL, TEAL_DEEP),        # restorative
    (NAVY_SOFT, TEAL),        # orthodontics
    (TEAL_DEEP, NAVY),        # implants
    (TEAL_SOFT, TEAL_DEEP),   # family
]


def _hex(c):
    return "#%02x%02x%02x" % tuple(int(x) for x in c)


def gradient(w, h, top, bottom, angle=0.0):
    """Linear gradient image (RGB) from `top` to `bottom`, optionally angled."""
    t = np.array(top, dtype=np.float64) / 255.0
    b = np.array(bottom, dtype=np.float64) / 255.0
    xs = np.linspace(0.0, 1.0, w, dtype=np.float64)
    ys = np.linspace(0.0, 1.0, h, dtype=np.float64)
    X, Y = np.meshgrid(xs, ys)
    # mix vertical and horizontal progression based on angle
    mix = Y * np.cos(angle) + X * np.sin(angle)
    mix = np.clip((mix - mix.min()) / (mix.max() - mix.min() + 1e-9), 0.0, 1.0)
    arr = t[None, None, :] * (1.0 - mix[..., None]) + b[None, None, :] * mix[..., None]
    arr = np.clip(arr, 0.0, 1.0)
    return Image.fromarray((arr * 255.0).astype(np.uint8), "RGB")


def add_grain(img, amount=4.0):
    """Add very subtle luminance grain so larger images compress more realistically."""
    a = np.asarray(img).astype(np.float64)
    noise = np.random.default_rng(7).normal(0.0, amount, a.shape[:2])[..., None]
    a = np.clip(a + noise, 0.0, 255.0)
    return Image.fromarray(a.astype(np.uint8), "RGB")


def add_vignette(img, strength=0.28):
    w, h = img.size
    xs = np.linspace(-1.0, 1.0, w)
    ys = np.linspace(-1.0, 1.0, h)
    X, Y = np.meshgrid(xs, ys)
    r = np.sqrt(X ** 2 + Y ** 2) / np.sqrt(2.0)
    mask = 1.0 - strength * np.clip(r, 0.0, 1.0) ** 2
    a = np.asarray(img).astype(np.float64) * mask[..., None]
    return Image.fromarray(np.clip(a, 0.0, 255.0).astype(np.uint8), "RGB")


def soft_blobs(size, blobs, color, blur=120, alpha=90):
    """Return an RGBA layer with soft translucent circles."""
    w, h = size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for (cx, cy, r) in blobs:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*color, alpha))
    return layer.filter(ImageFilter.GaussianBlur(blur))


def composite_blobs(base, layer):
    base = base.convert("RGBA")
    return Image.alpha_composite(base, layer).convert("RGB")


def draw_tooth(draw, cx, cy, w, h, color, outline=None, outline_width=0):
    """Draw a clean tooth silhouette (crown + two roots)."""
    # crown (wide rounded top)
    draw.ellipse(
        [cx - w / 2, cy - h * 0.56, cx + w / 2, cy - h * 0.02], fill=color, outline=outline, width=outline_width
    )
    # left + right roots, leaving a small notch between them
    rw = w * 0.32
    gap = w * 0.06
    draw.ellipse(
        [cx - w * 0.40, cy - h * 0.14, cx - gap, cy + h * 0.52], fill=color, outline=outline, width=outline_width
    )
    draw.ellipse(
        [cx + gap, cy - h * 0.14, cx + w * 0.40, cy + h * 0.52], fill=color, outline=outline, width=outline_width
    )


def draw_person(draw, cx, cy, s, color, bg):
    """Abstract, friendly person silhouette (no face) for fictional staff avatars."""
    head_r = s * 0.28
    draw.ellipse([cx - head_r, cy - s * 0.58, cx + head_r, cy - s * 0.02], fill=color)
    # shoulders
    draw.rounded_rectangle(
        [cx - s * 0.62, cy - s * 0.04, cx + s * 0.62, cy + s * 0.62],
        radius=s * 0.30, fill=color,
    )
    # little collar notch
    draw.ellipse([cx - s * 0.16, cy - s * 0.02, cx + s * 0.16, cy + s * 0.22], fill=bg)


def save_webp(img, name, quality=82):
    path = os.path.join(IMG, name)
    img.save(path, "WEBP", quality=quality, method=6)
    print(f"{name:36s} {os.path.getsize(path):>8,} bytes  {img.size[0]}x{img.size[1]}")


# ---------------------------------------------------------------- HERO (large)
hero = gradient(1920, 1080, TEAL_DEEP, NAVY, angle=-0.35)
hero = composite_blobs(hero, soft_blobs(
    hero.size,
    [(430, 260, 340), (1550, 200, 260), (1500, 920, 380), (330, 900, 240), (960, 540, 200)],
    TEAL_SOFT, blur=130, alpha=70,
))
hero = composite_blobs(hero, soft_blobs(hero.size, [(1000, 200, 130), (600, 820, 150)], GOLD, blur=90, alpha=46))
# faint large tooth watermark, lower-right
mark = Image.new("RGBA", hero.size, (0, 0, 0, 0))
md = ImageDraw.Draw(mark)
draw_tooth(md, 1560, 850, 460, 460, (255, 255, 255))
mark = mark.filter(ImageFilter.GaussianBlur(4))
hero = Image.alpha_composite(hero.convert("RGBA"), Image.eval(mark, lambda a: int(a * 0.06))).convert("RGB")
hero = add_grain(hero, 5.2)
hero = add_vignette(hero, 0.30)
save_webp(hero, "hero.v1.webp", quality=80)

# ---------------------------------------------------------------- CLINIC (large secondary)
clinic = gradient(1600, 1000, SAND, MIST, angle=0.30)
clinic = composite_blobs(clinic, soft_blobs(
    clinic.size,
    [(360, 240, 300), (1260, 300, 260), (1240, 800, 320), (300, 780, 240)],
    TEAL_SOFT, blur=120, alpha=64,
))
clinic = composite_blobs(clinic, soft_blobs(clinic.size, [(820, 500, 160), (560, 700, 120)], GOLD, blur=90, alpha=40))
mark = Image.new("RGBA", clinic.size, (0, 0, 0, 0))
md = ImageDraw.Draw(mark)
draw_tooth(md, 820, 500, 360, 360, TEAL)
mark = mark.filter(ImageFilter.GaussianBlur(3))
clinic = Image.alpha_composite(clinic.convert("RGBA"), Image.eval(mark, lambda a: int(a * 0.10))).convert("RGB")
clinic = add_grain(clinic, 4.2)
clinic = add_vignette(clinic, 0.18)
save_webp(clinic, "clinic.v1.webp", quality=82)

# ---------------------------------------------------------------- SERVICE IMAGES (small)
for i, (c_top, c_bottom) in enumerate(SERVICE_COLORS, start=1):
    names = ["preventive", "cosmetic", "restorative", "orthodontics", "implants", "family"]
    name = names[i - 1]
    img = gradient(640, 420, c_top, c_bottom, angle=0.35)
    img = composite_blobs(img, soft_blobs(img.size, [(520, 90, 150), (120, 340, 160)], TEAL_SOFT, blur=70, alpha=60))
    mark = Image.new("RGBA", img.size, (0, 0, 0, 0))
    md = ImageDraw.Draw(mark)
    draw_tooth(md, 320, 200, 150, 150, (255, 255, 255))
    mark = mark.filter(ImageFilter.GaussianBlur(2))
    img = Image.alpha_composite(img.convert("RGBA"), Image.eval(mark, lambda a: int(a * 0.85))).convert("RGB")
    img = add_vignette(img, 0.14)
    save_webp(img, f"service-{name}.v1.webp", quality=80)

# ---------------------------------------------------------------- TEAM AVATARS (small/medium)
team = [("team-jane-doe", TEAL, MIST), ("team-john-doe", NAVY_SOFT, MIST), ("team-alex-sample", TEAL_DEEP, SAND)]
for name, c_bottom, c_bg in team:
    img = gradient(480, 600, CREAM, c_bg, angle=0.0)
    img = composite_blobs(img, soft_blobs(img.size, [(240, 170, 190)], c_bottom, blur=80, alpha=60))
    mark = Image.new("RGBA", img.size, (0, 0, 0, 0))
    md = ImageDraw.Draw(mark)
    draw_person(md, 240, 330, 260, c_bottom, c_bg)
    img = Image.alpha_composite(img.convert("RGBA"), mark).convert("RGB")
    img = add_vignette(img, 0.12)
    save_webp(img, f"{name}.v1.webp", quality=80)

# ---------------------------------------------------------------- FAVICON (ico + png + apple touch)
def tooth_icon(size):
    """Render a single tooth glyph on a rounded teal tile, transparent-free."""
    pad = size * 0.14
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = size * 0.28
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=r, fill=(*TEAL, 255))
    ss = 2
    big = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
    bd = ImageDraw.Draw(big)
    draw_tooth(bd, size * ss / 2, size * ss / 2 + size * ss * 0.02, size * ss * 0.56, size * ss * 0.56, (255, 255, 255))
    big = big.resize((size, size), Image.LANCZOS)
    img = Image.alpha_composite(img, big)
    return img


ico_path = os.path.join(IMG, "favicon.ico")
ico = tooth_icon(64)
ico.save(ico_path, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
print(f"{'favicon.ico':36s} {os.path.getsize(ico_path):>8,} bytes  multi-size")

apple = tooth_icon(180)
apple_path = os.path.join(IMG, "apple-touch-icon.png")
apple.save(apple_path, "PNG")
print(f"{'apple-touch-icon.png':36s} {os.path.getsize(apple_path):>8,} bytes  180x180")

print("\nDone.")
