"""Ограничитель закрутки кабеля для «Бори-неваляшки» v4.5 (без слип-кольца).

Шар крутится вперёд/назад, кабель питания идёт прямо, без токосъёма. Поэтому
программа считает накопленные обороты клетки вокруг оси кабеля и не даёт уйти
дальше ±TWIST_LIMIT_TURNS (3 оборота). Дойдя до предела, контроллер требует
обратного вращения (раскрутки), пока закрутка не вернётся к нулю.

Вход — угол клетки по энкодеру/гироскопу (рад, непрерывный, без свёртки).
Детерминированно, без I/O, O(1) на шаг — можно звать из цикла 10 Гц.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum

TWIST_LIMIT_TURNS = 3.0  # оборотов — предел закрутки в одну сторону
TWIST_SOFT_MARGIN_TURNS = 0.25  # оборотов — запас: начинаем тормозить заранее
TWIST_UNWIND_DONE_TURNS = 0.1  # оборотов — раскрутка считается законченной


class TwistState(Enum):
    FREE = "free"  # вращать можно в обе стороны
    SLOW = "slow"  # близко к пределу: скорость в сторону закрутки снижена
    UNWIND = "unwind"  # предел: разрешено только обратное вращение


@dataclass(frozen=True)
class TwistCommand:
    state: TwistState
    turns: float  # накопленная закрутка, оборотов (+ вперёд, − назад)
    allowed_rate: float  # разрешённая скорость вращения, рад/с (со знаком)


class TwistLimiter:
    """Считает обороты и ограничивает команду скорости вращения клетки."""

    def __init__(
        self,
        limit_turns: float = TWIST_LIMIT_TURNS,
        soft_margin_turns: float = TWIST_SOFT_MARGIN_TURNS,
        unwind_done_turns: float = TWIST_UNWIND_DONE_TURNS,
    ) -> None:
        if limit_turns <= 0 or not 0 <= soft_margin_turns < limit_turns:
            raise ValueError("некорректные пределы закрутки")
        if not 0 < unwind_done_turns < limit_turns:
            raise ValueError("некорректный порог окончания раскрутки")
        self._limit = limit_turns
        self._soft = soft_margin_turns
        self._done = unwind_done_turns
        self._zero_angle: float | None = None
        self._turns = 0.0
        self._unwinding = False

    @property
    def turns(self) -> float:
        return self._turns

    def reset_zero(self, angle_rad: float) -> None:
        """Нулевая точка: кабель не закручен (ставит оператор при сборке)."""
        self._zero_angle = angle_rad
        self._turns = 0.0
        self._unwinding = False

    def update(self, angle_rad: float, requested_rate: float) -> TwistCommand:
        if not math.isfinite(angle_rad) or not math.isfinite(requested_rate):
            # Нет честного угла — вращение запрещено (слепая зона, не догадка).
            return TwistCommand(TwistState.UNWIND, self._turns, 0.0)
        if self._zero_angle is None:
            self.reset_zero(angle_rad)
        assert self._zero_angle is not None
        self._turns = (angle_rad - self._zero_angle) / (2 * math.pi)
        t = self._turns
        sign = 1.0 if t >= 0 else -1.0

        # Асимптота торможения не доходит до предела точно: порог с допуском 1e-3 об.
        if abs(t) >= self._limit - 1e-3:
            self._unwinding = True
        if self._unwinding and abs(t) <= self._done:
            self._unwinding = False

        toward = requested_rate * sign > 0  # команда увеличивает закрутку
        if self._unwinding:
            rate = 0.0 if toward else requested_rate
            return TwistCommand(TwistState.UNWIND, t, rate)
        edge = self._limit - self._soft
        if abs(t) >= edge and toward:
            k = max(0.0, (self._limit - abs(t)) / self._soft)  # soft>0: иначе edge=limit
            return TwistCommand(TwistState.SLOW, t, requested_rate * k)
        return TwistCommand(TwistState.FREE, t, requested_rate)
