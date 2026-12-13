"""
Режим CAGE_MILL — дрон в защитной сетке, рубящие винты (концепт).

Несущие винты сверху закрыты сеткой. Нижний ярус рубящих винтов из
ударостойкого полимера измельчает снег, кожух выбрасывает его вбок.
Опорное кольцо-полоз ниже плоскости рубящих винтов гарантирует зазор
до кровли, а разгрузка тягой ограничивает давление на крышу.

Ограничения концепта (см. platform-search/variants/README.md):
- удельная энергия резки снега — допущение, режим выключен по умолчанию;
- мокрый снег не допускается (забивание сетки);
- лёд на лопастях обнаруживается по вибрации → немедленный выход.
"""

import enum
import logging
from dataclasses import dataclass

from . import config

logger = logging.getLogger(__name__)

G = 9.81


class MillStatus(enum.Enum):
    OK = "OK"  # продолжать продвижение
    HOLD = "HOLD"  # зазор мал — остановить продвижение, увеличить разгрузку
    ABORT = "ABORT"  # вибрация/повреждение — выход из режима


@dataclass
class MillAssessment:
    """Оценка применимости режима для текущих условий."""

    allowed: bool
    reason: str
    rate_m2h: float
    contact_pressure_kpa: float


class CageMillController:
    """Логика режима CAGE_MILL без привязки к железу."""

    def __init__(self) -> None:
        self._active = False
        self._hold_count = 0

    @property
    def is_active(self) -> bool:
        return self._active

    @property
    def hold_count(self) -> int:
        return self._hold_count

    def start(self) -> None:
        self._active = True
        self._hold_count = 0
        logger.info("CAGE_MILL: старт")

    def stop(self) -> None:
        self._active = False
        logger.info("CAGE_MILL: стоп")

    @staticmethod
    def is_snow_allowed(snow_type: str) -> bool:
        return snow_type in config.CAGE_MILL_ALLOWED_SNOW

    @staticmethod
    def contact_pressure_kpa(total_mass_kg: float, unload_fraction: float) -> float:
        """Давление опорного кольца на кровлю при заданной разгрузке тягой."""
        load_n = (1.0 - unload_fraction) * total_mass_kg * G
        return load_n / config.CAGE_MILL_CONTACT_AREA_M2 / 1000.0

    @staticmethod
    def estimate_rate_m2h(
        avail_power_kw: float,
        hover_power_kw: float,
        snow_density_kg_m3: float,
        depth_m: float,
    ) -> float:
        """Производительность: минимум из ограничения мощностью и геометрией."""
        spare_w = (avail_power_kw - hover_power_kw) * 1000.0
        if spare_w <= 0 or snow_density_kg_m3 <= 0 or depth_m <= 0:
            return 0.0
        per_m2 = config.CAGE_MILL_CUT_ENERGY_J_PER_KG * snow_density_kg_m3 * depth_m
        rate_power = spare_w / per_m2 * 3600.0
        rate_geom = config.CAGE_MILL_SWATH_M * config.CAGE_MILL_SPEED_MS * 3600.0
        return min(rate_power, rate_geom)

    def assess(
        self,
        snow_type: str,
        snow_density_kg_m3: float,
        depth_m: float,
        avail_power_kw: float,
        hover_power_kw: float,
        drone_mass_kg: float,
    ) -> MillAssessment:
        total = drone_mass_kg + config.CAGE_MILL_CAGE_MASS_KG
        pressure = self.contact_pressure_kpa(total, config.CAGE_MILL_UNLOAD_FRACTION)
        if not self.is_snow_allowed(snow_type):
            return MillAssessment(False, f"снег {snow_type} не допускается", 0.0, pressure)
        if pressure > config.CAGE_MILL_MAX_CONTACT_PRESSURE_KPA:
            return MillAssessment(False, "давление на кровлю выше допустимого", 0.0, pressure)
        rate = self.estimate_rate_m2h(avail_power_kw, hover_power_kw, snow_density_kg_m3, depth_m)
        if rate <= 0:
            return MillAssessment(False, "нет запаса мощности", 0.0, pressure)
        return MillAssessment(True, "OK", rate, pressure)

    def check(self, blade_clearance_mm: float, vibration_rms_g: float) -> MillStatus:
        """Проверка на каждом такте: вибрация важнее зазора."""
        if vibration_rms_g >= config.CAGE_MILL_VIBRATION_ABORT_G:
            logger.warning("CAGE_MILL: вибрация %.2f g — ABORT", vibration_rms_g)
            return MillStatus.ABORT
        if blade_clearance_mm < config.CAGE_MILL_MIN_BLADE_CLEARANCE_MM:
            self._hold_count += 1
            logger.warning("CAGE_MILL: зазор %.0f мм — HOLD", blade_clearance_mm)
            return MillStatus.HOLD
        return MillStatus.OK
