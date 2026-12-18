# Changelog - ha-manometer-cam

Alle nennenswerten Änderungen an diesem Projekt werden in dieser Datei dokumentiert.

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
