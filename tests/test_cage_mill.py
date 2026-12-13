"""Тесты режима CAGE_MILL (дрон в сетке, рубящие винты)."""

import pytest

from blueos import config
from blueos.cage_mill import CageMillController, MillStatus


@pytest.fixture
def cm():
    return CageMillController()


def test_start_stop(cm):
    assert not cm.is_active
    cm.start()
    assert cm.is_active and cm.hold_count == 0
    cm.stop()
    assert not cm.is_active


@pytest.mark.parametrize(
    ("snow", "ok"), [("POWDER", True), ("SETTLED", True), ("WET", False), ("ICE", False)]
)
def test_snow_allowed(cm, snow, ok):
    assert cm.is_snow_allowed(snow) is ok


def test_contact_pressure_matches_hand_calc(cm):
    # 22.5 кг, разгрузка 0.8 → 4.5 кг на кольцо 0.5 м² → 0.0883 кПа
    p = cm.contact_pressure_kpa(22.5, 0.8)
    assert p == pytest.approx(4.5 * 9.81 / 0.5 / 1000)


def test_rate_power_limited(cm):
    # запас 1 кВт, порошок 100 кг/м³, 0.2 м → 1000/(5000*20)*3600 = 36 м²/ч
    assert cm.estimate_rate_m2h(4.0, 3.0, 100.0, 0.2) == pytest.approx(36.0)


def test_rate_geometry_limited(cm):
    geo = config.CAGE_MILL_SWATH_M * config.CAGE_MILL_SPEED_MS * 3600
    assert cm.estimate_rate_m2h(1000.0, 1.0, 100.0, 0.2) == pytest.approx(geo)


@pytest.mark.parametrize(
    ("avail", "hover", "rho", "d"), [(3.0, 3.0, 100, 0.2), (5, 1, 0, 0.2), (5, 1, 100, 0)]
)
def test_rate_zero_cases(cm, avail, hover, rho, d):
    assert cm.estimate_rate_m2h(avail, hover, rho, d) == 0.0


def test_assess_ok(cm):
    a = cm.assess("POWDER", 100.0, 0.2, 12.0, 3.4, 18.5)
    assert a.allowed and a.reason == "OK" and a.rate_m2h > 0


def test_assess_rejects_wet(cm):
    a = cm.assess("WET", 500.0, 0.2, 12.0, 3.4, 18.5)
    assert not a.allowed and a.rate_m2h == 0.0


def test_assess_rejects_pressure(cm, monkeypatch):
    monkeypatch.setattr(config, "CAGE_MILL_MAX_CONTACT_PRESSURE_KPA", 0.01)
    a = cm.assess("POWDER", 100.0, 0.2, 12.0, 3.4, 18.5)
    assert not a.allowed and "давление" in a.reason


def test_assess_rejects_no_power(cm):
    a = cm.assess("POWDER", 100.0, 0.2, 3.0, 3.4, 18.5)
    assert not a.allowed and "мощности" in a.reason


def test_check_statuses(cm):
    ok_clear = config.CAGE_MILL_MIN_BLADE_CLEARANCE_MM + 5
    assert cm.check(ok_clear, 0.1) == MillStatus.OK
    assert cm.check(config.CAGE_MILL_MIN_BLADE_CLEARANCE_MM - 1, 0.1) == MillStatus.HOLD
    assert cm.hold_count == 1
    # вибрация приоритетнее зазора
    assert cm.check(0.0, config.CAGE_MILL_VIBRATION_ABORT_G) == MillStatus.ABORT


def test_concept_disabled_by_default():
    assert config.CAGE_MILL_ENABLED is False
