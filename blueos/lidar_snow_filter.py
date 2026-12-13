"""Фильтр лидара TFmini Plus от падающего снега (v4.5).

Падающий снег и метель дают ложные КОРОТКИЕ отсчёты (луч упирается в снежинку).
Метод (выбран из пула: среднее / медиана / медиана+отбраковка скачков / Калман —
медиана+отбраковка проще и устойчива к выбросам, O(N) при N=5):
- отбрасываем нечисловые и вне диапазона 0,1–12 м;
- отбрасываем скачок вниз > MAX_STEP_M относительно прошлой оценки;
- оценка — медиана окна из WINDOW принятых отсчётов;
- слишком мало принятых — оценки нет (None), догадка не выдаётся.
"""

from __future__ import annotations

import math
from collections import deque
from statistics import median

LIDAR_MIN_M = 0.1
LIDAR_MAX_M = 12.0
WINDOW = 5
MAX_STEP_M = 0.3  # м за отсчёт — быстрее вниз аппарат не движется
MAX_REJECT_STREAK = 10  # подряд отброшено — снег/залепило, сброс оценки


class LidarSnowFilter:
    def __init__(self) -> None:
        self._buf: deque[float] = deque(maxlen=WINDOW)
        self._est: float | None = None
        self._rejects = 0

    @property
    def estimate(self) -> float | None:
        return self._est

    def update(self, range_m: float) -> float | None:
        ok = math.isfinite(range_m) and LIDAR_MIN_M <= range_m <= LIDAR_MAX_M
        if ok and self._est is not None and self._est - range_m > MAX_STEP_M:
            ok = False  # резкий «приближение» — снежинка
        if not ok:
            self._rejects += 1
            if self._rejects >= MAX_REJECT_STREAK:
                self._buf.clear()
                self._est = None
            return self._est
        self._rejects = 0
        self._buf.append(range_m)
        if len(self._buf) >= 3:
            self._est = median(self._buf)
        return self._est
