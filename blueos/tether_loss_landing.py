"""Посадка на бортовом вело-аккумуляторе при пропадании питания по кабелю (v4.5).

Аккумулятор 14S3P (50,4 В) стоит в блоке управления на борту и подключён к шине
через ORing. Этот модуль только решает, ЧТО делать: летать дальше или садиться.
Посадка «как пойдёт» (слово оператора 2026-12-13): прямое снижение на месте с
постоянной скоростью, вращение клетки 0, на земле — моторы выкл. Без I/O, O(1).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum

TETHER_LOSS_VOLTAGE_V = 300.0  # В — ниже: питания по кабелю нет
TETHER_LOSS_DEBOUNCE_S = 0.2  # с — короткий провал не считаем обрывом
LANDING_DESCENT_RATE_MPS = 0.5  # м/с — скорость снижения
LANDING_TOUCHDOWN_ALT_M = 0.15  # м — ниже считаем, что сели
BATTERY_CRITICAL_V = 42.0  # В — 14S × 3,0 В: дальше быстрее вниз
LANDING_FAST_DESCENT_MPS = 1.0  # м/с — снижение при пустой батарее


class LandingPhase(Enum):
    NORMAL = "normal"  # питание по кабелю есть
    LANDING = "landing"  # снижение на батарее
    LANDED = "landed"  # на земле, моторы выключить


@dataclass(frozen=True)
class LandingCommand:
    phase: LandingPhase
    climb_rate_mps: float | None  # None — управляет обычный контроллер
    cage_rate: float | None  # None — без ограничения; 0.0 — клетку остановить
    motors_off: bool


class TetherLossLanding:
    def __init__(self) -> None:
        self._phase = LandingPhase.NORMAL
        self._low_since: float | None = None

    @property
    def phase(self) -> LandingPhase:
        return self._phase

    def update(
        self, t_s: float, tether_v: float, battery_v: float, altitude_m: float
    ) -> LandingCommand:
        if self._phase is LandingPhase.NORMAL:
            # NaN напряжения кабеля = питание не подтверждено → тоже потеря.
            lost = not (math.isfinite(tether_v) and tether_v >= TETHER_LOSS_VOLTAGE_V)
            if not lost:
                self._low_since = None
                return LandingCommand(LandingPhase.NORMAL, None, None, False)
            if self._low_since is None:
                self._low_since = t_s
            if t_s - self._low_since < TETHER_LOSS_DEBOUNCE_S:
                return LandingCommand(LandingPhase.NORMAL, None, None, False)
            self._phase = LandingPhase.LANDING  # назад сам не возвращается

        if self._phase is LandingPhase.LANDING:
            if math.isfinite(altitude_m) and altitude_m <= LANDING_TOUCHDOWN_ALT_M:
                self._phase = LandingPhase.LANDED
            else:
                weak = not math.isfinite(battery_v) or battery_v < BATTERY_CRITICAL_V
                rate = LANDING_FAST_DESCENT_MPS if weak else LANDING_DESCENT_RATE_MPS
                return LandingCommand(LandingPhase.LANDING, -rate, 0.0, False)

        return LandingCommand(LandingPhase.LANDED, 0.0, 0.0, True)

    def operator_reset(self) -> None:
        """Сброс только оператором после осмотра (не автоматически)."""
        self._phase = LandingPhase.NORMAL
        self._low_since = None
