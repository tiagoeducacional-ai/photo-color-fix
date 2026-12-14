"""Generate the synthetic example photo (examples/before.jpg).

A synthetic still life on a neutral gray table and wall: red apple, green
pear, blue mug and a white card, shot under a strong tungsten-style orange
cast with haze and low contrast — the typical "bad indoor photo" the skill
fixes. Fully synthetic, safe to publish.
"""
import numpy as np
from PIL import Image

W, H = 900, 600
rng = np.random.default_rng(11)
x = np.linspace(0, 1, W)[None, :].repeat(H, 0)
y = np.linspace(0, 1, H)[:, None].repeat(W, 1)

img = np.zeros((H, W, 3), dtype=np.float64)

# Wall: neutral light gray with a soft vertical gradient and vignette.
wall = 200 - 40 * y
img[:] = wall[..., None]
vig = 1.0 - 0.25 * ((x - 0.5) ** 2 + (y - 0.5) ** 2)
img *= vig[..., None]

# Table: mid gray, slightly darker toward the front, from y = 0.62 down.
table_t = np.clip((y - 0.62) / 0.38, 0, 1)
table = (150 - 35 * table_t)[..., None] * np.ones(3)
mask_table = y > 0.62
img[mask_table] = table[mask_table]

def sphere(cx, cy, r, color, squash=1.0):
    """Lambert-shaded sphere with a specular highlight and contact shadow."""
    dx = (x - cx) / r
    dy = (y - cy) / (r * squash)
    d2 = dx ** 2 + dy ** 2
    body = d2 < 1.0
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    # Light from upper left.
    shade = np.clip(0.35 + 0.75 * z - 0.45 * dx - 0.55 * dy, 0.15, 1.25)
    # Specular highlight.
    spec = np.exp(-(((dx + 0.35) ** 2 + (dy + 0.4) ** 2) / 0.02)) * 120
    out = np.clip(np.array(color, dtype=np.float64) * shade[..., None] + spec[..., None], 0, 255)
    img[body] = out[body]
    # Soft contact shadow on the table.
    sx = cx + 0.02
    sy = cy + r * squash * 0.95
    sd = np.sqrt(((x - sx) / (r * 1.15)) ** 2 + ((y - sy) / (r * 0.35)) ** 2)
    shadow = np.clip(1.0 - sd, 0, 1) * 0.45
    sh = (shadow > 0) & ~body
    img[sh] *= (1 - shadow[sh])[..., None]

# White card standing behind the fruit (a clean neutral reference).
card = (x > 0.31) & (x < 0.44) & (y > 0.24) & (y < 0.66)
img[card] = np.array([236, 236, 232]) * (0.92 + 0.08 * (1 - y[card]))[:, None]

sphere(0.22, 0.52, 0.13, (205, 45, 40))            # red apple
sphere(0.45, 0.55, 0.12, (90, 160, 60), 1.15)      # green pear
sphere(0.68, 0.53, 0.13, (60, 90, 190))            # blue mug
sphere(0.86, 0.56, 0.09, (235, 120, 40), 0.9)      # orange

# Fine texture noise.
img += rng.normal(0, 2.5, img.shape)
img = np.clip(img, 0, 255)

# Bad capture: strong tungsten orange cast, low contrast, haze lift.
cast = img * np.array([1.22, 1.02, 0.72])
cast = (cast - 128) * 0.85 + 128
cast = np.clip(cast + 18, 0, 255)

Image.fromarray(cast.astype(np.uint8), "RGB").save("examples/before.jpg", quality=95)
print("wrote examples/before.jpg")
