from blueos import config
from blueos.variant_v45 import clamp_altitude_target, landing_possible


def test_no_battery_and_cage_axis() -> None:
    assert config.V45_ONBOARD_BATTERY is False
    assert config.V45_TWIST_AXIS == "cage"
    assert landing_possible() is False


def test_ceiling_not_above_hover_blow() -> None:
    assert config.V45_MAX_ALTITUDE_M <= config.HOVER_BLOW_ALTITUDE_M


def test_clamp() -> None:
    assert clamp_altitude_target(5.0) == 1.5
    assert clamp_altitude_target(1.0) == 1.0
    assert clamp_altitude_target(-1.0) == 0.0
    assert clamp_altitude_target(float("nan")) == 0.0
