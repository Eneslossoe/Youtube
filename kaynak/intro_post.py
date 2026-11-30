# Intro son işlem: alt örnekleri ortalar (hareket bulanıklığı), RGB kayması + glitch + film grain ekler,
# ve doğrudan ffmpeg'e (H.264) yazar.
# Kullanım: python3 intro_post.py <kare_klasoru> <cikti.mp4>
import json
import subprocess
import sys

import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
meta = json.load(open(f'{src}/meta.json'))
fps, frames = meta['fps'], meta['frames']
W, H = 1920, 1080

ff = subprocess.Popen([
    'ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-tune', 'film', '-pix_fmt', 'yuv420p',
    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out,
], stdin=subprocess.PIPE)

yy, xx = np.mgrid[0:H, 0:W]
for i, m in enumerate(frames):
    acc = np.zeros((H, W, 3), np.float32)
    for k in range(m['n']):
        acc += np.asarray(Image.open(f'{src}/{i:05d}_{k}.png').convert('RGB'), np.float32)
    img = acc / m['n']

    # Kromatik sapma (R sağa, B sola)
    s = int(round(m['rgb']))
    if s > 0:
        img[:, :, 0] = np.roll(img[:, :, 0], s, axis=1)
        img[:, :, 2] = np.roll(img[:, :, 2], -s, axis=1)

    # Dijital glitch: yatay bant kaydırma + kanal ayrışması + karartılmış şeritler
    g = m['glitch']
    if g > 0:
        rg = np.random.default_rng(m['seed'] * 7919 + 13)
        for _ in range(int(3 + g * 16)):
            y = int(rg.integers(0, H))
            h = int(rg.integers(3, int(8 + g * 80)))
            dx = int(rg.normal(0, 20 + g * 170))
            band = img[y:y + h]
            band[:] = np.roll(band, dx, axis=1)
            if rg.random() < .45:
                ch = int(rg.integers(0, 3))
                band[:, :, ch] = np.roll(band[:, :, ch], int(dx * .6) + 8, axis=1)
            if rg.random() < .2:
                band *= .55
        if g > .5:
            img[::3] *= 1 - .18 * (g - .5)   # ince tarama çizgileri

    # Film grain (karanlık bölgelerde biraz daha belirgin)
    rn = np.random.default_rng(424242 + i)
    grain = rn.standard_normal((H, W, 1), dtype=np.float32) * 5.0
    img += grain * (1.15 - img.mean(axis=2, keepdims=True) / 255 * .6)

    ff.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())

ff.stdin.close()
ff.wait()
print(f'{len(frames)} kare -> {out}')
