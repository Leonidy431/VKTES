# Песочница и дев-сервер «Борея»: что установлено и где лежит

**ТАБУ №1 (`CLAUDE.md`):** отсюда ничего не стирается. Удаляет только оператор своим словом.
Машинная опись — `docs/SANDBOX_INVENTORY.json`, собирается командой `python3 scripts/sandbox/inventory.py` (скрипт только читает систему).

## Среды и инструменты
| Что | Версия | Зачем | Где используется |
|---|---|---|---|
| OpenFOAM (ESI) | 1912 (`/usr/share/openfoam/etc/bashrc`) | CFD: продувка расчёски | `calc/cfd_comb/case` |
| gmsh | 4.12.1 | сетки для OpenFOAM | `calc/cfd_comb/comb.geo` |
| OpenSCAD + xvfb | 2021.01 | модель клетки, рендеры PNG | `hardware/openscad/` |
| Python 3.11, numpy, ruff, mypy, pytest, pytest-cov | — | код BlueOS, расчёты, проверки | `blueos/`, `calc/`, `tests/` |
| gh, git | — | ветки, PR, проверка CI | — |

## Репозитории и каталоги
| Путь | Что | Зачем |
|---|---|---|
| `/home/user/vktes` | этот репо (VKTES) | основная работа |
| `/home/user/ludus` | клон ludus (только чтение, кроме своих веток `claude/*`) | технологии для реестра 999, правила |
| `/home/user/leonidy431` | служебный каталог | не трогать |
| `/home/user/skills-src/` | исходники 19 репо навыков, `MANIFEST.txt` (коммиты, лицензии), `INSTALLED.txt` | происхождение навыков |
| `~/.claude/skills/` | 31 установленный навык + служебные | навыки агента (`research/agent_skills/`) |
| `/home/user/actions-runner-vktes` | раннер GitHub Actions (регистрация не прошла, 403 прокси) | ТАБУ раннера в `CLAUDE.md` |

## Ветки с работой этой сессии
- VKTES `claude/platform-search` — модель v2–v4.4, ТЗ, расчёты `calc/`, сборка и покупки `hardware/*.md`.
- VKTES `claude/research-omni-sphere` — исследование подвески шара, навыки, правки CI.
- VKTES `local/registry-999-private` — только локально (реестр 999 с приватными данными ludus; в публичный VKTES не пушится).
- ludus `claude/registry-999-2026-12-13` — реестр 999.

## Правки кода в этой итерации
- `scripts/sandbox/inventory.py` — новый, только чтение; ruff и mypy --strict чистые.
- `calc/` — приведено к ruff format.
