# Entscheidungen und offene Punkte

## Entscheidungen

| Datum | Entscheidung | Begründung |
|---|---|---|
| 12.12.2026 | Manometer bleibt, externe Lichtquelle und Kamera | Manometer ist eingebaut und nicht tauschbar |
| 12.12.2026 | ESP32 Kamera mit ESPHome | Integration in bestehendes Home Assistant |
| 13.12.2026 | **Weisslicht statt IR** | Farbbild; Farbe trennt schwarzen Zeiger von rotem Markierzeiger und grünem Sektor |
| 13.12.2026 | NullLab ESP32S3 CAM mit OV3660 bestellt | S3 mit 8 MB PSRAM, günstig; Pinout dokumentiert |
| 13.12.2026 | Zuerst mit mitgelieferter Kamera testen | M12 Modul (6 mm) nur nachbestellen, wenn nötig |
| 13.12.2026 | Montageabstand ca. 17 cm | 40 cm Platz vorhanden; weniger Verzerrung, Platz für seitliches Licht |
| 18.12.2026 | Licht über `capture_delay` und `on_capture_start` / `on_capture_end`, keine Leerlaufbilder | in ESPHome eingebaut, kein eigenes Skript nötig; ohne Leerlaufbilder schaltet nur eine Anforderung das Licht |
| 18.12.2026 | SCCB über eigenen `i2c:` Block | ESPHome 2026.12 meldet `i2c_pins` als veraltet |
| 22.12.2026 | Licht brennt auch während eines Streams | Live Ansicht im dunklen Raum brauchbar; Licht zeigt an, ob die Kamera aufnimmt |
| 22.12.2026 | Stream endet nach 2 min auf dem Gerät | Safari trennt die Bildverbindung beim Schliessen der Ansicht nicht; das Gerät erfährt davon nichts |
| 22.12.2026 | LED Ring WCMCU-2812B-12 an IO47 als Beleuchtung | Licht onboard reicht im Dunkeln nicht; Ring vorhanden, Helligkeit einstellbar, kein MOSFET nötig |

## Verworfen

- **IR Beleuchtung** mit NoIR Modul: unsichtbar, aber nur Graustufen und zusätzliche Hardware.
- **LilyGO T-Camera S3**: kein Blitz, PMU (AXP2101) erschwert ESPHome.
- **"DC2640" Sensor**: unbekannter Sensor, vermutlich nicht vom esp32 camera Treiber unterstützt.
- Weitwinkel (160°/180°): zu starke Verzerrung für Winkelmessung.

Offene Punkte stehen in der [README](../README.md), Abschnitt 5.
