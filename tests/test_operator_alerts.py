from blueos.operator_alerts import (
    ALERT_TUNE,
    OperatorAlerts,
    gcs_screen_sink,
    pult_sound_sink,
    telegram_sink,
)
from blueos.v45_guard import V45Guard


def test_three_channels_and_failure_isolated() -> None:
    screen: list[str] = []
    tunes: list[str] = []
    posts: list[tuple[str, bytes]] = []

    def bad(_m: str) -> None:
        raise RuntimeError("нет связи")

    tg = telegram_sink(
        lambda u, b: posts.append((u, b)), {"BOREAS_TG_TOKEN": "T", "BOREAS_TG_CHAT": "1"}
    )
    a = OperatorAlerts([gcs_screen_sink(screen.append), pult_sound_sink(tunes.append), tg, bad])
    assert a("высота " + "x" * 80) == 3
    assert len(screen[0].encode()) <= 50 and tunes == [ALERT_TUNE]
    assert b"chat_id" in posts[0][1]


def test_telegram_off_without_env() -> None:
    assert telegram_sink(env={}) is None
    assert OperatorAlerts([None])("x") == 0


def test_guard_notifies_once() -> None:
    got: list[str] = []
    g = V45Guard(notify=got.append)
    g.check(3.0, 0.0, 0.0)
    g.check(3.0, 0.0, 0.0)
    assert len(got) == 1
