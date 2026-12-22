"""Liest ein analoges Manometer aus dem Bild der esp32_camera ab."""

import esphome.codegen as cg
from esphome.components import esp32_camera, sensor, text_sensor
import esphome.config_validation as cv
from esphome.const import (
    CONF_ID,
    DEVICE_CLASS_PRESSURE,
    ENTITY_CATEGORY_DIAGNOSTIC,
    STATE_CLASS_MEASUREMENT,
    UNIT_DEGREES,
    UNIT_PERCENT,
)

AUTO_LOAD = ["sensor", "text_sensor"]
DEPENDENCIES = ["esp32_camera"]

CONF_CAMERA_ID = "camera_id"
CONF_HUB_RADIUS = "hub_radius"
CONF_RING_INNER = "ring_inner"
CONF_RING_OUTER = "ring_outer"
CONF_CALIBRATION = "calibration"
CONF_ANGLE = "angle"
CONF_BAR = "bar"
CONF_PRESSURE = "pressure"
CONF_CONTRAST = "contrast"
CONF_STATUS = "status"

manometer_ns = cg.esphome_ns.namespace("manometer")
Manometer = manometer_ns.class_("Manometer", cg.PollingComponent)


def _pruefen(config):
    if config[CONF_RING_INNER] >= config[CONF_RING_OUTER]:
        raise cv.Invalid("ring_inner muss kleiner sein als ring_outer")
    if config[CONF_HUB_RADIUS] >= config[CONF_RING_INNER]:
        raise cv.Invalid("hub_radius muss kleiner sein als ring_inner")
    winkel = [p[CONF_ANGLE] for p in config[CONF_CALIBRATION]]
    if any(b <= a for a, b in zip(winkel, winkel[1:])):
        raise cv.Invalid("calibration: Winkel müssen aufsteigend sein")
    return config


CONFIG_SCHEMA = cv.All(
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(Manometer),
            cv.GenerateID(CONF_CAMERA_ID): cv.use_id(esp32_camera.ESP32Camera),
            cv.Required(CONF_HUB_RADIUS): cv.int_range(min=5, max=100),
            cv.Required(CONF_RING_INNER): cv.int_range(min=20, max=290),
            cv.Required(CONF_RING_OUTER): cv.int_range(min=20, max=290),
            cv.Required(CONF_CALIBRATION): cv.All(
                cv.ensure_list(
                    {
                        cv.Required(CONF_ANGLE): cv.float_range(min=-145, max=145),
                        cv.Required(CONF_BAR): cv.float_,
                    }
                ),
                cv.Length(min=2),
            ),
            cv.Optional(CONF_PRESSURE): sensor.sensor_schema(
                unit_of_measurement="bar",
                accuracy_decimals=2,
                device_class=DEVICE_CLASS_PRESSURE,
                state_class=STATE_CLASS_MEASUREMENT,
            ),
            cv.Optional(CONF_ANGLE): sensor.sensor_schema(
                unit_of_measurement=UNIT_DEGREES,
                accuracy_decimals=0,
                state_class=STATE_CLASS_MEASUREMENT,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_CONTRAST): sensor.sensor_schema(
                unit_of_measurement=UNIT_PERCENT,
                accuracy_decimals=0,
                state_class=STATE_CLASS_MEASUREMENT,
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
            cv.Optional(CONF_STATUS): text_sensor.text_sensor_schema(
                entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
            ),
        }
    ).extend(cv.polling_component_schema("15min")),
    _pruefen,
)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    cg.add(var.set_camera(await cg.get_variable(config[CONF_CAMERA_ID])))
    cg.add(var.set_geometry(config[CONF_HUB_RADIUS], config[CONF_RING_INNER], config[CONF_RING_OUTER]))
    for punkt in config[CONF_CALIBRATION]:
        cg.add(var.add_calibration(punkt[CONF_ANGLE], punkt[CONF_BAR]))
    if CONF_PRESSURE in config:
        cg.add(var.set_pressure_sensor(await sensor.new_sensor(config[CONF_PRESSURE])))
    if CONF_ANGLE in config:
        cg.add(var.set_angle_sensor(await sensor.new_sensor(config[CONF_ANGLE])))
    if CONF_CONTRAST in config:
        cg.add(var.set_contrast_sensor(await sensor.new_sensor(config[CONF_CONTRAST])))
    if CONF_STATUS in config:
        cg.add(var.set_status_sensor(await text_sensor.new_text_sensor(config[CONF_STATUS])))
