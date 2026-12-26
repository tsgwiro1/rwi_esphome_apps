# Hardware – ha-manometer-cam

Die GPIO-Übersicht steht in Abschnitt 2 der [README](README.md). Am Board
geprüft sind Flash, PSRAM, Kamera, WLAN und Licht onboard; die übrigen Angaben
stammen aus den Herstellerunterlagen.

## 1. Übersicht

**NullLab ESP32S3 CAM** mit mitgelieferter OV3660, gekauft auf
[AliExpress](https://de.aliexpress.com/item/1005012152960719.html) (Variante
«with camera»). Herstellerunterlagen mit Schaltplan V1.0 vom 03.11.2025, Pinout
und Massen: [github.com/nulllaborg/esp32s3-cam](https://github.com/nulllaborg/esp32s3-cam/tree/eb06132)
(Commit `eb06132`, ohne Lizenzangabe, darum hier nur verlinkt).

* SoC ESP32 S3R8, zwei Kerne mit 240 MHz
* **8 MB Flash**, **8 MB Octal PSRAM**
* USB C am nativen USB (GPIO19 D−, GPIO20 D+), Taster Reset und Boot, microSD,
  PH2.0 Akkuanschluss mit Ladeschaltung
* Platine 30.4 x 38.4 mm, Befestigungslöcher 24 x 32 mm; 3D Modell im
  Hersteller Repo unter Release V0.0.1
* Kamerapins wie bei Freenove ESP32 S3 CAM und ESP32 S3 EYE

## 2. Speisung

Über USB C, 5 V. Der Akkuanschluss bleibt frei.

## 3. Peripherie

### Kamera

DVP 8 Bit, FPC 24 Pin. RESET hängt an einem RC Glied (R9 5.1 kΩ, C30), PWDN
über 1 kΩ fest an GND; beide haben keinen GPIO. Die Kamera bekommt 2.8 V
(ME6206A28) und 1.2 V (XC6206P122) von der Platine. Laut Hersteller laufen
OV3660 und OV2640.

### Licht onboard

Zwei weisse LEDs (D2, D3), je über einen S8050 gegen GND geschaltet, die Basen
über 10 kΩ an GPIO3.

### Status LED

Gelbgrün (D5) über 1 kΩ an GPIO2.

### Freie Anschlüsse

* **J2, PH2.0 4 Pin: IO48, IO47, 5 V, GND.** Im Schaltplan als NC markiert, der
  Stecker ist möglicherweise nicht bestückt. Hier kommt der LED Ring dran,
  siehe Abschnitt 8.
* Stiftleisten: GPIO0 (Boot, Strapping), 1, 14, 47, 48, 41, 42, 43 (TX), 44
  (RX), 46 (Strapping), RST, 5 V, 3V3, GND.
* microSD (SDMMC 1 Bit): CMD GPIO38, CLK GPIO39, DAT0 GPIO40. Unbenutzt.

## 4. Modifikationen

**Antenne:** Ab Werk ist die Chipantenne aktiv. Für die U.FL Buchse wird der
0 Ω Widerstand neben der Buchse umgelötet (Bild «Antenna Switching» in den
Herstellerunterlagen). Ein Käufer berichtet von sehr schwachem WLAN mit der
Chipantenne. Erst umlöten, wenn der Empfang am Einbauort nicht reicht.

## 5. Elektrische Besonderheiten

* **Licht onboard:** Die LEDs hängen laut Schaltplan mit je 2 kΩ
  Vorwiderstand (R21, R22) an 3.3 V. Sie leuchten gut sichtbar, reichen im
  Dunkeln für das Manometer aber nicht und spiegeln sich im Glas.
* **GPIO3 ist ein Strapping Pin.** Er wählt die JTAG Quelle, aber nur bei
  gesetztem eFuse. In der YAML deshalb `ignore_strapping_warning`.
* IO45 hängt an einem Spannungsteiler 470 kΩ / 470 kΩ vom Akku. GPIO45 ist auf
  dem S3 kein ADC Pin; für dieses Gerät ohne Belang.

## 6. Abgleich mit der Firmware

| Signal | GPIO | ID in der YAML | Besonderheit |
| :--- | :---: | :--- | :--- |
| Kamera SCCB SDA / SCL | 4 / 5 | `kamera_bus` | eigener `i2c:` Block, 100 kHz |
| Kamera XCLK | 15 | `esp32_camera` | 20 MHz |
| Licht onboard | 3 | `licht_onboard` | an, solange die Kamera aufnimmt (Einzelbild oder Stream) |
| LED Ring Daten | 47 | `licht_ring` | WS2812B, GRB, ohne Gammakorrektur |
| Status LED | 2 | `status_led` | |

## 7. Kamera und Optik

### Mitgelieferte OV3660

* 3 MP (2048 x 1536), Sensor 1/5", rund 2.9 mm breit
* Bildwinkel unbekannt, angenommen rund 66°
* Linse eingeklebt und ab Werk auf grössere Distanz fokussiert: auf Tischdistanz
  scharf, bei 20 cm leicht unscharf. Mit dem LED Ring sind Zahlen und
  Skalenstriche trotzdem lesbar, nachstellen ist nicht nötig
* In der festen Montage misst das Manometer bei 800 x 600 rund 315 px im
  Durchmesser. Der schwarze Zeiger ist trotz Unschärfe klar erkennbar.

### Falls nötig: OV3660 Modul mit M12 Linse

* Angeboten mit 2.8, 3.6, 4.3, 6 und 8 mm, Laschenabstand 20 mm, Länge 28 mm
* Empfehlung **6 mm ohne IR CUT**, rund 17 cm Abstand
* Gerechneter Abstand für 80 mm Bildbreite (Manometer und Rand): 2.8 mm → 8 cm,
  3.6 mm → 10 cm, 4.3 mm → 12 cm, 6 mm → 17 cm, 8 mm → 22 cm. Nennwerte, am
  Objekt anpassen.
* Vor dem Kauf prüfen: 24 Pin DVP Stecker, Kabelrichtung und Länge.

## 8. Beleuchtung

* Weisses Licht, nur während der Aufnahme eingeschaltet. Ablauf in Abschnitt 1
  der [README](README.md).
* Seitlich und diffus anordnen. Licht nahe der Linse spiegelt sich im Glas und
  im Chromring.
* **LED Ring WCMCU-2812B-12** mit zwölf WS2812B, am Manometer getestet:

  | Ring | Board (J2) |
  | :--- | :--- |
  | 5 V (VCC) | 5 V |
  | GND | GND |
  | DI (IN) | IO47 |

  * Empfohlen: 330 Ω in Serie in die Datenleitung, nahe am Ring, und ein
    Elko ab 100 µF zwischen 5 V und GND am Ring. Polung beachten.
  * Das Datensignal hat 3.3 V und liegt bei 5 V Speisung unter dem Nennwert der
    WS2812B; hier läuft es ohne Pegelwandler. Flackert der Ring oder zeigt er
    falsche Farben, braucht es doch einen.
  * Strombedarf gerechnet: rund 0.36 A bei 50 % (Vorgabe) und 0.7 A bei 100 %,
    zusätzlich zum Board. Für mehr als 50 % ein Netzteil ab 2 A verwenden.
    100 % sind nur für einzelne Aufnahmen getestet, nicht im Dauerlicht.
  * Seitlich versetzt und schräg auf das Zifferblatt richten, nicht um die Linse
    herum. Sonst spiegelt er sich im Glas.
  * Im dunklen Raum bei 20 cm Abstand reichen schon 10 % für den Zeiger. 50 %
    geben den besten Kontrast, nichts ist überbelichtet.
* Weissabgleich und Belichtung später fest einstellen, damit alle Bilder gleich
  aussehen.

## 9. Halter

Kamera und LED Ring sind seit dem 26.12.2026 fest montiert, der Ring seitlich.
Im Zifferblatt ist keine störende Spiegelung zu sehen. WLAN am Einbauort mit
der Chipantenne rund −62 dBm, die Antenne bleibt also, wie sie ist.
