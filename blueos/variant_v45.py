"""Проверки кодом для v4.5 без аккумулятора: потолок высоты и выбор режима при обрыве."""

from __future__ import annotations

import math

from blueos.config import V45_MAX_ALTITUDE_M, V45_ONBOARD_BATTERY


def clamp_altitude_target(target_m: float) -> float:
    """Цель по высоте не выше потолка v4.5; NaN/отрицательное → 0 (на землю)."""
    if not math.isfinite(target_m) or target_m <= 0.0:
        return 0.0
    return min(target_m, V45_MAX_ALTITUDE_M)


def landing_possible() -> bool:
    """Посадка на батарее возможна только если батарея есть (в v4.5 — нет)."""
    return V45_ONBOARD_BATTERY
