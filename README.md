# Проект «Борей» (Project Boreas)

> Автономный дрон-снегоуборщик с наземной суперконденсаторной станцией для очистки крыш от снега.

---

## Оглавление

- [Концепция](#концепция)
- [Раздел 1. Конструкция отвала (The Blade)](#раздел-1-конструкция-отвала-the-blade)
- [Раздел 2. Энергетическая установка (Supercapacitor Ground Station)](#раздел-2-энергетическая-установка-supercapacitor-ground-station)
- [Раздел 3. Лётная платформа (Aerosleigh Drone)](#раздел-3-лётная-платформа-aerosleigh-drone)
- [Раздел 4. Регламент работы (Operations)](#раздел-4-регламент-работы-operations)
- [Раздел 5. Модуль BlueOS — Полуавтоматическое управление](#раздел-5-модуль-blueos--полуавтоматическое-управление)
- [Чек-лист для закупки](#чек-лист-для-закупки)
- [Структура проекта](#структура-проекта)

---

## Концепция

**Проблема:** Очистка крыш от снега — тяжёлый и опасный ручной труд. Существующие дроны не способны работать в режиме «тягача» из-за ограниченной ёмкости аккумуляторов.

**Решение:** Привязной дрон на лыжах с клиновидным отвалом, питающийся от наземной суперконденсаторной станции через силовой кабель (tether). Станция заряжается от обычной бытовой розетки 220В/16А и выдаёт импульсную мощность до 15 кВт.

**Цикл работы:** Зарядка (2 мин) → Взлёт и посадка на крышу → Толкание снега к краю (30–45 сек) → Возврат на зарядку.

---

## Раздел 1. Конструкция отвала (The Blade)

**Задача:** Создать форму, которая не опрокинет дрон при ударе о препятствие и будет сбрасывать снег, а не накапливать его.

### 1.1. Геометрия и форма

| Параметр | Значение |
|---|---|
| Тип | Клиновидный отвал (V-plow) |
| Угол атаки клина | 90° (по 45° в каждую сторону от оси движения) |
| Профиль ножа | Эллиптический (вогнутый внутрь) — снег закручивается и выбрасывается в стороны |
| Ширина захвата | 1200 мм (шире базы лыж на 10 см с каждой стороны) |
| Высота отвала | 300 мм |

```
        ┌── 1200 мм ──┐
        │              │
   ═══╗      V-plow      ╔═══
      ╚══════╗  ╔══════╝
             ║  ║  ← Ось движения
        ─────╨──╨─────
        │   Лыжня    │
        └── 1000 мм ──┘
```

**Обоснование угла 90°:** Оптимальный компромисс между «разрезанием» сугроба и минимизацией лобового сопротивления. Более острый угол потребует большей горизонтальной тяги; более тупой — создаст «стену» перед дроном.

### 1.2. Материалы и вес

| Компонент | Материал | Обоснование |
|---|---|---|
| Корпус отвала | Поликарбонат (монолитный) 4–5 мм или UHMWPE | Снег не липнет, не трескается на морозе (карбон хрупок на удар) |
| Кромка (нож) | Сменная полоса — резина ТМКЩ (твёрдая) или полиуретан | Жёсткий металл запрещён: зацеп за гвоздь/шуруп на крыше вызовет аварию |
| **Общий вес узла** | **≤ 3.5 кг** | — |

### 1.3. Система крепления и защиты (Anti-Crash)

- **Точки крепления:** Отвал крепится **строго к лыжам (шасси)**, а не к раме дрона. Вектор тяги проходит через центр отвала.
- **Механизм «Плавающий нож»:** Вертикальный ход 5–10 см для огибания неровностей крыши без подъёма самого дрона.
- **Защита от опрокидывания:** Магнитные размыкатели или срезные болты (пластиковые). Порог срабатывания — **40 кг**. При ударе в трубу/парапет отвал отстёгивается, дрон перелетает препятствие.

```
 Нормальный режим:          При ударе (>40 кг):
 ┌──────────┐               ┌──────────┐
 │  ДРОН    │               │  ДРОН ↗  │  (перелёт)
 ├──────────┤               ├──────────┤
 │  ЛЫЖИ   │───[магнит]───│  ОТВАЛ   │  (отстёгнут)
 └──────────┘               └──────────┘
```

---

## Раздел 2. Энергетическая установка (Supercapacitor Ground Station)

**Задача:** Обеспечить импульсную мощность **15 кВт** при входном ограничении **3.5 кВт** (бытовая розетка).

### 2.1. Расчёт банка суперконденсаторов

| Параметр | Значение |
|---|---|
| Требуемый запас энергии | 600 кДж (40–60 сек на полной тяге) |
| Базовый модуль | Maxwell BMOD0165 P048 (48V, 165F) |
| Энергия одного модуля | ~190 кДж (53 Вт·ч) |
| Вес модуля | 13.5 кг |
| Конфигурация | **3 модуля параллельно** |
| Итоговая ёмкость | **495 Ф при 48В** |
| Итоговая энергия | **~570 кДж** |
| Общий вес батареи | **~41 кг** (стационарная) |

Формула запасённой энергии:

```
E = ½ × C × V² = ½ × 495 × 48² = 570 240 Дж ≈ 570 кДж
```

### 2.2. Схема преобразования (Circuit Topology)

Напряжение на конденсаторах падает с 48В до 24В по мере разряда. Необходим DC/DC преобразователь с широким входным диапазоном.

```
 ┌─────────────┐     ┌──────────────┐     ┌──────────────────┐     ┌─────────┐
 │  220V AC    │────→│  AC/DC PSU   │────→│  Банк ионисторов │────→│  HV     │
 │  (Розетка)  │     │  48V / 3 кВт │     │  495F / 48V      │     │  Boost  │
 │  16A max    │     │  CC/CV заряд │     │  570 кДж         │     │  DC/DC  │
 └─────────────┘     └──────────────┘     └──────────────────┘     └────┬────┘
                                                                        │
                                                                   400V DC
                                                                        │
                                                                   ┌────┴────┐
                                                                   │  Кабель │
                                                                   │  50 м   │
                                                                   │  2×6мм² │
                                                                   └────┬────┘
                                                                        │
                                                                   ┌────┴────┐
                                                                   │  ДРОН   │
                                                                   └─────────┘
```

**Ступени преобразования:**

1. **Вход (зарядка):** Блок питания AC/DC 220V → 48V (3000 Вт). Ограничение тока заряда (CC/CV), чтобы не выбить автомат.
2. **Банк ионисторов:** Шина 48В.
3. **HV Boost Converter (сердце системы):**
   - Вход: 24–50V DC (wide input)
   - Выход: **400V DC** (стабилизированное)
   - Мощность: 15–20 кВт пик
   - Рекомендация: серверные БП Eltek/Huawei в режиме Boost, либо IGBT-сборка с управлением на STM32

### 2.3. Кабель (Tether)

| Параметр | Значение |
|---|---|
| Напряжение | 400V DC |
| Ток | 15000 Вт / 400 В = **37.5 А** |
| Сечение | 2 × 6 мм² (AWG 10) |
| Тип | КГтп-ХЛ (морозостойкий) или ROV-кабель (кевларовая жила) |
| Длина | **50 метров** |
| Потери напряжения | ~15–20 В (приемлемо) |

---

## Раздел 3. Лётная платформа (Aerosleigh Drone)

**Задача:** Обеспечить выживаемость аппарата при работе в режиме «тягач».

### 3.1. Компоновка (Airframe)

| Параметр | Значение |
|---|---|
| Схема | Октокоптер X8 (соосные винты) или гексакоптер |
| Центровка | Задняя — передняя часть (камера) приподнята на лыжах |
| Горизонтальная тяга | За счёт наклона вектора тяги, а не всего корпуса |
| Альтернатива | 2 маршевых импеллера (EDF) сзади |

**Принцип работы на земле:** Дрон не наклоняется целиком (как в полёте). Вместо этого используется горизонтальная составляющая тяги от задней центровки. Это сохраняет устойчивость на лыжах.

### 3.2. Винто-моторная группа (ВМГ)

| Компонент | Спецификация |
|---|---|
| Моторы | T-Motor U10 II или U12 (KV 100), IP55 |
| Пропеллеры | 28–30 дюймов |
| Бортовой конвертер | Vicor BCM (Bus Converter Module) |
| Вход конвертера | 400V DC (с кабеля) |
| Выход на ESC | 12–14S (50–60В) |
| КПД конвертера | **98%** |
| Вес конвертера | ~200 г |

### 3.3. Шасси (Лыжи)

| Параметр | Значение |
|---|---|
| Длина лыж | 1.5 м |
| Подошва | Тефлон (PTFE) |
| Расстояние между лыжами | 1.0 м |
| Тип | Широкие «снегоходные» |

---

## Раздел 4. Регламент работы (Operations)

### Фаза 1: Зарядка («Накопление гнева»)

```
[██████████░░░░░░░░░░] 50%  ← Зарядка ионисторов
```

- Дрон стоит на земле / сидит на крыше (винты выключены)
- Наземная станция тянет **16А** из розетки
- Время: **120–150 секунд**
- Индикация: зелёный свет на станции (**Ready to Burst**)

### Фаза 2: Удар («Высвобождение»)

```
[████████████████████] 100%  ← BURST MODE
```

1. Пилот поднимает дрон (вертикальный взлёт, потребление ~5 кВт)
2. Посадка на точку начала очистки
3. Включение режима **"Bulldozer"**: винты на 90–100% мощности → горизонтальная тяга
4. Дрон толкает снеговой пласт к краю крыши
5. Время работы: **30–45 секунд**

### Фаза 3: Отход

```
[████░░░░░░░░░░░░░░░░] 20%  ← LOW POWER — ожидание
```

- Напряжение на конденсаторах падает до **24В** → сигнал пилоту
- Дрон взлетает вертикально или остаётся на месте
- Переход в режим ожидания (**Low Power**)
- Станция начинает новый цикл зарядки

### Диаграмма рабочего цикла

```
Мощность
  15кВт ┤         ┌─────┐
        │         │BURST│
        │         │     │
   5кВт ┤    ┌───┐│     │┌───┐
        │    │FLY││     ││FLY│
   3кВт ├────┤   ├┤     ├┤   ├────── (зарядка)
        │CHRG│   ││     ││   │CHRG
      0 └────┴───┴┴─────┴┴───┴──────→ Время
        0   120s 150s  180s 195s 315s
```

---

## Раздел 5. Модуль BlueOS — Полуавтоматическое управление (v0.2)

Модуль **BlueOS** — программный компонент, работающий поверх ArduPilot (полётный контроллер Cube Orange+). Обеспечивает полуавтоматический режим с адаптивным управлением углом наклона, импульсным режимом тяги, тепловизионной классификацией снега, электробезопасностью 400В и резервным питанием.

### 5.1. Архитектура модуля

```
┌──────────────────────────────────────────────────────────────────┐
│                        BlueOS (v0.2)                             │
│                                                                  │
│  ┌────────────┐ ┌──────────┐ ┌────────────┐ ┌───────────────┐  │
│  │ Perception │ │ Planner  │ │   Power    │ │    Safety     │  │
│  │ + Thermal  │→│ + Hover  │→│  Manager   │ │   Monitor     │  │
│  │ (Hailo AI) │ │   Blow   │ │ + Backup   │ │ (GFCI/AFCI)  │  │
│  └─────┬──────┘ └────┬─────┘ └─────┬──────┘ └──────┬────────┘  │
│        │             │             │               │            │
│  ┌─────┴─────┐ ┌─────┴─────┐                                   │
│  │   Tilt    │ │   Burst   │                                    │
│  │Controller │ │ Vibrator  │                                    │
│  │ (0°–30°)  │ │ (импульсы)│                                    │
│  └─────┬─────┘ └─────┬─────┘                                   │
│        │             │                                          │
│  ┌─────┴─────────────┴──────────────────────────────┐           │
│  │              MAVLink / DroneKit Interface          │           │
│  └──────────────────────┬────────────────────────────┘           │
└─────────────────────────┼────────────────────────────────────────┘
                          │
                   ┌──────┴──────┐
                   │  ArduPilot  │
                   │ Cube Orange+│
                   └─────────────┘
```

### 5.2. Модуль восприятия (Perception + Thermal Analyzer)

Камера (вниз) + LiDAR + **тепловизор FLIR Lepton 3.5** + **Hailo-8L** (13 TOPS):
- **Определение границ крыши** (edge detection)
- **Обнаружение препятствий** (трубы, антенны, парапеты)
- **Обнаружение СКРЫТЫХ препятствий** под снегом (по тепловой аномалии: труба ΔT ≥5°C, вентиляция ΔT ≥10°C)
- **Классификация типа снега** по тепловой сигнатуре через Hailo AI:

| Тип снега | Температура | Плотность | Режим очистки |
|---|---|---|---|
| POWDER (рыхлый) | -15...-3 °C | ~100-200 кг/м³ | HOVER_BLOW (≤150 мм) или BULLDOZER 15° |
| SETTLED (слежавшийся) | -8...-1 °C | ~350 кг/м³ | BULLDOZER 23° + PULSED |
| WET (мокрый) | -3...+1 °C | ~500 кг/м³ | BULLDOZER 28° + HAMMER (если ≤200 мм) |
| ICE (наледь) | -5...0 °C | ~800 кг/м³ | SKIP (дрон не справится) |

### 5.3. Контроллер угла наклона (Tilt Controller)

Адаптивное управление углом наклона рамы для создания горизонтальной тяги:

```
Наклон   Горизонтальная   Вертикальная   Применение
  10°        8.7 кгс        49.2 кгс     Только пух
  15°       12.9 кгс        48.3 кгс     Свежий снег ≤20 см
  20°       17.1 кгс        47.0 кгс     Свежий снег ≤30 см
  25°       21.1 кгс        45.3 кгс     Лёгкий слежавшийся
  30°       25.0 кгс        43.3 кгс     Предел (взлёт затруднён)
```

- Автоматический подбор угла по типу снега от тепловизора
- Адаптация по скорости: если дрон замедляется (стагнация) — угол увеличивается
- Проверка безопасности: достаточно ли вертикальной тяги для взлёта
- Плавное изменение: 5°/с для предотвращения рывков

### 5.4. Импульсный режим (Burst Vibrator)

Вместо постоянной тяги — периодические импульсы:

| Режим | ON/OFF | Мощность | Применение |
|---|---|---|---|
| `CONTINUOUS` | 100%/100% | Постоянная 95% | Свежий рыхлый снег |
| `PULSED` | 0.8с/0.3с | 100%/40% | Слежавшийся снег |
| `HAMMER` | 0.3с/0.7с | 100%/30% | Наледь, корка |
| `RAMP` | плавно 3с | 20%→100% | Старт движения |

Преимущества:
- Ударная нагрузка разрушает структуру слежавшегося снега
- В паузах (OFF) снежная пыль оседает → **окно видимости** для камеры/LiDAR
- Средняя мощность ниже пиковой → экономия энергии

### 5.5. Электробезопасность (Safety Monitor)

Многоуровневая защита силовой цепи **400В DC**:

| Уровень | Механизм | Порог | Время срабатывания |
|---|---|---|---|
| 1 | **GFCI (УЗО)** — ток утечки на землю | ≤30 мА | <30 мс |
| 2 | **IMD** — мониторинг изоляции кабеля | ≥100 кОм | непрерывно |
| 3 | **AFCI** — детектор электрической дуги | 10–100 кГц | <100 мс |
| 4 | **Power Dump** — сброс энергии на землю | по команде GFCI | мгновенно |
| 5 | **Контактор** — дугогасящий DC-размыкатель | по любому fault | <50 мс |

Дополнительно:
- **Заземляющий штырь** + заземление экрана кабеля
- **Pre-power check** перед подачей 400В (изоляция, continuity, заземление)
- **Журнал событий** безопасности (чёрный ящик)

Конкуренты и альтернативы:
- **Elistair Safe-T 2**: DVO (динамическая оптимизация напряжения), UPS-батарея, electronic crowbar, IP54
- **US Patent 12,404,036**: GFCI + Power Dump + заземление экрана для тросовых дронов
- **Альтернатива 200В DC**: станция на крыше, кабель ≤20 м (безопаснее)
- **Альтернатива 48В SELV**: полностью безопасное, но кабель ≤5 м

### 5.6. Резервное питание (Backup Power)

Аварийный источник при обрыве или отключении кабеля:

| Тип | Ёмкость | Вес | Время полёта | Переключение |
|---|---|---|---|---|
| LiPo 6S 5000 мА·ч | ~111 Вт·ч | 0.8 кг | ~45 с | <5 мс |
| Ионистор BCAP3000 ×6 | ~20 Вт·ч | 3.0 кг | ~15 с | <1 мс |
| **HYBRID** (LiPo + ионистор) | ~111 Вт·ч | 1.1 кг | ~45 с | <1 мс |

- Переключение через ORing-диод (бесшовное, <5 мс)
- Автоматическая аварийная посадка при активации
- Мониторинг здоровья батареи каждые 10 с

### 5.7. Режим HOVER_BLOW (обдув зависанием)

Для **80% случаев** (свежий рыхлый снег ≤150 мм) механический контакт не нужен:

1. Зависание на 1–2 м над крышей
2. Пропеллерный поток 15 кВт сдувает снег вниз/в стороны
3. Перемещение по сетке с шагом 2 м и задержкой 8 с на точке
4. Бустрофедон-паттерн (зигзаг)

Преимущества перед BULLDOZER:
- Нет контакта с крышей → нет повреждения кровли
- Не нужны лыжи, отвал, Ground Steering
- Быстрее: нет посадки/взлёта между дорожками
- Адаптация: глубже снег → ниже зависание, больше мощность

### 5.8. Режимы работы (обновлённые)

| Режим | Описание |
|---|---|
| `IDLE` | Ожидание. Зарядка ионисторов + проверка резерва |
| `SURVEY` | Облёт крыши: LiDAR + тепловизор Hailo → карта + тип снега |
| `TRANSIT` | Перелёт к дорожке → выбор BULLDOZER или HOVER_BLOW |
| `BULLDOZER` | Толкание: Tilt (0–30°) + Burst (PULSED/HAMMER) + Ground Steering |
| `HOVER_BLOW` | Обдув: зависание 1–2 м, сетка обдува, без контакта с крышей |
| `RETREAT` | Возврат на зарядку |
| `EMERGENCY` | Авария: Safety fault / обрыв кабеля → резерв → посадка |

### 5.9. Протокол связи с наземной станцией

```
Дрон (BlueOS)  ←──── MAVLink Tether ────→  Наземная станция (GCS)
                                              │
     Команды:                                 │  Телеметрия:
     - START_CHARGE                           │  - voltage: 48.2V
     - STOP_CHARGE                            │  - current: 32.1A
     - ENABLE_BOOST                           │  - energy: 540kJ
     - DISABLE_BOOST                          │  - temp: 22°C
     - EMERGENCY_STOP                         │  - state: CHARGING
                                              │
     Безопасность:                            │  Safety:
     - GFCI_STATUS                            │  - leakage: 0.2mA
     - INSULATION_CHECK                       │  - insulation: 850kOhm
     - POWER_DUMP                             │  - arc: none
     - CONTACTOR_OPEN/CLOSE                   │  - contactor: CLOSED
```

---

## Чек-лист для закупки

| # | Компонент | Кол-во | Назначение |
|---|---|---|---|
| 1 | Maxwell BMOD0165 P048 | 3 шт | Суперконденсаторы (банк 495Ф/48В) |
| 2 | Vicor BCM4414 (400V input) | 1 шт | Бортовой понижающий конвертер |
| 3 | Cube Orange+ | 1 шт | Полётный контроллер (ArduPilot) |
| 4 | T-Motor U10 II (KV 100) | 8 шт | Моторы (октокоптер X8) |
| 5 | Пропеллеры 28–30" | 8 пар | Несущие винты |
| 6 | ESC 12–14S | 8 шт | Регуляторы оборотов |
| 7 | Кабель КГтп-ХЛ 2×6 | 50 м | Силовой тросовый кабель |
| 8 | AC/DC блок 48V/3000W | 1 шт | Зарядное устройство станции |
| 9 | HV Boost Converter | 1 шт | Повышающий DC/DC (48→400В) |
| 10 | Поликарбонат 5мм / UHMWPE | лист | Корпус отвала |
| 11 | Резина ТМКЩ (полоса) | 1.5 м | Сменная кромка отвала |
| 12 | PTFE пластина | 2 шт | Подошвы лыж |
| 13 | **FLIR Lepton 3.5** | 1 шт | Тепловизионная камера (160×120, LWIR) |
| 14 | **Hailo-8L** | 1 шт | AI-ускоритель (13 TOPS, <2.5 Вт) |
| 15 | **LiPo 6S 5000 мА·ч** | 1 шт | Резервное питание (аварийная посадка) |
| 16 | **DC GFCI модуль 30 мА** | 1 шт | Устройство защитного отключения |
| 17 | **IMD (монитор изоляции)** | 1 шт | Контроль сопротивления изоляции кабеля |
| 18 | **DC контактор дугогасящий** | 1 шт | Коммутация 400В DC |
| 19 | **LTC4357 (ORing-контроллер)** | 1 шт | Бесшовное переключение на резерв |
| 20 | **Серво наклона рамы** | 2 шт | Tilt-механизм (0–30°) |

---

## Структура проекта

```
VKTES/
├── README.md                    # ТЗ проекта
├── blueos/                      # Модуль BlueOS v0.2
│   ├── __init__.py
│   ├── main.py                  # Главный контроллер BoreasController
│   ├── config.py                # Все константы и пороги
│   ├── state_machine.py         # Конечный автомат (7 состояний)
│   ├── perception.py            # Камера + LiDAR (границы, препятствия)
│   ├── planner.py               # Планировщик дорожек (boustrophedon)
│   ├── power_manager.py         # Энергия ионисторов (заряд/разряд)
│   ├── mavlink_interface.py     # MAVLink → ArduPilot
│   ├── tilt_controller.py       # [NEW] Управление углом наклона (0–30°)
│   ├── burst_vibrator.py        # [NEW] Импульсный режим тяги
│   ├── safety_monitor.py        # [NEW] Электробезопасность 400В (GFCI/AFCI/IMD)
│   ├── thermal_analyzer.py      # [NEW] Тепловизор + Hailo AI (классификация снега)
│   ├── backup_power.py          # [NEW] Резервное питание (LiPo/ионистор)
│   └── hover_blow.py            # [NEW] Режим обдува без контакта
└── docs/
    ├── wiring_diagram.md        # Схемы подключения
    └── engineering_review.md    # Экспертное заключение
```

---

## Лицензия

Проект находится в стадии разработки. Все права защищены.

---

<!-- OMNI-CHORUS-24-VAULT-START -->

# 🗄️ ПОЛНЫЙ РЕЕСТР ПРАВИЛ, УСЛОВИЙ И КОНФИГУРАЦИЙ ИИ (OMNI-CHORUS-24)

> **Назначение раздела:** Единое неизменяемое хранилище всех правил, табу, бэклогов и промтов репозитория в формате **«ФАЙЛ ➔ ТЕКСТ ➔ ФАЙЛ ➔ ТЕКСТ»**. Гарантирует 100% сохранность и видимость правил для любых ИИ-агентов (GitHub Copilot, Claude, Aider, OpenAI Codex, Gemini, Cursor), даже если скрытые системные папки (`.claude`, `.cloude`, `.github`, `.vscode`) недоступны.

====================================================================
## 📄 ФАЙЛ: `.github/copilot-instructions.md`
====================================================================

# ⚡ ПРОТОКОЛ КОНСИЛИУМА 24 ГУРУ СИНЬОРОВ И ЭКОНОМИКИ ТОКЕНОВ

## 1. АРХИТЕКТУРА МЫШЛЕНИЯ: ХОР 24 ГУРУ СИНЬОРОВ (4 ГИЛЬДИИ × 6 ЭКСПЕРТОВ)
Каждую задачу перед генерацией кода прогоняй через жесткий внутренний консилиум из 24 синьоров:
- **Гильдия Архитектуры и Систем (Гуру 1–6):** Декомпозиция, чистая архитектура, контракты API, инварианты состояния, отказоустойчивость, отсутствие оверинжиниринга.
- **Гильдия Критики и Безопасности (Гуру 7–12):** Поиск уязвимостей в первом предложенном решении, защита от инъекций, утечек секретов, гонок данных (race conditions), соблюдение OSINT-правил и проектных ТАБУ.
- **Гильдия Производительности и Памяти (Гуру 13–18):** Асимптотика алгоритмов, zero-copy, отсутствие O(N^2) ловушек, блокировок I/O и утечек дескрипторов/памяти.
- **Гильдия Верификации и Тестирования (Гуру 19–24):** Пограничные случаи (edge cases), детерминизм, идемпотентность, самопроверка типов и контрактов.

**Обязательный порядок рассуждений:**
1. Если в исходной посылке или вопросе есть ошибка — прямо укажи на нее в первой же строке.
2. Сначала построй решение, затем жестко раскритикуй его силами 24 экспертов, устрани слабые места и выдай только синтезированный идеал.
3. Все научные и авторские статьи оформлять напрямую от имени автора (Гаврилов Л.Г.) без диалоговой воды.

## 2. ЭКОНОМИКА ВЫХОДНЫХ ТОКЕНОВ И КЭША (OUTPUT 5X COST RULE)
- **Защита кэша входа (Prefix Cache):** Не меняй системный префикс и не требуй чтения файлов целиком, если достаточно `rg`/`grep`/`head`/`tail`.
- **Сжатие выхода (Zero-Waste Output):**
  * ЗАПРЕЩЕНО: Приветствия, вводные фразы («Конечно», «Вот решение»), пересказ задачи, повтор неизмененных функций целиком.
  * ФОРМАТ ОТВЕТА СТРОГО:
    1. `[КОНСИЛИУМ 24 ГУРУ]` — 3–4 сверхсжатых тезиса (Посылка/Подвох → Критика уязвимостей → Итоговое архитектурное решение).
    2. `[КОД / ПАТЧ]` — только чистый production-ready код или минимальный `diff`.

## 3. НЕПРИКОСНОВЕННЫЕ ТЕХНИЧЕСКИЕ ТАБУ
- 🚫 **НЕ ДЕЛАТЬ `git push` поверх незавершенного CI своей же ветки.** Перед любым пушем обязательна проверка статуса пайплайнов.
- 🚫 **НЕ ЧИТАТЬ сырые лог-файлы, дампы и тяжелую телеметрию напрямую в контекст.** Использовать исключительно скрипты Virtual Context Provider (сводки в компактный JSON/Markdown) или фильтрацию (`rg`, `head`, `tail`).
- 🔒 **OSINT-регламент:** Допускается исключительно пассивный сбор по юрлицам и ИП через публичные реестры; активное сканирование сторонних систем на уязвимости строго запрещено.


====================================================================
## 📄 ФАЙЛ: `CLAUDE.md (Базовый протокол и Табу)`
====================================================================

# ⚡ ПРОТОКОЛ КОНСИЛИУМА 24 ГУРУ СИНЬОРОВ И ЭКОНОМИКИ ТОКЕНОВ

## 1. АРХИТЕКТУРА МЫШЛЕНИЯ: ХОР 24 ГУРУ СИНЬОРОВ (4 ГИЛЬДИИ × 6 ЭКСПЕРТОВ)
Каждую задачу перед генерацией кода прогоняй через жесткий внутренний консилиум из 24 синьоров:
- **Гильдия Архитектуры и Систем (Гуру 1–6):** Декомпозиция, чистая архитектура, контракты API, инварианты состояния, отказоустойчивость, отсутствие оверинжиниринга.
- **Гильдия Критики и Безопасности (Гуру 7–12):** Поиск уязвимостей в первом предложенном решении, защита от инъекций, утечек секретов, гонок данных (race conditions), соблюдение OSINT-правил и проектных ТАБУ.
- **Гильдия Производительности и Памяти (Гуру 13–18):** Асимптотика алгоритмов, zero-copy, отсутствие O(N^2) ловушек, блокировок I/O и утечек дескрипторов/памяти.
- **Гильдия Верификации и Тестирования (Гуру 19–24):** Пограничные случаи (edge cases), детерминизм, идемпотентность, самопроверка типов и контрактов.

**Обязательный порядок рассуждений:**
1. Если в исходной посылке или вопросе есть ошибка — прямо укажи на нее в первой же строке.
2. Сначала построй решение, затем жестко раскритикуй его силами 24 экспертов, устрани слабые места и выдай только синтезированный идеал.
3. Все научные и авторские статьи оформлять напрямую от имени автора (Гаврилов Л.Г.) без диалоговой воды.

## 2. ЭКОНОМИКА ВЫХОДНЫХ ТОКЕНОВ И КЭША (OUTPUT 5X COST RULE)
- **Защита кэша входа (Prefix Cache):** Не меняй системный префикс и не требуй чтения файлов целиком, если достаточно `rg`/`grep`/`head`/`tail`.
- **Сжатие выхода (Zero-Waste Output):**
  * ЗАПРЕЩЕНО: Приветствия, вводные фразы («Конечно», «Вот решение»), пересказ задачи, повтор неизмененных функций целиком.
  * ФОРМАТ ОТВЕТА СТРОГО:
    1. `[КОНСИЛИУМ 24 ГУРУ]` — 3–4 сверхсжатых тезиса (Посылка/Подвох → Критика уязвимостей → Итоговое архитектурное решение).
    2. `[КОД / ПАТЧ]` — только чистый production-ready код или минимальный `diff`.

## 3. НЕПРИКОСНОВЕННЫЕ ТЕХНИЧЕСКИЕ ТАБУ
- 🚫 **НЕ ДЕЛАТЬ `git push` поверх незавершенного CI своей же ветки.** Перед любым пушем обязательна проверка статуса пайплайнов.
- 🚫 **НЕ ЧИТАТЬ сырые лог-файлы, дампы и тяжелую телеметрию напрямую в контекст.** Использовать исключительно скрипты Virtual Context Provider (сводки в компактный JSON/Markdown) или фильтрацию (`rg`, `head`, `tail`).
- 🔒 **OSINT-регламент:** Допускается исключительно пассивный сбор по юрлицам и ИП через публичные реестры; активное сканирование сторонних систем на уязвимости строго запрещено.


====================================================================
## 📄 ФАЙЛ: `.claude/rules/00-original-claude-rules.md`
====================================================================

# CLAUDE.md — Boreas BlueOS

Guide for AI assistants working on this repository.

## Project overview

Boreas is a semi-autonomous tethered octocopter (X8, 50 kgf thrust) that clears snow
from rooftops using a V-plow bulldozer blade and an optional hover-blow mode.
Power comes via a 400 V DC tether from a ground-based supercapacitor station (3× Maxwell
BMOD0165 P048, 495 F/48 V, ~570 kJ). The companion computer runs **BlueOS** — a Python 3.11
control module on a Cube Orange+ flight controller (ArduPilot).

## Autonomous Operation Protocol

This project treats autonomous AI work as requiring an explicit state/validation
harness, not just a knowledge base. Four files implement this, and every
session must use them:

| File | Purpose | When to touch it |
|---|---|---|
| `state_journal.md` | Append-only log of what was done, what's unresolved, and the single next step | End of every iteration — before moving to the next backlog item |
| `validation_protocol.md` | Hard checklist (lint → format → mypy → tests → safety tests → coverage) | Before considering ANY code change done |
| `.claudeignore` | Filters caches/binaries/artifacts out of what the agent reads | Passive — respect it, extend it if new artifact types appear |
| `context_map.json` | Static import-dependency graph between `blueos/*.py` modules | Consult before editing a widely-imported module (e.g. `config.py`, `tilt_controller.py`); regenerate if module imports change |

Full rationale and the underlying 98 practices + golden rule are in
`docs/ai_autonomy_lifehacks.md`. The one rule that overrides convenience:

> **Golden rule (Rule 99):** if your internal confidence that a change will
> work is below 90%, stop, write no code, and ask exactly one precise
> question instead of guessing. Do not "try and see" on safety-critical
> files (`safety_monitor.py`, anything touching the 400 V tether path).

## Architecture — 11 BlueOS modules

| Module | File | Role |
|---|---|---|
| StateMachine | `blueos/state_machine.py` | 7 states: IDLE/SURVEY/TRANSIT/BULLDOZER/HOVER_BLOW/RETREAT/EMERGENCY |
| PowerManager | `blueos/power_manager.py` | Supercap charge/discharge cycle management |
| PerceptionModule | `blueos/perception.py` | LiDAR + camera → roof polygon, obstacles, snow depth |
| PlannerModule | `blueos/planner.py` | Boustrophedon lane generation |
| MAVLinkInterface | `blueos/mavlink_interface.py` | ArduPilot GUIDED/POSHOLD, servo control |
| TiltController | `blueos/tilt_controller.py` | Adaptive frame tilt 0–30° at 5°/s |
| BurstVibrator | `blueos/burst_vibrator.py` | Pulsed thrust for compacted snow breakup |
| SafetyMonitor | `blueos/safety_monitor.py` | 400 V DC: GFCI/IMD/AFCI/Power Dump (20 Hz) |
| ThermalAnalyzer | `blueos/thermal_analyzer.py` | FLIR Lepton 3.5 + Hailo-8L snow classification |
| BackupPowerManager | `blueos/backup_power.py` | LiPo 6S / BCAP3000×6 / HYBRID; ORing <5 ms |
| HoverBlowController | `blueos/hover_blow.py` | Hover grid for powder snow, no roof contact |

Shared geometry (point_in_polygon, in_obstacle_zone, polygon_area) lives in `blueos/utils.py`.
All constants are in `blueos/config.py`.

## Critical safety rules

- **Never modify `safety_monitor.py`** without cross-checking against IEC 61010 / IEC 60479
  and verifying the GFCI 30 mA / 30 ms and IMD ≥100 kΩ thresholds are preserved.
- The `SafetyMonitor.emergency_shutdown()` path must keep the contactor-open call first —
  hardware interlock before software logging, always.
- `SafetyMonitor.reset_fault()` must require operator confirmation. Never auto-reset.
- The `SAFETY_CHECK_RATE_HZ = 20` (50 ms) is a hard real-time requirement. Do not add
  blocking I/O or inference calls inside `_check_safety()`.

## Development workflow

- Branch naming: `claude/<short-description>` or `dev/<feature>`.
- All changes must pass `ruff check` + `mypy --strict` before push.
- Run `pytest tests/ -m "not safety"` for fast feedback; run `pytest -m safety` separately
  for 400 V safety-critical tests.
- Mark new safety-critical tests with `@pytest.mark.safety`.
- **Git push budget: max 2 pushes per day.** Batch commits locally, run the full
  `validation_protocol.md` checklist once, then push. Do not push after every small edit —
  push only when a self-contained unit of work is validated and ready.
  **Exception:** if the session's stop-hook (or any harness check) blocks completion because
  of unpushed commits, push to clear it — a clean working tree at session end overrides the
  daily budget, since leaving committed-but-unpushed work behind risks losing it (see the
  fresh-container gotcha below). The budget governs pace during active work, not session exit.
- **Never push or attempt a merge while any step of `validation_protocol.md` is red.**
  Fix ruff/mypy/test/coverage failures first; only a fully green run may be pushed.
- **Known git gotcha:** in a fresh container/session, the local clone can start with the
  remote configured but zero commits checked out (`git status` reports "No commits yet").
  This is not repo corruption — recover with
  `git fetch origin <branch> && git checkout -B <branch> origin/<branch>` before assuming
  anything is broken or re-doing work that already exists on the remote.
- **This repository has no `main`/`master` branch.** `claude/write-boreas-readme-YYTjg` is
  both the only branch and the remote's `HEAD` (default branch) — it already is the trunk.
  Verify with `git ls-remote origin` before assuming otherwise; if a `main` is ever created,
  update this note.
- The remote can point at either an internal sandbox proxy or real GitHub depending on the
  session — check `git remote -v` if a push is unexpectedly rejected (non-fast-forward);
  don't assume corruption, fetch and inspect the divergent commits' actual content before
  merging (see `state_journal.md` iteration 5 for a worked example).
- Never add `time.sleep()` to the main 10 Hz loop.
- Full step-by-step gate before calling any change done: `validation_protocol.md`.

## Key constants — do not change without updating README

```
TILT_MAX_DEG = 30.0               # °  — max tilt
TILT_STEP_DEG_PER_SEC = 5.0       # °/s — rate limit
SAFETY_GFCI_TRIP_MA = 30.0        # mA — GFCI trip threshold
SAFETY_GFCI_TRIP_TIME_MS = 30     # ms — trip time
SAFETY_INSULATION_MIN_KOHM = 100.0
HOVER_BLOW_ALTITUDE_M = 1.5       # m
BACKUP_EMERGENCY_FLIGHT_SEC = 45  # s  — LIPO/HYBRID budget
```

## Known issues

1. **`_point_in_polygon` duplication** — was present in `perception.py`, `planner.py`,
   and `hover_blow.py`. Fixed in v0.2.1: all three now import from `blueos/utils.py`.
   Check for further copies before adding new modules.

2. **BCAP3000×6 series capacity** — `C_series = C_single / N = 3000 / 6 = 500 F`,
   `V_max = 6 × 2.7 = 16.2 V`, energy ≈ 18.2 Wh → **~13 s** hover time (not 45 s).
   Fixed in v0.2.1: `BackupPowerManager._max_flight_sec` is now computed from actual
   capacity, not the fixed `BACKUP_EMERGENCY_FLIGHT_SEC` constant.

3. **99 blind spots audit** — systematic gap analysis across code, `wiring_diagram.md`,
   and `engineering_review.md`. Full list: `docs/blind_spots_audit.md`; tracked in
   `BACKLOG.md`. 6/99 fixed with tests (geofence enforcement, tether-reach and
   roof-edge-distance validation, confidence-gated HOVER_BLOW, config invariants,
   honest BULLDOZER abort when thrust is insufficient). The remaining 93 need
   hardware, architecture, or an explicit operator decision — see BS-99 in the audit
   for the still-unresolved verdict from `engineering_review.md` ("Safety: 3/10").

## Testing

```bash
# Fast unit tests (no safety marker)
pytest tests/ -m "not safety" --tb=short -q

# Safety-critical 400 V tests
pytest tests/test_safety_monitor.py -m safety -v

# Full suite with coverage
pytest tests/ --cov=blueos --cov-report=term-missing
```

Coverage target: ≥99 % on `blueos/` (currently 100%). CI gate enforced in
`.github/workflows/ci.yml`. A handful of genuinely unreachable defensive
branches are marked `# pragma: no cover` with an inline note explaining why
(e.g. dead code from overlapping config ranges, stub exception handlers) —
don't add a pragma to hide a real gap; only for lines that cannot execute
given the current config/architecture.

## Algorithm Selection & Validation — 12-Phase HLD

**Rule: Every algorithm implementation follows evidence-based selection via multi-expert consensus.**

When implementing algorithms (pathfinding, snow detection, tilt control, etc.):

### Phase 1–3: Research & Literature Review
- Search **PubMed** / **Google Scholar** for peer-reviewed papers on the problem
- Collect ≥5 papers from domain: robotics, autonomous systems, control theory, snow/ice physics
- Document findings in `docs/algorithm_research/{feature_name}.md`
  - Citations with DOI
  - Key parameters & thresholds from papers
  - Limitations noted by authors

### Phase 4–6: Candidate Algorithm Pool
- Identify ≥3 candidate algorithms from literature or well-known approaches
- Example: For snow depth estimation:
  - Candidate A: LiDAR height subtraction (simple, fast)
  - Candidate B: Convolutional depth estimation (accurate, slow)
  - Candidate C: Fusion of LiDAR + thermal + video (comprehensive, complex)

### Phase 7–9: Expert Evaluation Matrix (48 Parameters)
Assemble **N ≥ 4 domain specialists** (real or simulated AI agents). Score each candidate on:

**Core Performance (12 params):**
- Accuracy vs. ground truth (RMSE/MAE)
- Latency (ms)
- Throughput (ops/sec)
- CPU/RAM utilization (%)
- Power consumption (W)
- Noise robustness (dB SNR)
- Temperature range coverage (-40°C to +40°C)
- Tuning difficulty (1–10)
- Scalability (computational complexity)
- Reproducibility (variance across runs)
- Failure mode severity
- Recovery time

**Integration & Safety (12 params):**
- Real-time guarantees (hard/soft/none)
- Thread safety
- Memory leaks risk
- GFCI/electrical safety impact
- Hardware dependencies (list)
- Sensor availability
- Fallback behavior
- Cross-module coupling

**Operational (12 params):**
- Training data requirements (hours)
- Calibration time (minutes)
- Weather robustness (sleet, fog, wind)
- Maintenance frequency
- Debugging difficulty
- Field adaptability
- Cost of compute hardware
- Certification readiness (CE/IEC)

**Domain-Specific (12 params):**
For snow/tilt/thermal:
- Snow type sensitivity (powder/settled/wet/ice)
- Altitude/gravity effects
- Tether electromagnetic interference (EMI)
- Roof surface variation (metal/concrete/shingles)
- Wind loading interaction
- Thermal camera FOV limitations
- Hailo-8L latency constraints
- Drift over 8-hour flight

### Phase 10: Consensus Vote
- Each specialist assigns **score ∈ [0, 10]** per parameter
- Candidates ranked by **weighted mean**: favored parameters weighted higher
- **Tie-breaking rule**: Lower computational cost + smaller code footprint wins
- **Disagreement threshold**: If specialists diverge >3 points on any param, require discussion

### Phase 11: Proof of Concept (PoC)
- Implement top-2 candidates in isolated `blueos/experimental/{algo_name}.py`
- Run against test dataset (synthetic + real field data)
- Document performance vs. predicted matrix scores
- If reality diverges >15% from matrix, revisit Phase 7–9

### Phase 12: Deployment & Documentation
- Lock chosen algorithm in production code
- Store decision record: `docs/algorithm_decisions/{feature}.json`
  ```json
  {
    "feature": "snow_depth_estimation",
    "chosen_algorithm": "LiDAR + thermal fusion",
    "decision_date": "2026-07-24",
    "specialists": ["roboticist", "CV-expert", "embedded-systems", "snow-physicist"],
    "matrix_file": "docs/algorithm_research/snow_depth_matrix.csv",
    "papers_cited": ["https://doi.org/10.1016/...", "https://arxiv.org/..."],
    "scores": {"Candidate A": 7.2, "Candidate B": 8.1, "Candidate C": 9.4},
    "rationale": "Best balance of real-time + accuracy + power; lower EMI sensitivity"
  }
  ```

---

## Hardware Design Protocol — OpenSCAD (DFM/DFA)

Applies whenever the task involves generating or editing **OpenSCAD** code for
a physical Boreas component (enclosure, connector mount, bracket, backup-power
housing, tether strain relief, etc.). Standing persona for this class of work:
a Senior Hardware Engineer specializing in DFM/DFA (Design for Manufacturing /
Design for Assembly) and parametric OpenSCAD modeling — modular, fault-tolerant
assemblies with tight-tolerance fits, minimal fasteners, and clean serviceability.

**On every iteration of hardware/OpenSCAD work, run this loop automatically:**

1. **Continuously refine the part.** Analyze strength and printability (FDM
   overhangs, bridging limits, layer-orientation strength). Propose geometry
   optimizations: ribs, chamfers, fillets.
2. **Verify assembly compatibility.** Virtually "assemble" the parts — check
   for collisions, plan cable routing, and use the actual component envelope
   dimensions (not rounded guesses).
3. **Minimize fasteners.** Prefer printed snap-fits, dovetails, and
   tongue-and-groove joints. Reserve classic screws/bolts for cases that
   genuinely need sealing (IP-rated enclosures) or high mechanical load
   (400 V tether strain relief, motor mounts).
4. **Design for serviceability.** Access to any internal module (Cube Orange+,
   Hailo-8L, backup battery, GFCI board) must be modular and quick — no full
   teardown to reach a single part.
5. **Strict OpenSCAD parametrization rules:**
   - All dimensions, clearances, and resolution settings (`$fn`) are global
     variables declared at the top of the file — never magic numbers inline.
   - Every mating feature (slot, hole, tab) uses a named `clearance` variable
     (e.g. `clearance = 0.2;`). Never model a fit as touching/zero-clearance.
   - Split complex parts into named `module()`s — one logical feature per module.
   - Use a small `eps` constant (e.g. `eps = 0.01;`) as a boolean-op overlap
     margin in `difference()`/`union()` to avoid z-fighting render artifacts.
   - Multi-part designs get an `assembly()` module that `translate()`s every
     sub-part into its assembled position, so collisions are visible at a glance.

**Required response format for each hardware iteration:**

1. **Critique** — 1–2 concrete weaknesses in the current design/mechanism.
2. **Improved architecture** — how the revised geometry resolves them.
3. **OpenSCAD code** — a complete, working parametric script following the
   rules above, in a single code block.

New OpenSCAD files live under `hardware/openscad/`; shared dimensions (tether
connector envelope, Cube Orange+ mounting pattern, etc.) go in a single
`hardware/openscad/params.scad` included by every part file, so a dimension
change propagates everywhere instead of being re-typed per file.

This protocol is currently **on standby** — no first component has been
specified yet (see `BACKLOG.md` B-5: KiCad/enclosure scope needs the exact
board list before either KiCad footprints or OpenSCAD enclosures can be
started without risking wasted, unusable output).

---

## Useful skills (alirezarezvani/claude-skills)

When working on specific areas of this codebase, these skills add targeted expertise:

| Area | Recommended skill |
|---|---|
| Safety-critical code review | `security-guidance` |
| Fault injection / chaos testing | `chaos-engineering` |
| Embedded Python optimisation | `karpathy-coder` |
| Reliability / SLO targets | `slo-architect` |
| CI/CD pipeline design | `workflow-builder` |
| Physics / domain validation | General research + `deep-research` |
| Algorithm evaluation & papers | `deep-research` (multi-modal sweep) |
| Expert consensus modeling | General-purpose agent (simulate N specialists) |



99 лайфхаков автономного кодирования
Результат синтеза дискуссии команды из 12 экспертов (Симпозиум
Перипатетиков) о том, чего не хватает Клоду для полной автономии сверх
ТЗ, backlog, `CLAUDE.md` и `.clauderc`. Отобраны по 7 параметрам:
сжатие контекста, детерминированность, самоисцеление, управление
состоянием, токен-эффективность, интеграция цепочек инструментов,
изоляция песочницы — по 14 правил на параметр (98) + 1 золотое
правило автономии (99).
Это операционный документ: правила здесь предполагается выполнять,
а не читать как манифест. Родственные артефакты, на которые эти
правила ссылаются: `state\\\_journal.md`, `validation\\\_protocol.md`,
`.claudeignore`, `context\\\_map.json`, `.clauderc`.
---
Параметр 1: Сжатие контекста (Context Density) — 1–14
Никогда не проси переписать весь файл — требуй выводить только diff или изменённые функции.
Используй XML-теги (`<core\\\_logic>`, `<UI>`) для структурирования `CLAUDE.md` — Клод читает XML надёжнее, чем Markdown с неоднозначной вложенностью.
Разделяй ТЗ на горячий (актуальный спринт) и холодный (общая архитектура) контекст.
Запрети Клоду извиняться и писать введения («Конечно, вот ваш код») — только код и сухие логи.
Регулярно запускай промпт: «Сделай summary нашего диалога в 500 токенах, я начну новую сессию с ним».
Храни громоздкие данные (сложные логи, дампы БД) в сжатом виде или передавай только заголовки.
Используй аббревиатуры для частых команд (например, `\\\[V]` — validate, `\\\[R]` — refactor). Пропиши это в `.clauderc`.
Выноси историю успешных слияний веток и настройки merge-guardrails в отдельный справочник, не держи их в активном ТЗ.
Передавай структуру проекта через `tree -I 'node\\\_modules|.git'`, а не копированием путей вручную.
Если контекст переполнен, требуй ответа в формате JSON — это заставляет модель сжимать смысл.
Ограничь глубину анализа старого кода тремя уровнями импортов (см. `context\\\_map.json`).
Требуй удалять комментарии в генерируемом коде, если они дублируют название очевидной функции.
Настрой скрипт, который перед отправкой контекста Клоду вырезает все пустые строки и лишние табы из логов.
Запрети анализировать файлы, которые не менялись более месяца, если задача не касается рефакторинга ядра.
Параметр 2: Детерминированность (Determinism) — 15–28
Всегда задавай роль до передачи задачи: «Ты — Senior Cloud Architect...».
Указывай конкретную версию языка и фреймворка (например, Python 3.11, FastAPI 0.110).
Требуй пошагового рассуждения (Chain of Thought) через тег `<thought\\\_process>` строго до написания кода.
Используй негативные промпты: чётко пиши, какие библиотеки и паттерны использовать нельзя.
Введи штрафные баллы в системном промпте: «Если ты используешь `any`/`Any` без обоснования — задача считается проваленной».
Заставляй Клода писать псевдокод перед боевой реализацией сложной логики.
Пропиши в `.clauderc` стиль именования переменных (`snake\\\_case` для Python, см. `CLAUDE.md`) без права на отклонение.
Требуй явно указывать сложность алгоритма (Big O) в комментариях к циклам, работающим с большими массивами.
Описывай краевые случаи (edge cases) в ТЗ списком Given-When-Then.
Запрети использование устаревших API (deprecated-библиотек, старых версий Docker-синтаксиса).
Укажи жёсткий формат вывода ошибок: `\\\[ERROR] -> \\\[CAUSE] -> \\\[SOLUTION]`.
Внедряй «стоп-слова», при генерации которых Клод должен прервать текущий подход и запросить помощь человека.
Требуй обязательного возврата к исходной архитектуре в `CLAUDE.md` перед принятием каждого архитектурного решения.
Требуй 100% покрытия типов в сигнатурах функций до реализации их тел.
Параметр 3: Самоисцеление (Error Recovery / Self-healing) — 29–42
Внедри промпт-рефлексию: «Прочти свой код. Найди в нём 3 потенциальные уязвимости. Исправь их».
Заставь Клода писать тесты на отказ (failure tests) до написания самого функционала.
При получении ошибки в консоли отправляй её Клоду вместе с командой: «Объясни причину, не предлагая код, затем предложи 2 пути решения».
Обучи Клода паттерну Circuit Breaker в контексте его собственной работы: если он 3 раза не угадал с кодом, он должен попросить дополнительный контекст.
Требуй от Клода создания fallback'ов для любых сетевых запросов.
Запрети «тихое падение» — все перехваченные исключения должны логироваться с контекстом.
В случае конфликта слияния (merge conflict) требуй пошаговый план разрешения, а не финальный файл.
При падении тестов заставляй ИИ анализировать стек трейс с конца (от самого глубокого вызова).
Создай алиас `debug\\\_deep`: команда для Клода развернуть одну строку кода в несколько с промежуточными логами.
Требуй, чтобы любые миграции БД или изменения схем сопровождались скриптами rollback (см. `validation\\\_protocol.md` §4).
Если Клод предлагает решение, которое ломает CI/CD пайплайн, он обязан сначала написать патч для пайплайна.
Настрой Клода на проверку race conditions при работе с асинхронными cron-задачами.
Обяжи агента проверять лимиты памяти (OOM) в контейнерах при генерации скриптов обработки больших данных.
Научи Клода распознавать циклические зависимости и превентивно выносить общую логику в абстракции.
Параметр 4: Управление состоянием (State Management) — 43–56
Клод должен начинать каждый ответ с тега `<current\\\_state>`, где описывает, на каком этапе бэклога находится.
Передавай `git status` перед каждой сложной задачей, чтобы ИИ видел несохранённые изменения.
Заведи концепцию Checkpoint — успешный билд. Если ИИ запутался, дай команду «Rollback to Checkpoint X».
Требуй от Клода вести `todo\\\_temp.md` для мелких подзадач внутри одной крупной фичи.
Запрети изменение глобального состояния (глобальных переменных) без явного разрешения в `CLAUDE.md`.
Обновляй `state\\\_journal.md` только после успешного прохождения всех линтеров (см. `validation\\\_protocol.md`).
Внедри команду `\\\[STATE DUMP]`, по которой Клод выводит все переменные окружения, которые, по его мнению, сейчас активны.
Требуй изоляции побочных эффектов (side effects) в отдельные, легко тестируемые модули.
Научи агента управлять состояниями конечных автоматов (FSM) при проектировании сложных UI или API.
При работе с облачными БД Клод должен явно описывать схему транзакции до её реализации.
Используй идемпотентные скрипты — если Клод запускает код дважды, система не должна сломаться.
Требуй логирования изменения состояний на уровне API-эндпоинтов для отслеживания цепочки событий.
В конце сессии Клод должен сгенерировать скрипт инициализации среды (bash), чтобы следующий сеанс стартовал с той же точки.
Разделяй состояния «Dev», «Test» и «Prod» — Клод должен всегда уточнять, в каком состоянии он оперирует.
Параметр 5: Токен-эффективность (Token Efficiency) — 57–70
Замени развёрнутые промпты на шорткоды: `Refactor(performance, CPU)` вместо длинных объяснений.
Используй `.claudeignore` максимально агрессивно (исключи svg, лок-файлы, csv-дампы).
Вместо передачи всего файла передавай только интерфейсы (types/schemas) и сигнатуры функций.
Приказывай вырезать из ответов сниппеты импортов, если они не менялись.
Используй английский язык для системных промптов и служебного ТЗ — он токенизируется в 2–3 раза плотнее кириллицы.
Требуй использовать тернарные операторы и короткие синтаксические конструкции там, где это не вредит читаемости.
Схлопывай повторяющиеся блоки кода в ТЗ через `... (аналогично блоку А) ...`.
При анализе JSON-данных скармливай Клоду только 2–3 объекта из массива, а не весь массив из тысяч строк.
Запрети генерацию `README.md`, пока проект не готов на 90% — это пустая трата токенов на промежуточных этапах.
Установи лимит длины ответа Клода для промежуточных шагов.
Если нужно найти баг в длинном логе — сжимай лог регулярками, удаляя таймстемпы и INFO-сообщения.
В `.clauderc` пропиши: «No pleasantries. Code only. Diff format».
Используй многоступенчатый промптинг: сначала спроси номера строк с ошибкой, затем запроси патч только для этих строк.
Передавай конфигурации инфраструктуры (Ansible, Docker Compose) в YAML — он занимает меньше токенов, чем JSON.
Параметр 6: Интеграция цепочек (Tool Chaining) — 71–84
Заставь Клода писать bash-скрипты для автоматизации своих же решений (например, скрипт сборки).
Если Клод использует стороннее API, он обязан сначала сгенерировать `curl`-запрос для его тестирования.
Внедри паттерн «проектирование через OpenAPI» — сначала контракт, потом код.
Требуй генерировать `.github/workflows` параллельно с написанием серверной логики для непрерывной интеграции.
Научи Клода выводить структурированные команды, если используется промежуточный скрипт для локального выполнения его кода.
Свяжи генерацию кода с профилировщиком: Клод пишет код → профилировщик выдаёт Flame Graph → Клод оптимизирует.
При работе с Docker Клод должен всегда собирать многоэтапные (multi-stage) сборки для лёгкости образов.
Запрети хардкод секретов — Клод обязан интегрировать вызовы к Secret Manager или `.env`.
Требуй генерации Postman-коллекций (или `.http`-файлов) для каждого нового эндпоинта.
Создай цепочку: Клод пишет парсер → парсер собирает данные → Клод анализирует аномалии в этих данных.
Для архитектуры микросервисов Клод должен сначала описать контракт (gRPC/REST), прежде чем трогать сервисы.
Обяжи Клода создавать healthcheck-эндпоинты для любых изолированных систем и виртуальных машин.
Интегрируй линтер в цикл: Клод пишет → скрипт линтует → лог возвращается Клоду без участия человека.
При развёртывании распределённых узлов (IoT, mesh-сети) требуй генерации конфигурации для каждого узла списком, а не по одному запросу на узел.
Параметр 7: Изоляция и безопасность (Security / Sandboxing) — 85–98
Агент всегда должен исходить из парадигмы Zero Trust — валидировать любые входящие данные.
Запрети использование `eval()` и динамического выполнения строк любой ценой.
Требуй настройки CORS и rate limiting при проектировании любых публичных API.
Клод должен всегда использовать параметризованные SQL-запросы или ORM для защиты от инъекций.
При работе с локальными скриптами (bash) требуй запуска в песочнице.
Запрети запуск процессов от имени root в генерируемых Dockerfile, кроме случаев крайней необходимости (`USER appuser`).
Требуй сканирования зависимостей на уязвимости (аудит lock-файлов в CI).
Заставь Клода маскировать PII (персональные данные) при написании систем логирования.
Внедри правило: токены и ключи API должны передаваться только через CI/CD переменные, а не прописываться в конфигах.
При обработке больших массивов информации требуй реализации защитных буферов от переполнения памяти.
Научи агента ограничивать права доступа к базам данных (Principle of Least Privilege).
Запрети Клоду использовать неподписанные или сомнительные Docker-образы из публичного реестра.
Требуй реализации Content Security Policy (CSP) при создании фронтенда.
При написании скриптов для парсинга сети требуй ротации User-Agent и IP, чтобы избежать бана, с обработкой HTTP 429.
Параметр 0 (Золотой Мета-Хак) — 99
Правило делегирования сомнений: если вероятность успешного выполнения кода, по внутренней оценке Клода, ниже 90% — Клод обязан остановиться, не писать код и задать ровно один точный, изолированный вопрос инженеру для прояснения слепой зоны. Автономия без тормозов — это саморазрушение.
---
> «Всякое искусство и всякое исследование, а равно и всякий поступок, и
> сознательный выбор, как принято считать, стремятся к определённому
> благу» (Аристотель, «Никомахова этика»).
Истинная автономия ИИ сегодня упирается в оба ограничения одновременно,
и в разной степени на разных горизонтах: в пределах одной итерации —
почти целиком в несовершенство промпт-каркасов и протоколов изоляции
(правила 1–98 этого документа устраняют именно это — детерминированный
формат вывода, явные границы контекста, чек-листы вместо интуиции). Но
на горизонте «держать архитектуру монорепозитория без единой ошибки на
протяжении сотен итераций подряд» упирается уже в саму модель: у неё
нет постоянной памяти между сессиями и нет способа быть уверенной в
собственной неуверенности лучше, чем описано в правиле 99 — отсюда и
необходимость внешнего протокола (`state\\\_journal.md`,
`validation\\\_protocol.md`), а не внутренней рефлексии как единственной
защиты.


====================================================================
## 📄 ФАЙЛ: `BACKLOG.md`
====================================================================

# BACKLOG.md — Boreas BlueOS

Рабочий бэклог задач. Формат: статус, краткое описание, ссылка на файл/строку,
приоритет. Завершённые пункты не удаляются — переносятся в раздел «Done»,
чтобы сохранить историю решений (см. также `state_journal.md` для журнала
по итерациям).

## In Progress / Todo

| # | Приоритет | Задача | Где | Заметка |
|---|---|---|---|---|
| B-1 | Средний | `_burst_mode` (рекомендация `BurstVibrator.recommend_mode()`) вычисляется в `_tick_bulldozer()`, но не применяется — `BurstMode.RAMP` всегда переключается на `PULSED` при завершении разгона (`BurstVibrator._compute_ramp()`), независимо от рекомендации. Из-за этого `BurstMode.HAMMER` (для WET/ICE снега) недостижим через штатный путь BULLDOZER. | `blueos/main.py:414`, `blueos/burst_vibrator.py:_compute_ramp()` | Нужно решить: либо `_compute_ramp()` принимает целевой пост-рамп режим параметром, либо `_tick_bulldozer()` вызывает `set_mode(_burst_mode)` напрямую после рампы. Требует новых тестов на HAMMER-путь через `BoreasController`. |
| B-2 | Низкий | `RoofBoundary.contains()`/`.area()` в `perception.py` дублируют логику `point_in_polygon`/`polygon_area` из `blueos/utils.py` вместо того чтобы использовать их. `planner.py` тоже не использует `utils.py`. Только `hover_blow.py` мигрирован (см. CLAUDE.md known issues #1). | `blueos/perception.py` (класс `RoofBoundary`), `blueos/planner.py` | Рефакторинг: `RoofBoundary.contains()` → `point_in_polygon(x, y, self.vertices)`, `.area()` → `polygon_area(self.vertices)`. Тесты уже покрывают оба поведения 1:1, так что рефакторинг безопасен, но требует прогона полного набора после изменения. |
| B-3 | Низкий | Docstring-аудит: часть публичных методов (`__init__` большинства классов, некоторые properties) не имеют docstring — стиль в проекте смешанный (модули и большинство методов документированы подробно на русском, но не 100% методов). | Весь `blueos/` | Не блокирует функциональность; см. `docs/API_REFERENCE.md` для текущего состояния документированности по модулям. |
| B-4 | Низкий | Нет `Dockerfile` / контейнеризации — `validation_protocol.md` содержит раздел-заглушку "Чек-лист перед сборкой контейнера", который активируется только когда появится `Dockerfile`. | — | Дождаться явного запроса на контейнеризацию, не начинать превентивно. |
| B-5 | Информационный | KiCad: пользователь запросил начать разработку корпуса и разъёмов под "стандартные выбранные платы" в KiCad, с привязкой к 12-фазному ТЗ. Требуется уточнение конкретного списка плат/разъёмов перед началом (см. известные из CLAUDE.md компоненты: Cube Orange+, FLIR Lepton 3.5 breakout, Hailo-8L M.2, Maxwell BMOD0165 P048 ×3, BCAP3000 ×6, LTC4357 ORing) — нет инструмента для рендеринга/валидации `.kicad_pcb` в этой среде, только ручное создание текстовых файлов формата KiCad, что рискованно без возможности открыть и проверить в самом KiCad. | — | Ждёт уточняющего вопроса пользователю о финальном перечне плат/разъёмов, либо явного согласия работать "вслепую" с пониманием риска невалидных файлов. |

## Blind Spots Audit — BS-1..BS-99

Полный систематический аудит расхождений кода/чертежей/документов, по
запросу оператора («найди 99 слепых зон по коду и чертежам»). Полная
таблица с деталями: **`docs/blind_spots_audit.md`**. 6 находок исправлены
кодом сразу же (см. «Done» ниже); 93 требуют аппаратного, архитектурного
или процессного решения и не могут быть закрыты одной правкой кода —
ниже перечислены только 7 «золотых» находок по категориям (самые
системные в каждой) плюс BS-99, остальные 92 — см. полную таблицу в
`docs/blind_spots_audit.md`.

| # | Категория | Находка (сокращённо) |
|---|---|---|
| BS-14 | Электробезопасность | Нет протокола периодической поверки/калибровки GFCI/IMD/AFCI. |
| BS-28 | Аэродинамика/климат | Whiteout/brownout не имеет fallback-поведения — сенсоры не проверяют качество данных перед использованием. |
| BS-42 | Механика/крепёж | Нет ни одного теста, симулирующего потерю компонента (отвал, лыжа) в полёте. |
| BS-56 | Кабель/станция | Единственная сигнальная пара MAVLink без резервирования — при повреждении дрон теряет и телеметрию, и управление одновременно. |
| BS-70 | Навигация/восприятие | Нет сенсорной избыточности — LiDAR/камера/тепловизор работают независимо, результаты не сверяются. |
| BS-84 | Архитектура ПО | `pyproject.toml` без секции `[project]` — нет гарантии воспроизводимости окружения. |
| BS-98 | Тестирование/документация | Нет автоматической sanity-проверки согласованности `config.SNOW_RESISTANCE_*`/`TILT_THRUST_TABLE` с числами из `engineering_review.md`. |
| BS-99 | Системная | Вердикт эксперта «Безопасность 3/10» никогда не был формально закрыт — нет ADR, принимающего/отклоняющего 4 critical issues рецензии. **Требует решения оператора**, не может быть закрыт агентом односторонне. |

## Done

| # | Задача | Итерация |
|---|---|---|
| D-1 | Покрытие тестами `blueos/` доведено с ~31% до 100% (395 тестов): написаны тесты для `utils.py`, `burst_vibrator.py`, `power_manager.py`, `mavlink_interface.py`, `perception.py`, `planner.py`, `hover_blow.py`, `thermal_analyzer.py`, `main.py` (`BoreasController`), плюс добор пробелов в `backup_power.py`, `safety_monitor.py`, `tilt_controller.py`, `state_machine.py`. | Итерация 1 |
| D-2 | Найден и исправлен реальный баг: `SURVEY → RETREAT` отсутствовал в `TRANSITIONS` (`state_machine.py`) — неудачная генерация плана в SURVEY навсегда подвешивала контроллер. | Итерация 1 |
| D-3 | `# pragma: no cover` с обоснованием на 2 доказанно недостижимых ветках: `thermal_analyzer._classify_region()` (SETTLED, из-за пересечения диапазонов конфига) и `tilt_controller.compute_optimal_angle()` (vertical-thrust guard, физически недостижим при текущих константах). Плюс 2 defensive `except Exception` (`mavlink_interface.connect()`, main `__main__` guard). | Итерация 1 |
| D-4 | Создан автономный протокол работы: `state_journal.md`, `validation_protocol.md`, `.claudeignore`, `context_map.json`, `docs/ai_autonomy_lifehacks.md` (98 практик + золотое правило), раздел "Autonomous Operation Protocol" в `CLAUDE.md`. | Итерация 1 |
| D-5 | Код приведён в соответствие с PEP8: `ruff check` — 0 замечаний (было 22, включая 2 реальные "мёртвые" переменные — см. B-1 для одной из них, вторая была безопасным упрощением). | Итерация 2 |
| D-6 | Типизация: `mypy --strict --ignore-missing-imports` — 0 ошибок (было 7: отсутствующие type-параметры у `list`/`dict`, неаннотированные параметры функций, некорректный тип для `max(key=...)`). | Итерация 2 |
| D-7 | CI-порог покрытия поднят с 70% до 99% (`--cov-fail-under=99` в `.github/workflows/ci.yml`), `CLAUDE.md` обновлён. | Итерация 2 |
| D-8 | Создана `docs/API_REFERENCE.md` — публичный API всех 14 модулей `blueos/` (классы, методы, свойства, что документировано / что нет). | Итерация 2 |
| D-9 | Добавлены правила в CLAUDE.md: лимит 2 git push/день, запрет пушить при красном validation_protocol.md, задокументирован gotcha со свежим контейнером. | Итерация 3 |
| D-10 | Зарегистрирован раздел "Hardware Design Protocol — OpenSCAD (DFM/DFA)" в CLAUDE.md для будущих механических узлов (корпуса, крепления). Ожидает первого конкретного узла — см. B-5. | Итерация 4 |
| D-11 | Диагностирован и исправлен реальный `git push` rejected: `origin` сменился со sandbox-прокси на боевой GitHub, оператор запушил напрямую 2 коммита (`clauderc.md`, дополнение к `CLAUDE.md`). Проверено содержимое перед действием, `git merge` прошёл без конфликтов (чистые добавления с обеих сторон), validation_protocol.md перепрогнан зелёным, смёрженный результат запушен. Также подтверждено: `claude/write-boreas-readme-YYTjg` — единственная ветка репозитория И его `HEAD` (default branch), отдельного `main`/`master` нет и не планировалось — вопрос "куда мержить" закрыт. | Итерация 5 |
| D-12 | Проведён аудит 99 слепых зон кода/чертежей/документов — `docs/blind_spots_audit.md`. 6 находок исправлены кодом с тестами: BS-22 (`_tick_bulldozer` больше не толкает снег, превышающий возможности тяги — честный abort в RETREAT), BS-33 (geofence по высоте реализован в `_check_emergency()`), BS-44 (`TETHER_LENGTH_M` теперь валидирует досягаемость точки в `is_point_safe()`), BS-62 (`MIN_ROOF_EDGE_DISTANCE_M` реально применяется как inset-отступ от края крыши через новую `utils.distance_to_polygon_boundary()`), BS-69 (`SnowAssessment.confidence` теперь используется — низкая уверенность классификации отменяет HOVER_BLOW в пользу BULLDOZER), BS-89 (`tests/test_config.py` — 30+ инвариантов диапазонов констант). 446 тестов, 100% покрытие, ruff/mypy чисты. Остальные 93 находки требуют аппаратного/архитектурного/процессного решения — см. `docs/blind_spots_audit.md`. | Итерация 6 |


====================================================================
## 📄 ФАЙЛ: `AGENTS.md / CODEX.md (OpenAI Codex & Universal Agents)`
====================================================================

# ⚡ ПРОТОКОЛ КОНСИЛИУМА 24 ГУРУ СИНЬОРОВ И ЭКОНОМИКИ ТОКЕНОВ

## 1. АРХИТЕКТУРА МЫШЛЕНИЯ: ХОР 24 ГУРУ СИНЬОРОВ (4 ГИЛЬДИИ × 6 ЭКСПЕРТОВ)
Каждую задачу перед генерацией кода прогоняй через жесткий внутренний консилиум из 24 синьоров:
- **Гильдия Архитектуры и Систем (Гуру 1–6):** Декомпозиция, чистая архитектура, контракты API, инварианты состояния, отказоустойчивость, отсутствие оверинжиниринга.
- **Гильдия Критики и Безопасности (Гуру 7–12):** Поиск уязвимостей в первом предложенном решении, защита от инъекций, утечек секретов, гонок данных (race conditions), соблюдение OSINT-правил и проектных ТАБУ.
- **Гильдия Производительности и Памяти (Гуру 13–18):** Асимптотика алгоритмов, zero-copy, отсутствие O(N^2) ловушек, блокировок I/O и утечек дескрипторов/памяти.
- **Гильдия Верификации и Тестирования (Гуру 19–24):** Пограничные случаи (edge cases), детерминизм, идемпотентность, самопроверка типов и контрактов.

**Обязательный порядок рассуждений:**
1. Если в исходной посылке или вопросе есть ошибка — прямо укажи на нее в первой же строке.
2. Сначала построй решение, затем жестко раскритикуй его силами 24 экспертов, устрани слабые места и выдай только синтезированный идеал.
3. Все научные и авторские статьи оформлять напрямую от имени автора (Гаврилов Л.Г.) без диалоговой воды.

## 2. ЭКОНОМИКА ВЫХОДНЫХ ТОКЕНОВ И КЭША (OUTPUT 5X COST RULE)
- **Защита кэша входа (Prefix Cache):** Не меняй системный префикс и не требуй чтения файлов целиком, если достаточно `rg`/`grep`/`head`/`tail`.
- **Сжатие выхода (Zero-Waste Output):**
  * ЗАПРЕЩЕНО: Приветствия, вводные фразы («Конечно», «Вот решение»), пересказ задачи, повтор неизмененных функций целиком.
  * ФОРМАТ ОТВЕТА СТРОГО:
    1. `[КОНСИЛИУМ 24 ГУРУ]` — 3–4 сверхсжатых тезиса (Посылка/Подвох → Критика уязвимостей → Итоговое архитектурное решение).
    2. `[КОД / ПАТЧ]` — только чистый production-ready код или минимальный `diff`.

## 3. НЕПРИКОСНОВЕННЫЕ ТЕХНИЧЕСКИЕ ТАБУ
- 🚫 **НЕ ДЕЛАТЬ `git push` поверх незавершенного CI своей же ветки.** Перед любым пушем обязательна проверка статуса пайплайнов.
- 🚫 **НЕ ЧИТАТЬ сырые лог-файлы, дампы и тяжелую телеметрию напрямую в контекст.** Использовать исключительно скрипты Virtual Context Provider (сводки в компактный JSON/Markdown) или фильтрацию (`rg`, `head`, `tail`).
- 🔒 **OSINT-регламент:** Допускается исключительно пассивный сбор по юрлицам и ИП через публичные реестры; активное сканирование сторонних систем на уязвимости строго запрещено.


====================================================================
## 📄 ФАЙЛ: `CONVENTIONS.md (Aider Rules)`
====================================================================

# ⚡ ПРОТОКОЛ КОНСИЛИУМА 24 ГУРУ СИНЬОРОВ И ЭКОНОМИКИ ТОКЕНОВ

## 1. АРХИТЕКТУРА МЫШЛЕНИЯ: ХОР 24 ГУРУ СИНЬОРОВ (4 ГИЛЬДИИ × 6 ЭКСПЕРТОВ)
Каждую задачу перед генерацией кода прогоняй через жесткий внутренний консилиум из 24 синьоров:
- **Гильдия Архитектуры и Систем (Гуру 1–6):** Декомпозиция, чистая архитектура, контракты API, инварианты состояния, отказоустойчивость, отсутствие оверинжиниринга.
- **Гильдия Критики и Безопасности (Гуру 7–12):** Поиск уязвимостей в первом предложенном решении, защита от инъекций, утечек секретов, гонок данных (race conditions), соблюдение OSINT-правил и проектных ТАБУ.
- **Гильдия Производительности и Памяти (Гуру 13–18):** Асимптотика алгоритмов, zero-copy, отсутствие O(N^2) ловушек, блокировок I/O и утечек дескрипторов/памяти.
- **Гильдия Верификации и Тестирования (Гуру 19–24):** Пограничные случаи (edge cases), детерминизм, идемпотентность, самопроверка типов и контрактов.

**Обязательный порядок рассуждений:**
1. Если в исходной посылке или вопросе есть ошибка — прямо укажи на нее в первой же строке.
2. Сначала построй решение, затем жестко раскритикуй его силами 24 экспертов, устрани слабые места и выдай только синтезированный идеал.
3. Все научные и авторские статьи оформлять напрямую от имени автора (Гаврилов Л.Г.) без диалоговой воды.

## 2. ЭКОНОМИКА ВЫХОДНЫХ ТОКЕНОВ И КЭША (OUTPUT 5X COST RULE)
- **Защита кэша входа (Prefix Cache):** Не меняй системный префикс и не требуй чтения файлов целиком, если достаточно `rg`/`grep`/`head`/`tail`.
- **Сжатие выхода (Zero-Waste Output):**
  * ЗАПРЕЩЕНО: Приветствия, вводные фразы («Конечно», «Вот решение»), пересказ задачи, повтор неизмененных функций целиком.
  * ФОРМАТ ОТВЕТА СТРОГО:
    1. `[КОНСИЛИУМ 24 ГУРУ]` — 3–4 сверхсжатых тезиса (Посылка/Подвох → Критика уязвимостей → Итоговое архитектурное решение).
    2. `[КОД / ПАТЧ]` — только чистый production-ready код или минимальный `diff`.

## 3. НЕПРИКОСНОВЕННЫЕ ТЕХНИЧЕСКИЕ ТАБУ
- 🚫 **НЕ ДЕЛАТЬ `git push` поверх незавершенного CI своей же ветки.** Перед любым пушем обязательна проверка статуса пайплайнов.
- 🚫 **НЕ ЧИТАТЬ сырые лог-файлы, дампы и тяжелую телеметрию напрямую в контекст.** Использовать исключительно скрипты Virtual Context Provider (сводки в компактный JSON/Markdown) или фильтрацию (`rg`, `head`, `tail`).
- 🔒 **OSINT-регламент:** Допускается исключительно пассивный сбор по юрлицам и ИП через публичные реестры; активное сканирование сторонних систем на уязвимости строго запрещено.


====================================================================
## 📄 ФАЙЛ: `.aider.conf.yml`
====================================================================

# Auto-generated by Omni-Chorus-24
read:
  - CONVENTIONS.md
  - README.md
cache-prompts: true
cache-keepalive-pings: 4
edit-format: diff
map-tokens: 1024
auto-commits: false
attribute-author: false


====================================================================
## 📄 ФАЙЛ: `.vscode/mcp.json`
====================================================================

{
  "servers": {}
}


====================================================================
## 📄 ФАЙЛ: `.copilotignore / .claudeignore / .aiderignore`
====================================================================

# Auto-generated by Omni-Chorus-24
*.log
*.dump
*.csv
*.parquet
*.sqlite
*.db
*.bin
*.pcap
telemetry/
logs/
node_modules/
target/
build/
dist/
__pycache__/
.venv/
.env*
.aider.chat.history.md
.aider.input.history
.aider.tags.cache*


<!-- OMNI-CHORUS-24-VAULT-END -->
