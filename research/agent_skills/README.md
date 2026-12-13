# Навыки агентов для «Борея»: установка и доп. поиск инженерных навыков (2026-12-13)

Основа — файлы оператора «ТОП99_НАВЫКОВ_АГЕНТОВ» и «ПРОМПТ_ХОР_ГУРУ_ПОИСК_НАВЫКОВ» (2026-12-13), адаптированы под проект привязного дрона-снегоуборщика.

## 1. Адаптация промпта хора (что изменено)
- **Цель отбора.** Вместо книг и переводов главное — инженерия «Борея»: CAD (OpenSCAD), CFD винтов и клетки, прочность каркаса, MAVLink/ArduPilot, PCB, единицы и материалы, ревью кода с безопасностью 400 В.
- **Группы хора.** Добавлены «аэродинамик (CFD)», «прочнист», «электробезопасность 400 В» и «полётчик ArduPilot».
- **Красная линия.** Навык, который может армить или взлетать на реальном аппарате без подтверждения человека, не ставится.

## 2. Проверка до установки (что сделано честно)
1. Источник и коммит записаны в `MANIFEST.txt`: клон `--depth 1`, исходники в `/home/user/skills-src/` (не стираются).
2. Сканер-регэксп по `curl/wget/rm -rf/eval(/base64 -d/.ssh/API_KEY/sudo`. Все совпадения прочитаны: инструкции установки, тестовые строки, загрузка шрифтов, `eval` как имя функции — вредного не найдено.
3. **НЕ выполнено:** `snyk/agent-scan` и `skill-validator` склонированы, но не запускались. `SKILL.md` целиком прочитаны не все. Пробный прогон с замером «до/после» не делался.
4. Лицензии записаны в `MANIFEST.txt`. Принятие лицензий — под ответственность оператора.

## 3. Установлено в `~/.claude/skills` (31 навык)
- **T1 из списка оператора (18):** pdf, docx, pptx, skill-creator, deep-research (hyperresearch), kami, translate-book, anti-entropy-governance, secure-planning-with-files, karpathy-llm-wiki, context-doctor, context-compression, review-local-changes, review-pr, traiage-review, playwright-cli, android-ui-check, code-review-gate-zh.
- **Доп. инженерные, по поиску (13):** openscad (mitsuhiko/agent-stuff), parametric-3d-printing (flowful-ai/cad-skill), openfoam-cfd, ansys-simulation, comsol-multiphysics, fluid-dynamics-workflow, structural-analysis-workflow, turbulence-models-db, material-properties-db, unit-converter, pint-units, scipy-optimization, pyvista-visualization (soljourner/claude-engineering-skills).

## 4. Найдено, но не поставлено
| Запись | Почему |
|---|---|
| andreahaku/openscad_claude_skill | нет лицензии: по умолчанию все права у автора |
| clawhub luweiliao/ardupilot | армит и взлетает без подтверждения человека (по отзыву сканера) — красная линия |
| mavctl (PyPI) | MAVLink CLI для агентов. Полезен для SITL; ставить только с SITL, не с реальным аппаратом |
| codeberg dorkian_gray pcb-engineer (KiCad) | не на GitHub, нужна отдельная проверка; к делу, когда дойдёт BACKLOG B-5 |
| skills.sh uav-drone-security | наступательная безопасность, проекту не нужна |

## 5. Инструменты дев-сервера (песочницы)
Установлены OpenFOAM 1912 (`simpleFoam`, `/usr/share/openfoam/etc/bashrc`) и gmsh 4.12.1. Правило CLAUDE.md: ничего из этого не стирается.

Источники поиска: mavlink.io/CLAUDE.html, pypi.org/project/mavctl, clawhub.ai/luweiliao/ardupilot, github.com/andreahaku/openscad_claude_skill, github.com/flowful-ai/cad-skill, skills.sh/soljourner/claude-engineering-skills/openfoam-cfd, claudeskills.info/skills/mitsuhiko/agent-stuff/openscad, codeberg.org/dorkian_gray/claude-skills.
