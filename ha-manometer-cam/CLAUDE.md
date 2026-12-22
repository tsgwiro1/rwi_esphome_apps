# CLAUDE.md – ha-manometer-cam

Kontext für Claude Code. Projektstand vom 13.12.2026, übernommen aus einem Chat; am 18.12.2026 auf den Aufbau des Repos umgestellt (V0.1.0). Die Regeln im `CLAUDE.md` des Repos gelten auch hier.

## Ziel

Ein fest eingebautes analoges Manometer (Heizungsmanometer, 63 mm, 0 bis 4 bar) in einem dunklen Raum per ESP32 S3 Kamera ablesen und den Druck in Home Assistant verfügbar machen. Langfristig soll die Zeigerstellung direkt auf dem ESP32 S3 ausgewertet und als Sensorwert (bar) gemeldet werden.

## Rahmenbedingungen

- Das Manometer ist eingebaut und kann **nicht getauscht** werden. Es leuchtet nicht selbst.
- Vor dem Manometer sind ca. **40 cm** Platz für Kamera und Licht.
- Beleuchtung: **weisses Licht** (bewusst kein IR, damit das Bild farbig ist; Farbe hilft bei der Zeigererkennung).
- Firmware: **ESPHome**, Integration in Home Assistant über die native API.
- Hardware: NullLab ESP32S3 CAM mit mitgelieferter OV3660 Kamera (am 22.12.2026 in Betrieb genommen). Details in `HARDWARE.md`.

## Arbeitsweise und Stil

- Kommunikation auf **Deutsch**, direkt und verständlich.
- In Fliesstext **keine Bindestriche** verwenden (in Code, Dateinamen und Pinbezeichnungen ist das egal).
- **Ungetestetes oder Unsicheres immer ausdrücklich kennzeichnen.** Nichts als funktionierend darstellen, was nicht auf echter Hardware geprüft wurde.

## Projektstruktur

```
CLAUDE.md                 dieser Kontext
README.md                 Überblick, Pinout, HA Entitäten, Inbetriebnahme, offene Punkte
CHANGELOG.md              Versionen
HARDWARE.md               Board, LEDs, Antenne, Kamera, Optik, Beleuchtung
ha-manometer-cam.yaml     Geräte YAML, Kopie von ~/esphome/ha-manometer-cam.yaml
components/manometer/     ESPHome Komponente, Kopie von ~/esphome/components/manometer
docs/auswertung.md        Zeigerauswertung: Verfahren, Kalibrierung, Ergebnisse
docs/entscheidungen.md    Entscheidungslog und Verworfenes
images/                   Beispielbild eines baugleichen Manometers (nicht die Installation), ohne EXIF
tools/                    Auswertung am Mac (zeiger.py) und Prüfungen (pruefen.py, vergleich.py)
testbilder/               Bilder der Installation, gitignoriert
vendor/                   Herstellerunterlagen, gitignoriert (ohne Lizenz, nur lokal)
```

## Nächste Schritte

1. Halter drucken (Kamera und LED starr zueinander, ca. 17 cm Abstand zum Manometer), Testbilder sammeln.
2. Bei anderem Druck mit der Ablesung von Hand vergleichen, bei 1.15 bar stimmt sie (siehe `docs/auswertung.md`).
