"""Tests for the Plejd illuminance sensor."""

from __future__ import annotations

import types

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import UnitOfTemperature
from plejd.cloud import PlejdCloudDevice, PlejdCloudMotion
from plejd.const import TRM_SENSOR_FLOOR, TRM_SENSOR_ROOM
from plejd.protocol import MotionEvent
from plejd.sensor import (
    PlejdConnectivitySensor,
    PlejdIlluminanceSensor,
    PlejdThermostatTemperatureSensor,
    async_setup_entry,
)


class _Coordinator:
    def __init__(self, motion, active_transport="ble", devices=()):
        self.motion = motion
        self.devices = list(devices)
        self.motion_listeners = []
        self.listeners = []
        self.site_id = "site-1"
        self.active_transport = active_transport
        self.available = True
        self.temperatures: dict = {}

    def climate_temperature(self, address, sensor):
        return self.temperatures.get((address, sensor))

    def async_add_motion_listener(self, cb):
        self.motion_listeners.append(cb)
        return lambda: self.motion_listeners.remove(cb)

    def async_add_listener(self, cb):
        self.listeners.append(cb)
        return lambda: self.listeners.remove(cb)


def _sensor():
    return PlejdIlluminanceSensor(_Coordinator([]), PlejdCloudMotion("w1", "Motion", 33))


async def test_setup_creates_connection_and_illuminance_sensors():
    coord = _Coordinator([PlejdCloudMotion("w1", "Motion", 33)])
    entry = types.SimpleNamespace(runtime_data=coord, async_on_unload=lambda f: None)
    added = []
    await async_setup_entry(None, entry, lambda entities: added.extend(entities))
    assert len(added) == 2  # one connection sensor + one illuminance sensor
    assert any(isinstance(s, PlejdConnectivitySensor) for s in added)
    assert any(isinstance(s, PlejdIlluminanceSensor) for s in added)


def test_connectivity_reports_active_transport():
    assert PlejdConnectivitySensor(_Coordinator([], active_transport="gateway")).native_value == "gateway"


def test_connectivity_reports_disconnected_when_none():
    assert PlejdConnectivitySensor(_Coordinator([], active_transport=None)).native_value == "disconnected"


def test_connectivity_unique_id():
    assert PlejdConnectivitySensor(_Coordinator([]))._attr_unique_id == "connection_site-1"


async def test_connectivity_subscribes_to_updates():
    coord = _Coordinator([])
    await PlejdConnectivitySensor(coord).async_added_to_hass()
    assert len(coord.listeners) == 1


def test_lux_updates_on_matching_address():
    s = _sensor()
    s._handle(MotionEvent(33, True, 42))
    assert s._attr_native_value == 42


def test_lux_ignores_other_address_or_missing_lux():
    s = _sensor()
    s._handle(MotionEvent(99, True, 5))
    s._handle(MotionEvent(33, True, None))
    assert not hasattr(s, "_attr_native_value")


def test_attributes():
    s = _sensor()
    assert s._attr_unique_id == "illuminance_w1"
    assert s._attr_native_unit_of_measurement == "lx"


async def test_added_to_hass_subscribes():
    coord = _Coordinator([PlejdCloudMotion("w1", "M", 33)])
    await PlejdIlluminanceSensor(coord, coord.motion[0]).async_added_to_hass()
    assert len(coord.motion_listeners) == 1


def _thermostat(device_id="t1", address=9):
    return PlejdCloudDevice(
        device_id=device_id,
        name="Bathroom",
        address=address,
        output_index=0,
        outputs=[address] if address is not None else [],
        hardware_id=100,
        model="TRM-01",
        category="climate",
        dimmable=False,
        traits=0x20,
        room_id="r1",
    )


async def _setup(coord):
    unloads: list = []
    added: list = []
    entry = types.SimpleNamespace(runtime_data=coord, async_on_unload=unloads.append)
    await async_setup_entry(None, entry, lambda entities: added.extend(entities))
    return [e for e in added if isinstance(e, PlejdThermostatTemperatureSensor)], unloads


async def test_no_thermostat_sensor_before_a_reading():
    coord = _Coordinator([], devices=[_thermostat(), _thermostat("t2", address=None)])
    sensors, unloads = await _setup(coord)
    assert sensors == [] and len(unloads) == 1  # still listening for first readings


async def test_each_thermostat_sensor_is_added_once_on_its_first_reading():
    coord = _Coordinator([], devices=[_thermostat(), _thermostat("t2", address=10)])
    added: list = []
    entry = types.SimpleNamespace(runtime_data=coord, async_on_unload=lambda f: None)
    await async_setup_entry(None, entry, lambda entities: added.extend(entities))
    coord.temperatures[(9, TRM_SENSOR_FLOOR)] = 17.4
    coord.temperatures[(9, TRM_SENSOR_ROOM)] = 20.2
    coord.temperatures[(10, TRM_SENSOR_ROOM)] = 17.5
    for _ in range(2):
        for update in list(coord.listeners):
            update()
    ids = sorted(e._attr_unique_id for e in added if isinstance(e, PlejdThermostatTemperatureSensor))
    assert ids == ["floor_temperature_t1", "room_temperature_t1", "room_temperature_t2"]


async def test_thermostat_sensors_are_added_at_setup_when_already_read():
    coord = _Coordinator([], devices=[_thermostat()])
    coord.temperatures[(9, TRM_SENSOR_FLOOR)] = 17.4
    coord.temperatures[(9, TRM_SENSOR_ROOM)] = 20.2
    sensors, unloads = await _setup(coord)
    assert sorted(e.native_value for e in sensors) == [17.4, 20.2]
    assert unloads == [] and coord.listeners == []


def test_thermostat_sensor_reports_its_sensor_reading():
    coord = _Coordinator([])
    coord.temperatures[(9, TRM_SENSOR_ROOM)] = 20.2
    sensor = PlejdThermostatTemperatureSensor(coord, _thermostat(), TRM_SENSOR_ROOM)
    assert sensor.native_value == 20.2 and sensor.available is True
    assert sensor._attr_translation_key == "room_temperature"
    assert sensor._attr_device_class == SensorDeviceClass.TEMPERATURE
    assert sensor._attr_native_unit_of_measurement == UnitOfTemperature.CELSIUS


def test_thermostat_sensor_is_unavailable_when_the_reading_is_gone_or_the_mesh_is_down():
    coord = _Coordinator([])
    sensor = PlejdThermostatTemperatureSensor(coord, _thermostat(), TRM_SENSOR_FLOOR)
    assert sensor.available is False
    coord.temperatures[(9, TRM_SENSOR_FLOOR)] = 17.4
    coord.available = False
    assert sensor.available is False


async def test_thermostat_sensor_subscribes_to_updates():
    coord = _Coordinator([])
    await PlejdThermostatTemperatureSensor(coord, _thermostat(), TRM_SENSOR_FLOOR).async_added_to_hass()
    assert len(coord.listeners) == 1
