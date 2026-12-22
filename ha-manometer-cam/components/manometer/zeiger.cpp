#include "zeiger.h"

#include <algorithm>
#include <cmath>

namespace zeiger {

// Plausibilität, gleich wie in tools/zeiger.py
static constexpr float BLATT_MIN = 60;
static constexpr float ZEIGER_MAX = 0.60f;
static constexpr float ABSTAND_MIN = 0.10f;
static constexpr float BREITE_MIN = 3.0f, BREITE_MAX = 14.0f;
static constexpr float BLATT_STREUUNG_MAX = 0.35f;

static constexpr float GRAD = 0.017453292519943295f;

struct Bild {
  const uint8_t *daten;
  int w, h;
  const uint8_t *punkt(int x, int y) const { return this->daten + 3 * (size_t(y) * this->w + x); }
};

static bool ist_rot(const uint8_t *p) { return p[0] > 40 && p[0] > 1.6f * p[1] && p[0] > 1.4f * p[2]; }

static int hellster(const uint8_t *p) { return std::max(p[0], std::max(p[1], p[2])); }

/// Hellster Farbkanal, zwischen vier Punkten interpoliert
static float helligkeit(const Bild &b, float x, float y) {
  const int x0 = int(x), y0 = int(y);
  const float fx = x - x0, fy = y - y0;
  const uint8_t *o = b.punkt(x0, y0), *u = b.punkt(x0, y0 + 1);
  float m = 0;
  for (int c = 0; c < 3; c++) {
    const float oben = o[c] * (1 - fx) + o[c + 3] * fx;
    const float unten = u[c] * (1 - fx) + u[c + 3] * fx;
    m = std::max(m, oben * (1 - fy) + unten * fy);
  }
  return m;
}

/// Rote Scheibe, die ringsum von hellem Zifferblatt umgeben ist
static bool finde_nabe(const Bild &b, const Einstellungen &e, uint16_t *summe, float &mx, float &my) {
  const int hw = b.w / 2, hh = b.h / 2, breite = hw + 1;
  // Die Tabelle darf überlaufen: Gerechnet werden nur Differenzen kleiner Felder
  std::fill(summe, summe + breite, 0);
  for (int y = 0; y < hh; y++) {
    uint16_t zeile = 0;
    const uint16_t *vor = summe + size_t(y) * breite;
    uint16_t *neu = summe + size_t(y + 1) * breite;
    neu[0] = 0;
    for (int x = 0; x < hw; x++) {
      zeile += ist_rot(b.punkt(2 * x, 2 * y));
      neu[x + 1] = vor[x + 1] + zeile;
    }
  }
  const int k = e.nabe_radius * 7 / 10 / 2;
  const int rand = e.ring_aussen + 4;
  const int abstand = (e.nabe_radius + e.ring_aussen + 30) / 2;  // 75 px bei den Vorgaben
  float beste = -1;
  int bx = 0, by = 0;
  for (int y = rand; y < b.h - rand; y += 4) {
    for (int x = rand; x < b.w - rand; x += 4) {
      const int u = x / 2, v = y / 2;
      const uint16_t *o = summe + size_t(v - k) * breite, *n = summe + size_t(v + k) * breite;
      const uint16_t anzahl = n[u + k] - o[u + k] - n[u - k] + o[u - k];
      const float anteil = float(anzahl) / (4 * k * k);
      if (anteil < 0.7f)
        continue;
      int hell[24];
      for (int a = 0; a < 24; a++) {
        const float w = a * 15 * GRAD;
        hell[a] = hellster(b.punkt(int(x + abstand * std::sin(w)), int(y - abstand * std::cos(w))));
      }
      std::sort(hell, hell + 24);
      const float guete = anteil * hell[6];
      if (guete > beste) {
        beste = guete;
        bx = x;
        by = y;
      }
    }
  }
  if (beste < 0)
    return false;
  mx = bx;
  my = by;
  const int r = e.nabe_radius;
  for (int i = 0; i < 4; i++) {
    int sx = 0, sy = 0, n = 0;
    for (int y = int(my) - r; y <= int(my) + r; y++) {
      for (int x = int(mx) - r; x <= int(mx) + r; x++) {
        if ((x - mx) * (x - mx) + (y - my) * (y - my) <= r * r && ist_rot(b.punkt(x, y))) {
          sx += x;
          sy += y;
          n++;
        }
      }
    }
    if (n == 0)
      return false;
    mx = float(sx) / n;
    my = float(sy) / n;
  }
  // Der Schwerpunkt kann über den Suchbereich hinaus wandern
  return mx >= rand && my >= rand && mx < b.w - rand && my < b.h - rand;
}

const char *ablesen(const uint8_t *rgb, int w, int h, const Einstellungen &e, uint16_t *summe, Speicher &sp,
                    Ergebnis &erg) {
  const Bild b{rgb, w, h};
  if (!finde_nabe(b, e, summe, erg.x, erg.y))
    return "Nabe nicht gefunden";

  for (int i = 0; i < PUNKTE; i++) {
    const float a = (-WINKEL_MAX + i * SCHRITT) * GRAD;
    const float s = std::sin(a), c = std::cos(a);
    float v = 0;
    int n = 0;
    for (int r = e.ring_innen; r <= e.ring_aussen; r += 2, n++)
      v += helligkeit(b, erg.x + r * s, erg.y - r * c);
    sp.profil[i] = sp.sortiert[i] = v / n;
  }
  std::sort(sp.sortiert, sp.sortiert + PUNKTE);
  erg.blatt = sp.sortiert[int(0.7f * PUNKTE)];
  if (erg.blatt < BLATT_MIN)
    return "Bild zu dunkel";
  erg.streuung = (sp.sortiert[int(0.95f * PUNKTE)] - sp.sortiert[int(0.3f * PUNKTE)]) / erg.blatt;
  if (erg.streuung > BLATT_STREUUNG_MAX)
    return "Blatt ungleich hell";

  float *rel = sp.profil;
  int i0 = 0;
  for (int i = 0; i < PUNKTE; i++) {
    rel[i] /= erg.blatt;
    if (rel[i] < rel[i0])
      i0 = i;
  }
  erg.zeiger = rel[i0];
  if (erg.zeiger > ZEIGER_MAX)
    return "kein Zeiger erkennbar";

  const float grenze = (1 + erg.zeiger) / 2;
  int li = i0, re = i0;
  while (li > 0 && rel[li - 1] < grenze)
    li--;
  while (re < PUNKTE - 1 && rel[re + 1] < grenze)
    re++;
  erg.breite = (re - li + 1) * SCHRITT;
  if (erg.breite < BREITE_MIN || erg.breite > BREITE_MAX)
    return "Zeigerbreite unplausibel";

  const int luecke = int(6 / SCHRITT);
  erg.zweite = 9;
  for (int i = 0; i < PUNKTE; i++) {
    if (i < li - luecke || i >= re + luecke)
      erg.zweite = std::min(erg.zweite, rel[i]);
  }
  if (erg.zweite - erg.zeiger < ABSTAND_MIN)
    return "Zeiger nicht eindeutig";

  float sg = 0, sw = 0;
  for (int i = li; i <= re; i++) {
    const float g = grenze - rel[i];
    sg += g;
    sw += g * (-WINKEL_MAX + i * SCHRITT);
  }
  erg.winkel = sw / sg;

  const auto &sk = e.skala;
  if (sk.size() < 2 || erg.winkel < sk.front().first - 3 || erg.winkel > sk.back().first + 3)
    return "Zeiger ausserhalb der Skala";
  size_t i = 1;
  while (i < sk.size() - 1 && erg.winkel > sk[i].first)
    i++;
  const auto &p0 = sk[i - 1], &p1 = sk[i];
  erg.bar = std::max(0.0f, p0.second + (erg.winkel - p0.first) / (p1.first - p0.first) * (p1.second - p0.second));
  return nullptr;
}

}  // namespace zeiger
