# Changelog - ha-manometer-cam

Alle nennenswerten Änderungen an diesem Projekt werden in dieser Datei dokumentiert.

## [0.3.1] - 2026-12-26

### Kalibrierung für die feste Montage

* **Winkel der Skalenstriche neu gemessen.** Kamera und LED Ring sind fest
  montiert, die Skala steht im Bild 1 bis 4° weiter links als zuvor. Mit den
  alten Winkeln lag der Druck bei 1.1 bar um 0.02 bar zu tief, bei 4 bar wären
  es gerechnet 0.06 bar.

Am Gerät geprüft: erste Messung nach dem Update 1.14 bar, wie am Mac gerechnet.

## [0.3.0] - 2026-12-22

### Zeigerauswertung auf dem Gerät

* **Druck in bar** als Sensor, abgelesen aus der Zeigerstellung. Die neue
  Komponente `manometer` nimmt je Messung drei Bilder auf und meldet den
  mittleren Wert.
* **Messabstand** von 1 bis 120 min einstellbar, Vorgabe 15 min. Der Knopf
  «Jetzt messen» löst sofort eine Messung aus.
* **Diagnose:** Zeigerwinkel, Zeigerkontrast und Ergebnis der letzten Ablesung.
  Unsichere Bilder werden verworfen; nach drei ungültigen Messungen in Folge
  ist der Druck «unbekannt».

Am Manometer getestet: drei Messungen mit demselben Wert, einzelne Bilder
weichen höchstens 0.003 bar voneinander ab.

## [0.2.0] - 2026-12-22

### LED Ring als Beleuchtung

* **LED Ring WCMCU-2812B-12** (zwölf WS2812B) an IO47. Er brennt wie das Licht
  onboard nur, während die Kamera aufnimmt.
* **Lichtquelle wählbar** über die Schalter «Licht Ring» und «Licht onboard»,
  Helligkeit des Rings über «Licht Ring Helligkeit» (0 bis 100 %). Änderungen
  wirken auch während eines Streams.
* **Vorgabe:** Ring allein mit 50 %. Das Licht onboard reicht im Dunkeln nicht
  und spiegelt sich im Glas.

Im dunklen Raum am Manometer getestet: Zeiger, Zahlen und Skalenstriche sind
lesbar.

## [0.1.2] - 2026-12-22

### Kamera nach Neustart verfügbar, Bild nicht mehr gespiegelt

* **Erstes Bild nach dem Verbinden:** Home Assistant führt die Kamera nach jedem
  Verbindungsaufbau als «nicht verfügbar», bis ein Bild ankommt. Ohne
  Leerlaufbilder kam keines. Das Gerät schickt jetzt 5 s nach dem Verbinden
  eines.
* **Spiegelung behoben:** `vertical_flip: false`. Mit der Vorgabe von ESPHome
  stand das Bild gespiegelt, eine Skala liefe darin rückwärts.

## [0.1.1] - 2026-12-22

### Licht brennt auch im Stream

* **Stream mit Licht:** `on_stream_start` und `on_stream_stop` schalten das
  Licht onboard ein und aus. Bisher blieb es im Stream dunkel, weil ESPHome
  `capture_delay` und `on_capture_*` nur bei Einzelbildern anwendet.
* Das Licht zeigt damit an, ob die Kamera gerade aufnimmt.
* **Zeitgrenze für den Stream:** Nach `stream_max` (2 min) beendet das Gerät
  einen Stream selbst. Safari hält ihn sonst offen, wenn die Ansicht in Home
  Assistant schon geschlossen ist.

Am Board geprüft: Kamera, PSRAM, WLAN sowie das Licht bei Einzelbild, Stream und
beim Streamstart während eines Einzelbilds. Vor dem Manometer noch nicht
getestet.

## [0.1.0] - 2026-12-18

### Vorbereitung: Kamerabild mit Licht

* **Plattform:** NullLab ESP32S3 CAM mit OV3660, `board: esp32-s3-devkitc-1`,
  ESP IDF, 8 MB Flash, Octal PSRAM.
* **Kamera** `esp32_camera` mit 800 x 600, SCCB über einen eigenen `i2c:`
  Block statt `i2c_pins`.
* **Licht nur bei Aufnahme:** Jede Bildanforderung schaltet das Licht onboard
  ein, wartet `blitz_vorlauf` (1 s) und schaltet es nach dem Bild wieder aus.
  Keine Leerlaufbilder.
* **Status LED** an GPIO2.
* Packages `common/diagnostics.yaml` und `common/ota.yaml`.

Kompiliert mit ESPHome 2026.12.1, auf Hardware ungetestet.
