# Zeigerauswertung auf dem ESP32 S3

Status: **Konzept.** Auf dem Gerät ist nichts davon implementiert. Das radiale
Abtasten ist am PC mit den ersten Bildern der Installation erprobt.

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

1. Drehpunkt des Zeigers im Bild einmalig festlegen (konfigurierbar), optional pro Bild nachführen.
2. Auf Kreisen um den Drehpunkt die Pixel in kleinen Winkelschritten abtasten (z. B. 0.5°).
   - Radius **ausserhalb** von grünem Sektor und Gegengewicht, **innerhalb** der Skalenstriche: etwa 70 bis 85 % des Zifferblattradius.
   - Über mehrere Radien mitteln, damit Skalenzahlen und Striche weniger stören.
3. **Farbkriterium:** Den schwarzen Zeiger erkennt man daran, dass er in **allen** Farbkanälen dunkel ist (z. B. max(R,G,B) minimal). Der rote Markierzeiger ist im Rotkanal hell, der grüne Sektor im Grünkanal, beide fallen dadurch heraus.
4. Winkel der dunkelsten Stelle bestimmen, ggf. mit Interpolation zwischen Nachbarwerten.
5. Winkel über eine Kalibriertabelle (2 bis 3 Punkte, besser mehr) linear oder stückweise linear in bar umrechnen.
6. **Plausibilität:** Wenn der Kontrast zwischen dunkelster Stelle und Mittelwert zu gering ist, Wert verwerfen (z. B. Licht aus, Spiegelung).

Rechenaufwand: Ein Bild in 320x240 oder 800x600 und einige hundert Abtastpunkte sind für den S3 unkritisch.

## Erste Ergebnisse (22.12.2026)

Bilder 800x600 aus 20 cm Abstand im dunklen Raum, Zifferblatt rund 290 px.

- Der Zeigerwinkel stimmt bei 10, 30 und 50 % Ringlicht auf 0.2° überein.
- Als Radius taugen dort 70 bis 92 px um den Drehpunkt.
- Mit einer ideal gleichmässigen Skala von 270° liegt der Wert rund 0.06 bar
  daneben. Also gegen die sichtbaren Skalenstriche kalibrieren, mit mindestens
  einem Punkt je bar.
- **Schatten:** Seitliches Licht wirft vom roten Markierzeiger einen grauen
  Schatten auf die Skala, im Test bei rund 1.9 bar. Er ist in allen Farbkanälen
  dunkel und erfüllt das Farbkriterium. Mit seitlichem Licht lässt er sich nicht
  vermeiden, aber unterscheiden: Bei 70 bis 92 px hat der Zeiger rund 53 % der
  Blatthelligkeit und 5.5° Breite, der Schatten 65 % und 10°. Weiter innen (50
  bis 85 px) sind beide fast gleich dunkel. Neben Dunkelheit also auch die Breite
  prüfen.
- Steht der schwarze Zeiger nahe beim Markierzeiger oder dahinter, ist die
  Ablesung unsicher (nicht getestet). Abhilfe: den Markierzeiger von Hand aus dem
  üblichen Druckbereich drehen, sein Schatten wandert mit.

## Umsetzung in ESPHome

ESPHome hat keine eingebaute Zeigerauswertung. Plan:

- **External Component** in C++, die sich als `camera::CameraListener` an der `esp32_camera` anmeldet und in `on_camera_image()` jedes Bild bekommt.
- Der Listener bekommt **JPEG**, auch bei `pixel_format: RGB565`: ESPHome wandelt vorher um, sobald `jpeg_quality` nicht 0 ist. Rohdaten gäbe es nur mit `jpeg_quality: 0`, dann kann Home Assistant das Bild aber nicht mehr anzeigen. Die Komponente dekodiert das JPEG also selbst; die Bibliothek esp32-camera bringt dafür Funktionen mit (`fmt2rgb888`, `jpg2rgb565`). Gelesen in der Quelle von ESPHome 2026.12.1, nicht ausprobiert.
- Mit der Option `window` lässt sich das Bild auf den Bereich des Manometers zuschneiden.
- Ausgabe als `sensor` (bar) plus Diagnosesensoren (Winkel, Kontrast) mit Kapitelnummer 1.x.
- Konfiguration in YAML: Drehpunkt x/y, Radien, Kalibrierpunkte.

## Alternativen (falls ESPHome zu umständlich wird)

- Eigene Firmware (Arduino / ESP IDF), Ausgabe per MQTT
- AI on the edge device (eigene Firmware, Modelle für Wasserzählerzeiger; Eignung für 270° Manometer unklar)
- Auswertung in Home Assistant (LLM Vision Integration oder OpenCV über AppDaemon / Node RED)

## Entwicklungsidee

Zuerst den Algorithmus in Python/OpenCV mit echten Testbildern der Installation entwickeln und Parameter finden, danach nach C++ portieren. Das Beispielbild in `images/` taugt für erste Versuche.
