# Zeigerauswertung auf dem ESP32 S3

Status: **am Mac entwickelt und geprüft, auf dem Gerät noch nicht umgesetzt.**
Skripte: `tools/zeiger.py` (Auswertung) und `tools/pruefen.py` (Prüfung).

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

### Kalibrierung (22.12.2026)

| bar | 0 | 0.5 | 1 | 1.5 | 2 | 2.5 | 3 | 3.5 | 4 |
|---|---|---|---|---|---|---|---|---|---|
| Winkel in ° (0 = oben) | -135.3 | -106.2 | -71.1 | -36.0 | -1.6 | 33.0 | 66.5 | 100.8 | 134.8 |

Ab 0.5 bar rund 69° je bar, darunter gestaucht. Eine gleichmässige Skala von 270° läge rund 0.06 bar daneben. Nach der Montage im Halter neu messen.

## Ergebnisse

- **Echte Bilder** (seitliches Licht, Markierzeiger auf 3 bar): 1.145 bis 1.147 bar bei 30, 50, 75 und 100 % Ringlicht. Eine Ablesung von Hand zum Vergleich fehlt noch.
- **Unbrauchbare Bilder** (ohne Licht, Licht onboard, Diffusor, anderes Motiv): alle verworfen.
- **Andere Drücke**, mit künstlich versetztem Zeiger von 0 bis 4 bar in Schritten von 0.1: mittlerer Fehler 0.002 bar, grösster 0.03 bar nahe beim Markierzeiger. Verschobene, 5 % grössere oder kleinere und dunklere Bilder ändern daran wenig. Bei starker Unschärfe werden Bilder ab rund 2.6 bar teilweise verworfen. Das prüft die Erkennung, **nicht** die Kalibrierung.

### Markierzeiger und Schatten

Seitliches Licht wirft vom roten Markierzeiger einen grauen Schatten, der nahe der Spitze fast so dunkel ist wie der schwarze Zeiger. Steht der Markierzeiger auf 2 bar, verwirft die Auswertung die Bilder als nicht eindeutig. Auf 3 bar stört der Schatten nicht. **Der Markierzeiger bleibt darum auf 3 bar.** Rund um 3 bar kann er den schwarzen Zeiger verdecken; dort ist die Ablesung nicht geprüft.

## Umsetzung in ESPHome

ESPHome hat keine eingebaute Zeigerauswertung. Plan:

- **External Component** in C++, die sich als `camera::CameraListener` an der `esp32_camera` anmeldet und in `on_camera_image()` jedes Bild bekommt.
- Der Listener bekommt **JPEG**, auch bei `pixel_format: RGB565`: ESPHome wandelt vorher um, sobald `jpeg_quality` nicht 0 ist. Rohdaten gäbe es nur mit `jpeg_quality: 0`, dann kann Home Assistant das Bild aber nicht mehr anzeigen. Die Komponente dekodiert das JPEG also selbst; die Bibliothek esp32-camera bringt dafür Funktionen mit (`fmt2rgb888`, `jpg2rgb565`). Gelesen in der Quelle von ESPHome 2026.12.1, nicht ausprobiert.
- Mit der Option `window` lässt sich das Bild auf den Bereich des Manometers zuschneiden.
- Ausgabe als `sensor` (bar) plus Diagnosesensoren (Winkel, Kontrast) mit Kapitelnummer 1.x.
- Konfiguration in YAML: Radien, Kalibrierpunkte, Messintervall. Die Mitte sucht das Gerät selbst.
- C++ und `tools/zeiger.py` müssen für dieselben Bilder denselben Wert liefern.

## Alternativen (falls ESPHome zu umständlich wird)

- Eigene Firmware (Arduino / ESP IDF), Ausgabe per MQTT
- AI on the edge device (eigene Firmware, Modelle für Wasserzählerzeiger; Eignung für 270° Manometer unklar)
- Auswertung in Home Assistant (LLM Vision Integration oder OpenCV über AppDaemon / Node RED)
