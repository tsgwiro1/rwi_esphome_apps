# ha-manometer-cam - Heizungsmanometer per Kamera ablesen

![Version](https://img.shields.io/badge/version-0.3.0-blue)
[![ESPHome](https://img.shields.io/badge/ESPHome-Ready-03a9f4?logo=esphome&logoColor=white)](https://esphome.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Eine ESP32 S3 Kamera vor einem fest eingebauten analogen Heizungsmanometer
(63 mm, 0 bis 4 bar) in einem dunklen Raum. Weisses Licht brennt nur, während
die Kamera aufnimmt. Ziel ist der Druck in bar als Sensor in Home Assistant,
ausgewertet aus der Zeigerstellung direkt auf dem Gerät.

**Stand 0.3.0: Der Druck kommt als Sensor in Home Assistant an.** Drei Messungen
am Manometer ergaben denselben Wert. Kamera und Licht stehen noch ohne festen
Halter, und der Vergleich mit einer Ablesung von Hand steht aus.

---

## Haftungsausschluss (Disclaimer)

⚠️ **WICHTIGER HINWEIS: VERWENDUNG AUF EIGENE GEFAHR!** ⚠️

Dieses Projekt beschreibt ein privates Bastelprojekt. Die Nutzung, der Nachbau
sowie das Einspielen des bereitgestellten Codes erfolgen ausdrücklich auf
**eigene Gefahr und eigenes Risiko**.

Der Autor übernimmt **keinerlei Haftung, Gewährleistung oder Verantwortung**
für Schäden an der Heizungsanlage oder Folgeschäden. Ein abgelesener Druck
ersetzt keine Sicherheitseinrichtung der Anlage.

---

## 1. Funktionsprinzip

* Ein Bild entsteht nur auf Anforderung, etwa wenn Home Assistant die Kamera
  anzeigt. Leerlaufbilder sind abgeschaltet (`idle_framerate: 0`).
* Verbindet sich Home Assistant, schickt das Gerät nach 5 s von sich aus ein
  Bild. Ohne dieses bliebe die Kamera dort «nicht verfügbar».
* **Einzelbild:** Die Anforderung schaltet das Licht ein, wartet `blitz_vorlauf` (1 s), damit
  Belichtung und Weissabgleich nachziehen, nimmt das Bild auf und schaltet das
  Licht wieder aus (`capture_delay`, `on_capture_start`, `on_capture_end`).
* **Stream** (Live Ansicht): Das Licht brennt, solange der Stream läuft, bei
  höchstens einem Bild pro Sekunde. Er endet 5 s nach der letzten Anforderung,
  spätestens nach `stream_max` (2 min). Für mehr Zeit die Ansicht neu öffnen.
* Brennt das Licht, nimmt die Kamera auf; sonst ist es aus. Als Licht dienen der
  LED Ring, die LEDs onboard oder beide, wählbar in Home Assistant. Vorgabe ist
  der Ring allein mit 50 %.
* **Messung:** Alle 15 min (einstellbar), erstmals 1 min nach dem Start, nimmt
  die Kamera drei Bilder auf. Die Komponente `manometer` sucht darin den Zeiger
  und meldet den mittleren Druck. Diese Bilder gehen nicht an Home Assistant.
* **Ungültige Ablesung:** Sind weniger als zwei der drei Bilder lesbar, bleibt
  der letzte Druck stehen. Nach drei solchen Messungen in Folge wird er
  «unbekannt». Der Grund steht in «1.2 Letzte Ablesung».
* Verfahren und Kalibrierung in [docs/auswertung.md](docs/auswertung.md),
  Entscheidungen und Verworfenes in
  [docs/entscheidungen.md](docs/entscheidungen.md).

Das Bild in `images/` zeigt ein baugleiches Manometer, nicht die Installation.

![Beispiel Manometer](images/beispiel-manometer-watts-0-4bar.jpg)

---

## 2. Hardware & Pinout

NullLab ESP32S3 CAM (ESP32 S3R8, 8 MB Flash, 8 MB Octal PSRAM) mit OV3660,
ESP IDF, `board: esp32-s3-devkitc-1`. Board, Optik, Beleuchtung und
Besonderheiten in [HARDWARE.md](HARDWARE.md).

| Peripherie / Funktion | GPIO | Beschreibung / Besonderheit |
| :--- | :---: | :--- |
| **Kamera SCCB SDA** | `GPIO4` | `i2c` `kamera_bus`, 100 kHz |
| **Kamera SCCB SCL** | `GPIO5` | dito |
| **Kamera XCLK** | `GPIO15` | 20 MHz |
| **Kamera VSYNC / HREF / PCLK** | `GPIO6` / `GPIO7` / `GPIO13` | |
| **Kamera D0 bis D7** | `GPIO11`, `9`, `8`, `10`, `12`, `18`, `17`, `16` | Y2 bis Y9 |
| Kamera RESET / PWDN | – | RC Glied bzw. fest an GND |
| **Licht onboard** | `GPIO3` | zwei weisse LEDs über S8050, Strapping Pin, zeigt zugleich eine Aufnahme an |
| **Status LED** | `GPIO2` | gelbgrün |
| **LED Ring** | `GPIO47` | zwölf WS2812B, Daten an J2 mit 5 V und GND, `esp32_rmt_led_strip` |

---

## 3. Home Assistant Integration

### Vom Gerät bereitgestellt

| Entität | Typ | Bedeutung |
| :--- | :--- | :--- |
| **Druck** | `sensor` | bar, zwei Stellen, `device_class: pressure` |
| **Jetzt messen** | `button` | löst sofort eine Messung aus |
| **Messabstand** | `number` | 1 bis 120 min, Vorgabe 15 min, neustartfest |
| **1.0 Zeigerwinkel** | `sensor` | Grad, 0 ist oben |
| **1.1 Zeigerkontrast** | `sensor` | Abstand des Zeigers zur zweitdunkelsten Stelle, unter 10 % ungültig |
| **1.2 Letzte Ablesung** | `text_sensor` | `OK` oder der Grund für eine ungültige Ablesung |
| **Manometer** | `camera` | Bild mit Licht, 800 x 600, nur auf Anforderung |
| **Licht Ring** | `switch` | LED Ring bei der Aufnahme verwenden, neustartfest |
| **Licht onboard** | `switch` | LEDs onboard bei der Aufnahme verwenden, neustartfest |
| **Licht Ring Helligkeit** | `number` | 0 bis 100 %, Vorgabe 50 %, neustartfest |

Änderungen am Licht wirken auch während eines Streams und lassen sich so im
Livebild beurteilen.

Dazu die Diagnose Entitäten der Kategorien 2.x bis 6.x aus
`common/diagnostics.yaml`, mit den ESP32 Werten für die Heap Grenzen
(80 kB gut / 40 kB kritisch).

Zeigt ein Dashboard die Kamera dauernd an, fordert Home Assistant laufend
Bilder an, und das Licht blitzt oder brennt entsprechend.

**Safari:** Nach dem Schliessen der Live Ansicht hält Safari die Bildverbindung
offen, und der Stream läuft bis `stream_max` weiter. Danach kann ihn jedes
Einzelbild erneut wecken, solange der Tab offen ist. Tab neu laden (Cmd + R)
beendet ihn sofort.

### Vom Gerät konsumiert

Keine.

---

## 4. Secrets & Inbetriebnahme

**Benötigte Secrets:** `manometercam_api_key`,
`manometercam_fallback_ap_ssid`, `manometercam_fallback_ap_password` sowie
`wifi_ssid` / `wifi_password`. Das Diagnose Paket benötigt zusätzlich
`mac_bssid_ug`, `mac_bssid_eg` und `mac_bssid_dg`.

**Komponente:** Der Ordner `components/manometer` gehört neben die Geräte YAML
in das ESPHome Verzeichnis, also nach `components/manometer`.

**Reihenfolge:**

1. **Erstflash per USB C.** Danach erscheint das Gerät in Home Assistant und
   ist per OTA erreichbar. Board vor dem ersten OTA einmal stromlos machen.
2. **Kamerabild prüfen:** Bild in Home Assistant anfordern, Log auf
   Kamerafehler ansehen (`esphome logs ha-manometer-cam.yaml`).
3. **LED Ring anschliessen** ([HARDWARE.md](HARDWARE.md) Abschnitt 8) und
   im Livebild ausrichten, sodass er sich nicht im Zifferblatt spiegelt.
4. **Markierzeiger** am Manometer auf 3 bar stellen, sonst stört sein Schatten.
5. **Halter** bauen, danach die Kalibrierung prüfen.

---

## 5. Offene Punkte

* WLAN Empfang am Einbauort prüfen, sonst auf U.FL umlöten.
* Weissabgleich und Belichtung fest einstellen.
* Halter für Kamera und Licht konstruieren und drucken.
* Druck mit einer Ablesung von Hand vergleichen und einige Tage beobachten.
* Bilder bei anderen Drücken sammeln und die Kalibrierung damit prüfen.
* Heap Grenzen der Diagnose mit laufender Kamera beurteilen.
