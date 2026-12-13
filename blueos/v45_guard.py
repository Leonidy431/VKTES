"""Пределы v4.5 с решением оператора (слово оператора 2026-12-13:
«предупреждай оператора и дай ему решить под его ответственность, в лог это пиши»).

Пределы: потолок высоты V45_MAX_ALTITUDE_M и закрутка кабеля ±3 об. (ось клетки).
Пока оператор не решил — действует безопасное значение (предел) и идёт
предупреждение. Если оператор разрешил превышение — команда проходит как есть,
а в журнал пишется кто, когда, что и почему: «под ответственность оператора».
Журнал — JSONL, только дописывается. Без блокирующего I/O, кроме записи строки.
"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from .config import V45_MAX_ALTITUDE_M
from .twist_limiter import TwistLimiter, TwistState
from .variant_v45 import clamp_altitude_target

logger = logging.getLogger("blueos.v45_guard")

ALTITUDE = "altitude_ceiling"
TWIST = "cable_twist"


@dataclass(frozen=True)
class GuardDecision:
    target_altitude_m: float
    cage_rate: float
    warnings: tuple[str, ...]
    overridden: tuple[str, ...]


@dataclass
class _Override:
    operator: str
    reason: str
    t: float


@dataclass
class V45Guard:
    log_path: Path | None = None  # журнал на борту
    gcs_journal: Callable[[str], object] | None = None  # копия на наземную станцию
    twist: TwistLimiter = field(default_factory=TwistLimiter)
    notify: Callable[[str], object] | None = None
    _overrides: dict[str, _Override] = field(default_factory=dict)
    _warned: set[str] = field(default_factory=set)
    _used: dict[str, bool] = field(default_factory=dict)

    def operator_allow(self, limit: str, operator: str, reason: str) -> None:
        """Оператор разрешает превышение предела под свою ответственность."""
        if limit not in (ALTITUDE, TWIST):
            raise ValueError(f"неизвестный предел: {limit}")
        if not operator.strip() or not reason.strip():
            raise ValueError("нужны имя оператора и причина")
        self._overrides[limit] = _Override(operator, reason, time.time())
        self._journal("operator_allow", limit, operator=operator, reason=reason)

    def operator_revoke(self, limit: str) -> None:
        if self._overrides.pop(limit, None) is not None:
            self._journal("operator_revoke", limit)

    def check(
        self, target_altitude_m: float, cage_angle_rad: float, cage_rate: float
    ) -> GuardDecision:
        warnings: list[str] = []
        overridden: list[str] = []

        alt = clamp_altitude_target(target_altitude_m)
        if alt != target_altitude_m and target_altitude_m > V45_MAX_ALTITUDE_M:
            msg = f"высота {target_altitude_m:.2f} м > потолка {V45_MAX_ALTITUDE_M} м"
            if ALTITUDE in self._overrides:
                alt = target_altitude_m
                overridden.append(ALTITUDE)
                self._used[ALTITUDE] = True
                self._journal("exceeded_by_operator", ALTITUDE, detail=msg)
            else:
                warnings.append(msg + " — ограничено, решение за оператором")
                self._warn_once(ALTITUDE, msg)
        else:
            self._warned.discard(ALTITUDE)
            self._expire(ALTITUDE)

        tw = self.twist.update(cage_angle_rad, cage_rate)
        rate = tw.allowed_rate
        if tw.state is not TwistState.FREE and rate != cage_rate:
            msg = f"закрутка кабеля {tw.turns:+.2f} об. ({tw.state.value})"
            if TWIST in self._overrides:
                rate = cage_rate
                overridden.append(TWIST)
                self._used[TWIST] = True
                self._journal("exceeded_by_operator", TWIST, detail=msg)
            else:
                warnings.append(msg + " — ограничено, решение за оператором")
                self._warn_once(TWIST, msg)
        else:
            self._warned.discard(TWIST)
            self._expire(TWIST)

        return GuardDecision(alt, rate, tuple(warnings), tuple(overridden))

    def _expire(self, limit: str) -> None:
        # Разрешение — на один раз: вернулись в пределы → разрешение сгорает.
        if limit in self._overrides and self._used.get(limit):
            del self._overrides[limit]
            self._used.pop(limit, None)
            self._journal("operator_allow_expired", limit)

    def _warn_once(self, limit: str, msg: str) -> None:
        if limit not in self._warned:
            self._warned.add(limit)
            logger.warning("ПРЕДУПРЕЖДЕНИЕ ОПЕРАТОРУ: %s", msg)
            if self.notify is not None:
                self.notify(msg)
            self._journal("warning", limit, detail=msg)

    def _journal(self, event: str, limit: str, **kw: str) -> None:
        rec = {"t": time.time(), "event": event, "limit": limit, **kw}
        if event in ("operator_allow", "exceeded_by_operator"):
            rec["responsibility"] = "оператор"
            ov = self._overrides.get(limit)
            if ov is not None:
                rec.setdefault("operator", ov.operator)
        logger.warning("ЖУРНАЛ v4.5: %s", rec)
        line = json.dumps(rec, ensure_ascii=False)
        if self.gcs_journal is not None:
            self.gcs_journal(line)
        if self.log_path is not None:
            with self.log_path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
