import json
import math
from pathlib import Path

import pytest

from blueos.v45_guard import ALTITUDE, TWIST, V45Guard

TURN = 2 * math.pi


def _lines(p: Path) -> list[dict[str, str]]:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()]


def test_within_limits(tmp_path: Path) -> None:
    g = V45Guard(log_path=tmp_path / "j.jsonl")
    d = g.check(1.0, 0.0, 1.0)
    assert d.target_altitude_m == 1.0 and d.cage_rate == 1.0 and not d.warnings
    assert not (tmp_path / "j.jsonl").exists()


def test_altitude_warn_then_operator_allows(tmp_path: Path) -> None:
    p = tmp_path / "j.jsonl"
    g = V45Guard(log_path=p)
    d = g.check(3.0, 0.0, 0.0)
    assert d.target_altitude_m == 1.5 and d.warnings
    g.check(3.0, 0.0, 0.0)  # предупреждение не повторяется в журнале
    g.operator_allow(ALTITUDE, "Гаврилов", "крыша высокая")
    d = g.check(3.0, 0.0, 0.0)
    assert d.target_altitude_m == 3.0 and d.overridden == (ALTITUDE,)
    ev = [r["event"] for r in _lines(p)]
    assert ev == ["warning", "operator_allow", "exceeded_by_operator"]
    assert _lines(p)[-1]["responsibility"] == "оператор"
    assert _lines(p)[-1]["operator"] == "Гаврилов"
    g.check(1.0, 0.0, 0.0)  # вернулись в пределы — разрешение сгорело
    assert _lines(p)[-1]["event"] == "operator_allow_expired"
    assert g.check(3.0, 0.0, 0.0).target_altitude_m == 1.5
    g.operator_allow(ALTITUDE, "Гаврилов", "ещё раз")
    g.operator_revoke(ALTITUDE)
    g.operator_revoke(ALTITUDE)
    assert g.check(3.0, 0.0, 0.0).target_altitude_m == 1.5
    assert g.check(1.0, 0.0, 0.0).warnings == ()


def test_twist_warn_and_override() -> None:
    g = V45Guard()
    g.check(1.0, 0.0, 0.0)
    d = g.check(1.0, 3.0 * TURN, 1.0)
    assert d.cage_rate == 0.0 and d.warnings
    g.operator_allow(TWIST, "op", "размотаю вручную")
    d = g.check(1.0, 3.1 * TURN, 1.0)
    assert d.cage_rate == 1.0 and d.overridden == (TWIST,)
    assert g.check(1.0, 3.1 * TURN, -1.0).cage_rate == -1.0


def test_bad_override() -> None:
    g = V45Guard()
    with pytest.raises(ValueError):
        g.operator_allow("x", "op", "r")
    with pytest.raises(ValueError):
        g.operator_allow(ALTITUDE, " ", "r")


def test_main_tick_runs_guard() -> None:
    from blueos.main import BoreasController

    c = BoreasController(simulate=True)
    c.target_altitude_m = 4.0
    c._tick()
    assert c.v45_decision is not None
    assert c.v45_decision.target_altitude_m == 1.5 and c.v45_decision.warnings


def test_journal_onboard_and_gcs(tmp_path: Path) -> None:
    gcs: list[str] = []
    g = V45Guard(log_path=tmp_path / "j.jsonl", gcs_journal=gcs.append)
    g.check(3.0, 0.0, 0.0)
    assert len(gcs) == 1 and len(_lines(tmp_path / "j.jsonl")) == 1
