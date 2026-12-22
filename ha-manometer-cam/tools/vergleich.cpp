// Liest rohe RGB-Bilder (800x600) von stdin und gibt je Bild eine Zeile aus.
// Gebaut und aufgerufen von vergleich.py.
#include <cstdio>
#include <vector>

#include "zeiger.h"

int main(int argc, char **argv) {
  const int w = 800, h = 600;
  zeiger::Einstellungen e;
  for (int i = 1; i + 1 < argc; i += 2)
    e.skala.emplace_back(atof(argv[i]), atof(argv[i + 1]));
  std::vector<uint8_t> rgb(w * h * 3);
  std::vector<uint16_t> summe(zeiger::summe_groesse(w, h));
  static zeiger::Speicher sp;
  while (fread(rgb.data(), 1, rgb.size(), stdin) == rgb.size()) {
    zeiger::Ergebnis r;
    const char *grund = zeiger::ablesen(rgb.data(), w, h, e, summe.data(), sp, r);
    printf("%.4f;%s\n", r.bar, grund ? grund : "OK");
  }
}
