#include "manometer.h"

#include <algorithm>
#include <cinttypes>
#include <cmath>

#include "esphome/components/esp32_camera/esp32_camera.h"
#include "esphome/core/hal.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

#include <img_converters.h>

namespace esphome::manometer {

static const char *const TAG = "manometer";

// Bilder mit diesem Absender gibt die API nicht an Home Assistant weiter
static constexpr camera::CameraRequester ABSENDER = camera::WEB_REQUESTER;

void Manometer::setup() {
  this->camera_->add_listener(this);
  // Nicht erst nach dem ersten vollen Intervall messen
  this->set_timeout("erste", 60000, [this]() { this->update(); });
}

void Manometer::dump_config() {
  ESP_LOGCONFIG(TAG,
                "Manometer:\n"
                "  Nabe %d px, Abtastring %d bis %d px\n"
                "  %u Kalibrierpunkte",
                this->einst_.nabe_radius, this->einst_.ring_innen, this->einst_.ring_aussen,
                (unsigned) this->einst_.skala.size());
  LOG_UPDATE_INTERVAL(this);
  LOG_SENSOR("  ", "Druck", this->druck_);
  LOG_SENSOR("  ", "Zeigerwinkel", this->winkel_);
  LOG_SENSOR("  ", "Kontrast", this->kontrast_);
  LOG_TEXT_SENSOR("  ", "Ablesung", this->status_);
}

void Manometer::set_interval_minutes(float minuten) {
  if (std::isnan(minuten) || minuten < 1)
    return;
  this->stop_poller();
  this->set_update_interval(uint32_t(minuten * 60000));
  this->start_poller();
}

void Manometer::update() {
  if (this->misst_)
    return;
  this->misst_ = true;
  this->bild_ = this->gueltig_ = 0;
  this->grund_ = nullptr;
  this->naechstes_bild_();
}

void Manometer::naechstes_bild_() {
  this->wartet_ = true;
  this->camera_->request_image(ABSENDER);
  this->set_timeout("bild", BILD_TIMEOUT, [this]() {
    this->wartet_ = false;
    this->grund_ = "kein Bild von der Kamera";
    this->abschliessen_();
  });
}

void Manometer::on_camera_image(const std::shared_ptr<camera::CameraImage> &image) {
  if (!this->wartet_ || !image->was_requested_by(ABSENDER))
    return;
  this->wartet_ = false;
  this->cancel_timeout("bild");
  const char *grund = this->auswerten_(image);
  if (grund != nullptr) {
    this->grund_ = grund;
    ESP_LOGW(TAG, "Bild %d verworfen: %s", this->bild_ + 1, grund);
  }
  if (++this->bild_ < BILDER) {
    // Erst in einem späteren Durchlauf anfordern, die Kamera hält dieses Bild noch
    this->set_timeout("naechstes", 200, [this]() { this->naechstes_bild_(); });
  } else {
    this->abschliessen_();
  }
}

bool Manometer::speicher_holen_(size_t w, size_t h) {
  if (this->rgb_ != nullptr && this->summe_ != nullptr && this->speicher_ != nullptr)
    return w == this->w_ && h == this->h_;
  // Einmal holen und behalten, das hält den Speicher unzerstückelt
  RAMAllocator<uint8_t> a8(RAMAllocator<uint8_t>::ALLOC_EXTERNAL);
  RAMAllocator<uint16_t> a16(RAMAllocator<uint16_t>::ALLOC_EXTERNAL);
  RAMAllocator<zeiger::Speicher> as(RAMAllocator<zeiger::Speicher>::ALLOC_EXTERNAL);
  if (this->rgb_ == nullptr)
    this->rgb_ = a8.allocate(w * h * 3);
  if (this->summe_ == nullptr)
    this->summe_ = a16.allocate(zeiger::summe_groesse(w, h));
  if (this->speicher_ == nullptr)
    this->speicher_ = as.allocate(1);
  this->w_ = w;
  this->h_ = h;
  return this->rgb_ != nullptr && this->summe_ != nullptr && this->speicher_ != nullptr;
}

const char *Manometer::auswerten_(const std::shared_ptr<camera::CameraImage> &image) {
  auto *fb = static_cast<esp32_camera::ESP32CameraImage *>(image.get())->get_raw_buffer();
  if (!this->speicher_holen_(fb->width, fb->height))
    return "zu wenig Speicher";
  const uint32_t t0 = millis();
  if (!fmt2rgb888(fb->buf, fb->len, PIXFORMAT_JPEG, this->rgb_))
    return "Bild defekt";
  const uint32_t t1 = millis();
  zeiger::Ergebnis e;
  const char *grund = zeiger::ablesen(this->rgb_, fb->width, fb->height, this->einst_, this->summe_, *this->speicher_, e);
  ESP_LOGD(TAG,
           "%.3f bar, Winkel %.1f, Zeiger %.2f, zweite %.2f, Breite %.1f, Blatt %.0f, Streuung %.2f, Mitte %.1f/%.1f, "
           "Dekodieren %" PRIu32 " ms, Auswerten %" PRIu32 " ms",
           e.bar, e.winkel, e.zeiger, e.zweite, e.breite, e.blatt, e.streuung, e.x, e.y, t1 - t0, millis() - t1);
  if (grund == nullptr)
    this->ergebnisse_[this->gueltig_++] = e;
  return grund;
}

void Manometer::abschliessen_() {
  this->misst_ = false;
  // Zwei von drei Bildern müssen lesbar sein
  if (this->gueltig_ < 2) {
    this->fehler_++;
    ESP_LOGW(TAG, "Ablesung ungültig (%d in Folge): %s", this->fehler_, this->grund_);
    if (this->status_ != nullptr)
      this->status_->publish_state(this->grund_);
    if (this->fehler_ == FEHLER_MAX && this->druck_ != nullptr)
      this->druck_->publish_state(NAN);
    return;
  }
  this->fehler_ = 0;
  auto *e = this->ergebnisse_;
  std::sort(e, e + this->gueltig_, [](const auto &a, const auto &b) { return a.bar < b.bar; });
  // Mittlerer Wert, bei zwei Bildern ihr Mittel
  const auto &a = e[(this->gueltig_ - 1) / 2], &b = e[this->gueltig_ / 2];
  const float bar = (a.bar + b.bar) / 2;
  ESP_LOGI(TAG, "Druck %.2f bar aus %d Bildern", bar, this->gueltig_);
  // Gerundet, damit Home Assistant nicht jedes Rauschen als Änderung speichert
  if (this->druck_ != nullptr)
    this->druck_->publish_state(roundf(bar * 100) / 100);
  if (this->winkel_ != nullptr)
    this->winkel_->publish_state(roundf((a.winkel + b.winkel) / 2));
  if (this->kontrast_ != nullptr)
    this->kontrast_->publish_state(roundf((a.zweite - a.zeiger) * 100));
  if (this->status_ != nullptr)
    this->status_->publish_state("OK");
}

}  // namespace esphome::manometer
