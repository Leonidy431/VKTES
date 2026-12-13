from blueos.tether_loss_landing import (
    LANDING_DESCENT_RATE_MPS,
    LANDING_FAST_DESCENT_MPS,
    LandingPhase,
    TetherLossLanding,
)


def test_normal_with_tether() -> None:
    c = TetherLossLanding().update(0.0, 400.0, 50.0, 3.0)
    assert c.phase is LandingPhase.NORMAL and c.climb_rate_mps is None


def test_short_dip_ignored() -> None:
    m = TetherLossLanding()
    assert m.update(0.0, 0.0, 50.0, 3.0).phase is LandingPhase.NORMAL
    assert m.update(0.1, 0.0, 50.0, 3.0).phase is LandingPhase.NORMAL
    assert m.update(0.15, 400.0, 50.0, 3.0).phase is LandingPhase.NORMAL
    assert m.update(0.3, 0.0, 50.0, 3.0).phase is LandingPhase.NORMAL


def test_loss_starts_landing_and_stops_cage() -> None:
    m = TetherLossLanding()
    m.update(0.0, 0.0, 50.0, 3.0)
    c = m.update(0.25, 0.0, 50.0, 3.0)
    assert c.phase is LandingPhase.LANDING
    assert c.climb_rate_mps == -LANDING_DESCENT_RATE_MPS and c.cage_rate == 0.0
    # питание вернулось — посадка всё равно продолжается
    assert m.update(0.5, 400.0, 50.0, 2.0).phase is LandingPhase.LANDING


def test_nan_tether_and_weak_battery() -> None:
    m = TetherLossLanding()
    m.update(0.0, float("nan"), 40.0, 3.0)
    c = m.update(1.0, float("nan"), 40.0, 3.0)
    assert c.climb_rate_mps == -LANDING_FAST_DESCENT_MPS
    c = m.update(1.1, 0.0, float("nan"), float("nan"))
    assert c.climb_rate_mps == -LANDING_FAST_DESCENT_MPS


def test_touchdown_motors_off_and_reset() -> None:
    m = TetherLossLanding()
    m.update(0.0, 0.0, 50.0, 3.0)
    m.update(1.0, 0.0, 50.0, 3.0)
    c = m.update(2.0, 0.0, 50.0, 0.1)
    assert c.phase is LandingPhase.LANDED and c.motors_off
    assert m.update(3.0, 400.0, 50.0, 0.1).motors_off
    m.operator_reset()
    assert m.phase is LandingPhase.NORMAL
