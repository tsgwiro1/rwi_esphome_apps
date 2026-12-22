#!/usr/bin/env python3
"""Zeigerauswertung am Mac, Vorlage für die Komponente auf dem ESP32.

Aufruf: zeiger.py bild.jpg [...]   (braucht Pillow)

Bewusst ohne numpy und OpenCV: nur Schleifen und Rechnungen, die sich eins zu
eins nach C++ übertragen lassen.
"""
import math
import sys

from PIL import Image

# Geometrie in Pixeln bei 800x600 und rund 20 cm Abstand
NABE_RADIUS = 20          # rote Nabe in der Mitte
RING_INNEN = 86           # Bereich nahe der Zeigerspitze
RING_AUSSEN = 100
SCHRITT = 0.5             # Winkelschritt in Grad
WINKEL_MAX = 145          # 0 Grad ist oben, im Uhrzeigersinn positiv

# Kalibrierung: Winkel der Hauptstriche, gemessen am 22.12.2026
SKALA = [(-135.25, 0.0), (-106.2, 0.5), (-71.1, 1.0), (-36.0, 1.5), (-1.6, 2.0),
         (33.0, 2.5), (66.5, 3.0), (100.75, 3.5), (134.75, 4.0)]

# Plausibilität
BLATT_MIN = 60            # Helligkeit des Zifferblatts, 0 bis 255
ZEIGER_MAX = 0.60         # Zeiger höchstens so hell, relativ zum Blatt
ABSTAND_MIN = 0.10        # so viel dunkler als die zweitdunkelste Stelle
BREITE_MIN, BREITE_MAX = 3.0, 14.0
BLATT_STREUUNG_MAX = 0.35  # ungleiche Helligkeit, etwa durch Spiegelung


class Ungueltig(Exception):
    pass


def ist_rot(r, g, b):
    return r > 40 and r > 1.6 * g and r > 1.4 * b


def finde_nabe(px, w, h):
    """Rote Scheibe, die ringsum von hellem Zifferblatt umgeben ist."""
    # Summentabelle der roten Punkte in halber Auflösung
    hw, hh = w // 2, h // 2
    summe = [[0] * (hw + 1) for _ in range(hh + 1)]
    for y in range(hh):
        zeile = 0
        for x in range(hw):
            zeile += ist_rot(*px[2 * x, 2 * y])
            summe[y + 1][x + 1] = summe[y][x + 1] + zeile
    k = NABE_RADIUS * 7 // 10 // 2      # Quadrat innerhalb der Scheibe
    rand = RING_AUSSEN + 4
    beste = None
    for y in range(rand, h - rand, 4):
        for x in range(rand, w - rand, 4):
            u, v = x // 2, y // 2
            n = summe[v + k][u + k] - summe[v - k][u + k] - summe[v + k][u - k] + summe[v - k][u - k]
            anteil = n / (4 * k * k)
            if anteil < 0.7:
                continue
            hell = sorted(max(px[int(x + 75 * math.sin(a * math.pi / 12)), int(y - 75 * math.cos(a * math.pi / 12))])
                          for a in range(24))
            # unteres Viertel: rund um die Nabe muss es fast überall hell sein
            guete = anteil * hell[6]
            if beste is None or guete > beste[0]:
                beste = (guete, x, y)
    if beste is None:
        raise Ungueltig("Nabe nicht gefunden")
    _, x, y = beste
    for _ in range(4):                  # Schwerpunkt nachziehen
        sx = sy = n = 0
        for yy in range(int(y) - NABE_RADIUS, int(y) + NABE_RADIUS + 1):
            for xx in range(int(x) - NABE_RADIUS, int(x) + NABE_RADIUS + 1):
                if (xx - x) ** 2 + (yy - y) ** 2 <= NABE_RADIUS ** 2 and ist_rot(*px[xx, yy]):
                    sx += xx
                    sy += yy
                    n += 1
        if not n:
            raise Ungueltig("Nabe nicht gefunden")
        x, y = sx / n, sy / n
    return x, y


def helligkeit(px, x, y):
    """Hellster Farbkanal, zwischen vier Punkten interpoliert.

    Schwarz ist in allen Kanälen dunkel, Rot und Grün sind es nicht."""
    x0, y0 = int(x), int(y)
    fx, fy = x - x0, y - y0
    werte = []
    for c in range(3):
        oben = px[x0, y0][c] * (1 - fx) + px[x0 + 1, y0][c] * fx
        unten = px[x0, y0 + 1][c] * (1 - fx) + px[x0 + 1, y0 + 1][c] * fx
        werte.append(oben * (1 - fy) + unten * fy)
    return max(werte)


def umrechnen(winkel):
    if not SKALA[0][0] - 3 <= winkel <= SKALA[-1][0] + 3:
        raise Ungueltig(f"Zeiger ausserhalb der Skala ({winkel:.0f} Grad)")
    for (a0, b0), (a1, b1) in zip(SKALA, SKALA[1:]):
        if winkel <= a1 or a1 == SKALA[-1][0]:
            return max(0.0, b0 + (winkel - a0) / (a1 - a0) * (b1 - b0))


def ablesen(bild, mitte=None):
    px = bild.load()
    w, h = bild.size
    x, y = mitte or finde_nabe(px, w, h)
    n = int(2 * WINKEL_MAX / SCHRITT) + 1
    profil = []
    for i in range(n):
        a = math.radians(-WINKEL_MAX + i * SCHRITT)
        s, c = math.sin(a), math.cos(a)
        radien = range(RING_INNEN, RING_AUSSEN + 1, 2)
        profil.append(sum(helligkeit(px, x + r * s, y - r * c) for r in radien) / len(radien))
    sortiert = sorted(profil)
    blatt = sortiert[int(0.7 * n)]
    if blatt < BLATT_MIN:
        raise Ungueltig(f"zu dunkel (Blatt {blatt:.0f})")
    streuung = (sortiert[int(0.95 * n)] - sortiert[int(0.3 * n)]) / blatt
    if streuung > BLATT_STREUUNG_MAX:
        raise Ungueltig(f"Blatt ungleich hell ({streuung:.2f})")
    rel = [v / blatt for v in profil]
    i0 = min(range(n), key=lambda i: rel[i])
    if rel[i0] > ZEIGER_MAX:
        raise Ungueltig(f"kein Zeiger erkennbar ({rel[i0]:.2f})")
    grenze = (1 + rel[i0]) / 2          # halbe Tiefe
    li = re = i0
    while li > 0 and rel[li - 1] < grenze:
        li -= 1
    while re < n - 1 and rel[re + 1] < grenze:
        re += 1
    breite = (re - li + 1) * SCHRITT
    if not BREITE_MIN <= breite <= BREITE_MAX:
        raise Ungueltig(f"Zeigerbreite {breite:.1f} Grad")
    luecke = int(6 / SCHRITT)
    zweite = min(rel[:max(0, li - luecke)] + rel[re + luecke:])
    if zweite - rel[i0] < ABSTAND_MIN:
        raise Ungueltig(f"nicht eindeutig ({rel[i0]:.2f} gegen {zweite:.2f})")
    gewicht = [grenze - rel[i] for i in range(li, re + 1)]
    winkel = sum(g * (-WINKEL_MAX + i * SCHRITT) for g, i in zip(gewicht, range(li, re + 1))) / sum(gewicht)
    return {"bar": umrechnen(winkel), "winkel": winkel, "zeiger": rel[i0], "zweite": zweite,
            "breite": breite, "blatt": blatt, "streuung": streuung, "mitte": (x, y)}


if __name__ == "__main__":
    for pfad in sys.argv[1:]:
        name = pfad.rsplit("/", 1)[-1]
        try:
            e = ablesen(Image.open(pfad).convert("RGB"))
            print(f"{name:24} {e['bar']:.3f} bar  Winkel {e['winkel']:6.1f}  Zeiger {e['zeiger']:.2f}  zweite {e['zweite']:.2f}  "
                  f"Breite {e['breite']:4.1f}  Blatt {e['blatt']:3.0f}  Streuung {e['streuung']:.2f}  Mitte {e['mitte'][0]:.1f}/{e['mitte'][1]:.1f}")
        except Ungueltig as grund:
            print(f"{name:24} verworfen: {grund}")
