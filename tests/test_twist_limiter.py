import math

import pytest

from blueos.twist_limiter import TwistLimiter, TwistState

TURN = 2 * math.pi


def test_free_near_zero() -> None:
    lim = TwistLimiter()
    lim.reset_zero(0.0)
    c = lim.update(0.5 * TURN, 1.0)
    assert c.state is TwistState.FREE and c.allowed_rate == 1.0


def test_auto_zero_on_first_update() -> None:
    lim = TwistLimiter()
    c = lim.update(5.0, 1.0)
    assert c.turns == 0.0 and lim.turns == 0.0


def test_slow_zone_scales_rate() -> None:
    lim = TwistLimiter()
    lim.reset_zero(0.0)
    c = lim.update(2.875 * TURN, 2.0)
    assert c.state is TwistState.SLOW
    assert c.allowed_rate == pytest.approx(1.0)


def test_slow_zone_allows_unwind_direction() -> None:
    lim = TwistLimiter()
    lim.reset_zero(0.0)
    c = lim.update(2.9 * TURN, -1.0)
    assert c.state is TwistState.FREE and c.allowed_rate == -1.0


def test_limit_forces_unwind_until_zero() -> None:
    lim = TwistLimiter()
    lim.reset_zero(0.0)
    c = lim.update(3.0 * TURN, 1.0)
    assert c.state is TwistState.UNWIND and c.allowed_rate == 0.0
    c = lim.update(1.0 * TURN, 1.0)
    assert c.state is TwistState.UNWIND and c.allowed_rate == 0.0
    c = lim.update(1.0 * TURN, -1.0)
    assert c.allowed_rate == -1.0
    c = lim.update(0.05 * TURN, 1.0)
    assert c.state is TwistState.FREE and c.allowed_rate == 1.0


def test_negative_direction_symmetric() -> None:
    lim = TwistLimiter()
    lim.reset_zero(0.0)
    c = lim.update(-3.2 * TURN, -1.0)
    assert c.state is TwistState.UNWIND and c.allowed_rate == 0.0
    assert lim.update(-3.2 * TURN, 1.0).allowed_rate == 1.0


def test_nan_angle_stops() -> None:
    lim = TwistLimiter()
    c = lim.update(float("nan"), 1.0)
    assert c.state is TwistState.UNWIND and c.allowed_rate == 0.0


def test_zero_soft_margin() -> None:
    lim = TwistLimiter(soft_margin_turns=0.0)
    lim.reset_zero(0.0)
    assert lim.update(2.99 * TURN, 1.0).state is TwistState.FREE
    assert lim.update(3.0 * TURN, 1.0).state is TwistState.UNWIND


@pytest.mark.parametrize(
    "kw",
    [{"limit_turns": 0}, {"soft_margin_turns": 3.0}, {"unwind_done_turns": 0.0}],
)
def test_bad_params(kw: dict[str, float]) -> None:
    with pytest.raises(ValueError):
        TwistLimiter(**kw)
