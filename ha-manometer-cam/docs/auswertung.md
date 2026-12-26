# Zeigerauswertung auf dem ESP32 S3

Status: **läuft auf dem Gerät.** In der festen Montage meldet es 1.14 bar, von Hand abgelesen sind es 1.15 bis 1.16 bar.

## Das Manometer

Watts Heizungsmanometer, 63 mm, praktisch identisch mit `images/beispiel-manometer-watts-0-4bar.jpg` (das Foto zeigt **nicht** die echte Installation).

- Skala **0 bis 4 bar** über ca. **270°** (0 unten links, 4 unten rechts)
- **Schwarzer Zeiger** = Istdruck, mit breitem **Gegengewicht** auf der Gegenseite
- **Roter Markierzeiger**, von Hand über den roten Knopf oben verstellbar
- **Grüner Sektor** um den Drehpunkt
- Weisses Zifferblatt, Chromring und Glas (spiegeln)
- 1° entspricht ca. 0.015 bar

## Verfahren: radiales Abtasten

Kamera, Manometer und Licht sind fest montiert. Klassische Bildauswertung reicht, kein neuronales Netz nötig.

1. **Nabe suchen:** rote Scheibe, die ringsum von hellem Zifferblatt umgeben ist. Ihr Schwerpunkt ist die Mitte; ein verschobenes Bild stört also nicht.
2. **Abtasten** nahe der Zeigerspitze: Kreise von 86 bis 100 px, alle 0.5°, gemittelt über die Radien.
3. **Farbkriterium:** Es zählt der hellste Farbkanal. Schwarz ist in allen Kanälen dunkel, Rot und Grün nicht.
4. **Zeiger** = dunkelste Stelle relativ zum Blatt; der Winkel ist der gewichtete Schwerpunkt auf halber Tiefe.
5. **Umrechnen** über die Winkel der neun Hauptstriche, dazwischen linear.
6. **Verwerfen**, wenn die Nabe fehlt, das Blatt zu dunkel oder ungleich hell ist, der Zeiger zu hell, zu schmal oder zu breit ist oder eine zweite Stelle fast gleich dunkel ist.

### Kalibrierung (26.12.2026, feste Montage)

| bar | 0 | 0.5 | 1 | 1.5 | 2 | 2.5 | 3 | 3.5 | 4 |
|---|---|---|---|---|---|---|---|---|---|
| Winkel in ° (0 = oben) | -138.2 | -108.4 | -72.5 | -37.2 | -2.4 | 31.2 | 64.2 | 97.1 | 130.4 |

Ab 0.5 bar 66 bis 72° je bar, darunter gestaucht. Der Strich bei 3 bar liegt unter dem Markierzeiger; sein Winkel ist der des Markierzeigers und passt zur Mitte der Nachbarstriche. Nach jeder Änderung an Kamera oder Manometer neu messen.

## Ergebnisse

- **Nach der festen Montage** (26.12.2026, Ring 100 %): zwei Bilder, am Mac 1.140 und 1.142 bar, auf dem Gerät 1.14 bar. Von Hand abgelesen: 1.15 bis 1.16 bar. Der Unterschied von 0.01 bis 0.02 bar entspricht rund 1° am Zeiger und liegt in der Genauigkeit der Ablesung von Auge; die Kalibrierung bleibt darum. Das Manometer ist 5 % grösser im Bild, die Radien passen weiterhin.
- **Echte Bilder vor der Montage**, mit den damaligen Winkeln (seitliches Licht, Markierzeiger auf 3 bar): 1.145 bis 1.147 bar bei 30, 50, 75 und 100 % Ringlicht. Von Hand abgelesen: 1.15 bar.
- **Auf dem Gerät:** sechs Bilder aus zwei Messungen, 1.152 bis 1.155 bar. Je Bild 460 ms zum Dekodieren und 80 ms zum Auswerten; so lange steht die übrige Firmware.
- **Unbrauchbare Bilder** (ohne Licht, Licht onboard, Diffusor, anderes Motiv): alle verworfen.
- **Andere Drücke**, mit künstlich versetztem Zeiger von 0 bis 4 bar in Schritten von 0.1: mittlerer Fehler 0.002 bar, grösster 0.03 bar nahe beim Markierzeiger. Verschobene, 5 % grössere oder kleinere und dunklere Bilder ändern daran wenig. Bei starker Unschärfe werden Bilder ab rund 2.6 bar teilweise verworfen. Das prüft die Erkennung, **nicht** die Kalibrierung.

### Markierzeiger und Schatten

Seitliches Licht wirft vom roten Markierzeiger einen grauen Schatten, der nahe der Spitze fast so dunkel ist wie der schwarze Zeiger. Steht der Markierzeiger auf 2 bar, verwirft die Auswertung die Bilder als nicht eindeutig. Auf 3 bar stört der Schatten nicht. **Der Markierzeiger bleibt darum auf 3 bar.** Rund um 3 bar kann er den schwarzen Zeiger verdecken; dort ist die Ablesung nicht geprüft.

## Umsetzung in ESPHome

Komponente `components/manometer`:

- `zeiger.cpp`: die Auswertung, ohne Abhängigkeit von ESPHome
- `manometer.cpp`: Messablauf, Dekodieren und Sensoren

Die Kamera liefert **JPEG**. Die Komponente dekodiert es mit `fmt2rgb888` aus der Bibliothek esp32-camera in den PSRAM (1.4 MB bei 800x600, einmal geholt und behalten). Sie fordert ihre Bilder als `WEB_REQUESTER` an, diese gibt die API nicht an Home Assistant weiter. Radien, Kalibrierpunkte und Messabstand stehen in der Geräte YAML.

## Prüfen am Mac

| Skript | Zweck |
|---|---|
| `tools/zeiger.py` | liest den Druck aus Bildern ab |
| `tools/pruefen.py` | prüft andere Drücke mit künstlich versetztem Zeiger |
| `tools/vergleich.py` | baut `zeiger.cpp` am Mac und vergleicht es mit `zeiger.py` |

Beide Fassungen müssen für dieselben Bilder denselben Wert liefern. Stand 26.12.2026: 198 Bilder, davon 176 lesbar, keine Abweichung, grösster Unterschied 0.0008 bar.

## Alternativen (falls ESPHome zu umständlich wird)

- Eigene Firmware (Arduino / ESP IDF), Ausgabe per MQTT
- AI on the edge device (eigene Firmware, Modelle für Wasserzählerzeiger; Eignung für 270° Manometer unklar)
- Auswertung in Home Assistant (LLM Vision Integration oder OpenCV über AppDaemon / Node RED)
