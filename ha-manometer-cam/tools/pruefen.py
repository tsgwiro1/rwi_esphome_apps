#!/usr/bin/env python3
"""Prüft zeiger.py bei anderen Drücken mit künstlich versetztem Zeiger.

Aufruf: pruefen.py testbilder/serie3_ring50.jpg [...]

Der echte Zeiger wird aus dem Bild entfernt und an anderer Stelle wieder
eingesetzt. Das prüft die Erkennung, nicht die Kalibrierung.
"""
import io
import math
import sys

from PIL import Image, ImageEnhance, ImageFilter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import zeiger as z

HALB = 7        # halbe Breite des Zeigerausschnitts in Grad
VERSATZ = 14    # Ersatz für den Zeiger, zwei Teilstriche daneben


def punkt(px, x, y):
    x0, y0 = int(x), int(y)
    fx, fy = x - x0, y - y0
    return [(px[x0, y0][c] * (1 - fx) + px[x0 + 1, y0][c] * fx) * (1 - fy)
            + (px[x0, y0 + 1][c] * (1 - fx) + px[x0 + 1, y0 + 1][c] * fx) * fy for c in range(3)]


def versetzen(bild, mitte, alt, neu):
    cx, cy = mitte
    px = bild.load()
    polar = lambda a, r: (cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)))
    leer = bild.copy()
    lp = leer.load()
    felder = [(x, y, math.hypot(x - cx, y - cy), math.degrees(math.atan2(x - cx, cy - y)))
              for y in range(int(cy) - 112, int(cy) + 113) for x in range(int(cx) - 112, int(cx) + 113)]
    for x, y, r, a in felder:
        if 45 < r < 110 and abs(a - alt) < HALB:
            lp[x, y] = tuple(round(v) for v in punkt(px, *polar(a + VERSATZ, r)))
    ziel = leer.copy()
    zp = ziel.load()
    for x, y, r, a in felder:
        d = (a - neu + 180) % 360 - 180
        if 45 < r < 110 and abs(d) < HALB and not z.ist_rot(*lp[x, y]):
            vor, nach = punkt(px, *polar(alt + d, r)), punkt(lp, *polar(alt + d, r))
            zp[x, y] = tuple(round(lp[x, y][c] * min(1, (vor[c] + 1) / (nach[c] + 1))) for c in range(3))
    return ziel


def winkel_zu(bar):
    for (a0, b0), (a1, b1) in zip(z.SKALA, z.SKALA[1:]):
        if bar <= b1:
            return a0 + (bar - b0) / (b1 - b0) * (a1 - a0)


def jpeg(b, q=80):
    s = io.BytesIO()
    b.save(s, "JPEG", quality=q)
    return Image.open(s).convert("RGB")


STOERUNG = {
    "unverändert": lambda b: b,
    "verschoben": lambda b: b.transform(b.size, Image.AFFINE, (1, 0, -30, 0, 1, 20)),
    "5 % kleiner": lambda b: b.transform(b.size, Image.AFFINE, (1.05, 0, -20, 0, 1.05, -11), Image.BILINEAR),
    "5 % grösser": lambda b: b.transform(b.size, Image.AFFINE, (0.95, 0, 20, 0, 0.95, 11), Image.BILINEAR),
    "unscharf": lambda b: b.filter(ImageFilter.GaussianBlur(2)),
    "halb so hell": lambda b: ImageEnhance.Brightness(b).enhance(0.55),
    "JPEG grob": lambda b: jpeg(b, 25),
}

for pfad in sys.argv[1:]:
    bild = Image.open(pfad).convert("RGB")
    ist = z.ablesen(bild)
    print(pfad.rsplit("/", 1)[-1], f"abgelesen {ist['bar']:.3f} bar")
    for name, stoeren in STOERUNG.items():
        fehler, weg = [], []
        for i in range(41):
            soll = i / 10
            try:
                fehler.append((z.ablesen(stoeren(versetzen(bild, ist["mitte"], ist["winkel"], winkel_zu(soll))))["bar"] - soll, soll))
            except z.Ungueltig as g:
                weg.append((soll, str(g)))
        gr = max(fehler, key=lambda f: abs(f[0])) if fehler else (0, 0)
        mittel = sum(abs(f) for f, _ in fehler) / max(1, len(fehler))
        print(f"  {name:13} gelesen {len(fehler):2}/41  mittlerer Fehler {mittel:.3f}  grösster {gr[0]:+.3f} bei {gr[1]:.1f}  verworfen: {weg if len(weg) < 6 else [w[0] for w in weg]}")
