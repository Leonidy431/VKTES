"""Предупреждения оператору v4.5 по трём каналам (слово оператора 2026-12-13:
«на экране наземной станции, звуком на пульте и в Telegram — все три»).

Каналы независимы: отказ одного не мешает остальным (ошибка пишется в лог).
- экран станции: MAVLink STATUSTEXT (severity WARNING) через функцию отправки;
- звук на пульте: MAVLink PLAY_TUNE (мелодия-сирена);
- Telegram: HTTP Bot API; токен и chat_id — ТОЛЬКО из окружения
  (BOREAS_TG_TOKEN, BOREAS_TG_CHAT), в репо и логах не появляются.
Отправители передаются функциями — тест без сети и без автопилота.
"""

from __future__ import annotations

import json
import logging
import os
import urllib.request
from collections.abc import Callable, Sequence

logger = logging.getLogger("blueos.operator_alerts")

ALERT_TUNE = "MFT200L8O5CECECE"  # три коротких двойных сигнала (QBasic-нотация ArduPilot)
STATUSTEXT_MAX = 50  # байт в поле text MAVLink STATUSTEXT

Sink = Callable[[str], None]


def gcs_screen_sink(send_statustext: Callable[[str], None]) -> Sink:
    def _sink(msg: str) -> None:
        send_statustext(msg.encode("utf-8")[:STATUSTEXT_MAX].decode("utf-8", "ignore"))

    return _sink


def pult_sound_sink(play_tune: Callable[[str], None]) -> Sink:
    def _sink(_msg: str) -> None:
        play_tune(ALERT_TUNE)

    return _sink


def _http_post(url: str, body: bytes) -> None:  # pragma: no cover - сеть
    req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3):
        pass


def telegram_sink(
    post: Callable[[str, bytes], None] = _http_post,
    env: dict[str, str] | None = None,
) -> Sink | None:
    """None, если токен/чат не заданы в окружении (канал честно выключен)."""
    e = os.environ if env is None else env
    token, chat = e.get("BOREAS_TG_TOKEN", ""), e.get("BOREAS_TG_CHAT", "")
    if not token or not chat:
        logger.warning("Telegram выключен: нет BOREAS_TG_TOKEN/BOREAS_TG_CHAT")
        return None
    url = f"https://api.telegram.org/bot{token}/sendMessage"

    def _sink(msg: str) -> None:
        post(url, json.dumps({"chat_id": chat, "text": "Борей v4.5: " + msg}).encode())

    return _sink


class OperatorAlerts:
    def __init__(self, sinks: Sequence[Sink | None]) -> None:
        self._sinks = [s for s in sinks if s is not None]

    def __call__(self, msg: str) -> int:
        """Разослать; вернуть число каналов, куда ушло без ошибки."""
        ok = 0
        for s in self._sinks:
            try:
                s(msg)
                ok += 1
            except Exception:  # канал упал — остальные работают
                logger.exception("канал предупреждений отказал")
        return ok
