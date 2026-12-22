#pragma once

#include <memory>

#include "esphome/components/camera/camera.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/components/text_sensor/text_sensor.h"
#include "esphome/core/component.h"
#include "zeiger.h"

namespace esphome::manometer {

/// Fordert in festem Abstand Bilder an und liest daraus den Druck ab.
class Manometer final : public PollingComponent, public camera::CameraListener {
 public:
  void setup() override;
  void dump_config() override;
  void update() override;
  float get_setup_priority() const override { return setup_priority::LATE; }

  void on_camera_image(const std::shared_ptr<camera::CameraImage> &image) override;

  void set_camera(camera::Camera *camera) { this->camera_ = camera; }
  void set_geometry(int nabe, int innen, int aussen) {
    this->einst_.nabe_radius = nabe;
    this->einst_.ring_innen = innen;
    this->einst_.ring_aussen = aussen;
  }
  void add_calibration(float winkel, float bar) { this->einst_.skala.emplace_back(winkel, bar); }
  void set_pressure_sensor(sensor::Sensor *s) { this->druck_ = s; }
  void set_angle_sensor(sensor::Sensor *s) { this->winkel_ = s; }
  void set_contrast_sensor(sensor::Sensor *s) { this->kontrast_ = s; }
  void set_status_sensor(text_sensor::TextSensor *s) { this->status_ = s; }

  /// Abstand der Messungen ändern, wirkt sofort
  void set_interval_minutes(float minuten);

 protected:
  bool speicher_holen_(size_t w, size_t h);
  const char *auswerten_(const std::shared_ptr<camera::CameraImage> &image);
  void naechstes_bild_();
  void abschliessen_();

  static constexpr int BILDER = 3;           // je Messung
  static constexpr int FEHLER_MAX = 3;       // Messungen in Folge, dann unbekannt
  static constexpr uint32_t BILD_TIMEOUT = 15000;

  camera::Camera *camera_{nullptr};
  zeiger::Einstellungen einst_;
  sensor::Sensor *druck_{nullptr};
  sensor::Sensor *winkel_{nullptr};
  sensor::Sensor *kontrast_{nullptr};
  text_sensor::TextSensor *status_{nullptr};

  uint8_t *rgb_{nullptr};
  uint16_t *summe_{nullptr};
  zeiger::Speicher *speicher_{nullptr};
  size_t w_{0}, h_{0};

  bool misst_{false};
  bool wartet_{false};
  int bild_{0};
  int gueltig_{0};
  int fehler_{0};
  zeiger::Ergebnis ergebnisse_[BILDER];
  const char *grund_{nullptr};
};

}  // namespace esphome::manometer
