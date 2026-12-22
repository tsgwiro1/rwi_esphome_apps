#pragma once
// Zeigerauswertung ohne Abhängigkeit von ESPHome, damit sie sich am Mac gegen
// tools/zeiger.py prüfen lässt. Beide müssen dieselben Werte liefern.

#include <cstddef>
#include <cstdint>
#include <utility>
#include <vector>

namespace zeiger {

struct Einstellungen {
  // Geometrie in Pixeln
  int nabe_radius{20};
  int ring_innen{86};
  int ring_aussen{100};
  // Winkel in Grad (0 = oben, im Uhrzeigersinn) und Druck in bar, aufsteigend
  std::vector<std::pair<float, float>> skala;
};

struct Ergebnis {
  float bar{0}, winkel{0};
  float zeiger{0}, zweite{0};  // Helligkeit relativ zum Blatt
  float breite{0}, blatt{0}, streuung{0};
  float x{0}, y{0};
};

static constexpr float SCHRITT = 0.5f;
static constexpr int WINKEL_MAX = 145;
static constexpr int PUNKTE = 2 * WINKEL_MAX * 2 + 1;

/// Arbeitsspeicher, zu gross für den Stack
struct Speicher {
  float profil[PUNKTE];
  float sortiert[PUNKTE];
};

/// Grösse der Summentabelle in Einträgen
inline size_t summe_groesse(int w, int h) { return size_t(w / 2 + 1) * size_t(h / 2 + 1); }

/// Liest den Druck aus einem RGB-Bild (3 Byte je Punkt, R zuerst).
/// Gibt nullptr zurück, wenn die Ablesung gültig ist, sonst den Grund.
const char *ablesen(const uint8_t *rgb, int w, int h, const Einstellungen &e, uint16_t *summe, Speicher &sp,
                    Ergebnis &erg);

}  // namespace zeiger
