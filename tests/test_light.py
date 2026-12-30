"""Offline regression tests for Xiaodu light commands (requires HA Core)."""

from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, call

from homeassistant.components.light import ATTR_BRIGHTNESS, ATTR_COLOR_TEMP_KELVIN
from homeassistant.exceptions import HomeAssistantError

from custom_components.xiaodu_mcp.const import (
    REQUEST_SET_BRIGHTNESS,
    REQUEST_SET_COLOR_TEMPERATURE,
    REQUEST_TURN_OFF,
    REQUEST_TURN_ON,
)
from custom_components.xiaodu_mcp.light import XiaoDuLight
from custom_components.xiaodu_mcp.models import IotDevice


class LightControlTest(IsolatedAsyncioTestCase):
    def make_light(self, *, on=False, supports_turn_on=True):
        actions = {"turnOff", "setBrightnessPercentage", "setColorTemperature"}
        if supports_turn_on:
            actions.add("turnOn")
        self.device = IotDevice(
            device_id="test-light",
            name="Test light",
            room_name=None,
            floor_name=None,
            device_types=frozenset({"LIGHT"}),
            properties={
                "turnOnState": "ON" if on else "OFF",
                "brightness": 30,
                "colorTemperatureInKelvin": 50,
            },
            raw_capabilities=frozenset(actions),
        )
        self.effects = Mock()
        self.effects.control = AsyncMock()
        self.effects.refresh = AsyncMock()
        coordinator = SimpleNamespace(
            data={self.device.device_id: self.device},
            client=SimpleNamespace(async_control=self.effects.control),
            is_name_ambiguous=Mock(return_value=False),
            async_request_refresh=self.effects.refresh,
        )
        light = XiaoDuLight(coordinator, self.device.device_id)
        light.async_write_ha_state = Mock()
        light._schedule_pending_refresh = Mock()
        return light

    async def test_off_light_turns_on_before_dimming(self):
        light = self.make_light()
        await light.async_turn_on(**{ATTR_BRIGHTNESS: 161})

        self.assertEqual(self.effects.mock_calls, [
            call.control(self.device, REQUEST_TURN_ON),
            call.control(self.device, REQUEST_SET_BRIGHTNESS, bright=63),
            call.refresh(),
        ])
        self.assertTrue(light.is_on)

    async def test_on_light_does_not_receive_another_turn_on(self):
        light = self.make_light(on=True)
        await light.async_turn_on(**{ATTR_BRIGHTNESS: 1})

        self.assertEqual(self.effects.mock_calls, [
            call.control(self.device, REQUEST_SET_BRIGHTNESS, bright=1),
            call.refresh(),
        ])

    async def test_plain_turn_on_still_sends_one_command(self):
        light = self.make_light()
        await light.async_turn_on()

        self.assertEqual(self.effects.mock_calls, [
            call.control(self.device, REQUEST_TURN_ON),
            call.refresh(),
        ])
        self.assertTrue(light.is_on)

    async def test_ambiguous_light_does_not_send_commands(self):
        light = self.make_light()
        light.coordinator.is_name_ambiguous.return_value = True

        with self.assertRaisesRegex(HomeAssistantError, "无法准确定位"):
            await light.async_turn_on(**{ATTR_BRIGHTNESS: 161})

        self.assertEqual(self.effects.mock_calls, [])

    async def test_combined_settings_use_one_refresh(self):
        light = self.make_light()
        await light.async_turn_on(**{ATTR_BRIGHTNESS: 161, ATTR_COLOR_TEMP_KELVIN: 4600})

        self.assertEqual(self.effects.mock_calls, [
            call.control(self.device, REQUEST_TURN_ON),
            call.control(self.device, REQUEST_SET_COLOR_TEMPERATURE, colorTemperatureValue=50),
            call.control(self.device, REQUEST_SET_BRIGHTNESS, bright=63),
            call.refresh(),
        ])

    async def test_zero_brightness_does_not_turn_on(self):
        light = self.make_light(on=True)
        await light.async_turn_on(**{ATTR_BRIGHTNESS: 0})

        self.assertEqual(self.effects.mock_calls, [
            call.control(self.device, REQUEST_TURN_OFF),
            call.refresh(),
        ])
        self.assertFalse(light.is_on)

    async def test_light_without_turn_on_capability_can_still_dim(self):
        light = self.make_light(supports_turn_on=False)
        await light.async_turn_on(**{ATTR_BRIGHTNESS: 161})

        self.assertEqual(self.effects.mock_calls, [
            call.control(self.device, REQUEST_SET_BRIGHTNESS, bright=63),
            call.refresh(),
        ])
        self.assertFalse(light.is_on)

    async def test_failed_turn_on_does_not_send_brightness_or_refresh(self):
        light = self.make_light()
        self.effects.control.side_effect = HomeAssistantError("turn on failed")

        with self.assertRaisesRegex(HomeAssistantError, "turn on failed"):
            await light.async_turn_on(**{ATTR_BRIGHTNESS: 161})

        self.assertEqual(self.effects.mock_calls, [
            call.control(self.device, REQUEST_TURN_ON),
        ])
        self.assertFalse(light.is_on)

    async def test_failed_brightness_still_refreshes_after_turn_on(self):
        light = self.make_light()
        self.effects.control.side_effect = [None, HomeAssistantError("dimming failed")]

        with self.assertRaisesRegex(HomeAssistantError, "dimming failed"):
            await light.async_turn_on(**{ATTR_BRIGHTNESS: 161})

        self.assertEqual(self.effects.mock_calls, [
            call.control(self.device, REQUEST_TURN_ON),
            call.control(self.device, REQUEST_SET_BRIGHTNESS, bright=63),
            call.refresh(),
        ])
        self.assertTrue(light.is_on)
