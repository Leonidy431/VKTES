"""Чертежи «Борея» по ЕСКД: формат А3, рамка и основная надпись (ГОСТ 2.104, форма 1),
три вида (ГОСТ 2.305), размеры (ГОСТ 2.307), линии (ГОСТ 2.303), масштабы (ГОСТ 2.302).

Размеры берутся из тех же параметров, что модель OpenSCAD (hardware/openscad/*.scad).
Шрифт: DejaVu Sans Oblique — замена шрифта типа Б ГОСТ 2.304 (шрифта ГОСТ в песочнице нет).
Выход: hardware/drawings/BOREAS_cage_drawings.pdf (+ PNG каждого листа).
Запуск: python3 scripts/drawings/gost_drawings.py
"""

from __future__ import annotations

import itertools
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "hardware" / "drawings"
A3W, A3H = 420.0, 297.0
THICK, THIN = 0.7, 0.35  # мм, ГОСТ 2.303 (s = 0.7)
MM2PT = 72 / 25.4
FONT = {"family": "DejaVu Sans", "style": "oblique"}

# --- параметры из hardware/openscad/params.scad и brush_holder.scad ---
SPHERE_R = 770.0
HOOP_W, HOOP_T = 20.0, 4.0
GFRP_T, PET_T, PET_W = 2.0, 1.0, 19.0
OVERLAP = 150.0
BH = {"L": 150.0, "W": 26.0, "H": 14.0, "slot": 5.5, "neck": 3.2, "stop": 5.0,
      "tie_w": 8.0, "tie_h": 2.6, "tie_x": 35.0, "gw": 20.6, "gh": 4.4}


class Sheet:
    def __init__(self, title: str, code: str, material: str, scale: str, mass: str, n: int, total: int):
        self.fig = plt.figure(figsize=(A3W / 25.4, A3H / 25.4))
        self.ax = self.fig.add_axes((0, 0, 1, 1))
        self.ax.set_xlim(0, A3W)
        self.ax.set_ylim(0, A3H)
        self.ax.set_aspect("equal")
        self.ax.axis("off")
        self.frame()
        self.title_block(title, code, material, scale, mass, n, total)

    # линии
    def line(self, xs, ys, w=THICK, style="-"):
        dash = {"-": "-", "c": (0, (12, 3, 1, 3)), "h": (0, (4, 2))}[style]
        self.ax.plot(xs, ys, color="k", lw=w * MM2PT, linestyle=dash, solid_capstyle="butt")

    def rect(self, x, y, w, h, lw=THICK, style="-"):
        self.line([x, x + w, x + w, x, x], [y, y, y + h, y + h, y], lw, style)

    def text(self, x, y, s, size=3.5, ha="left", va="bottom", rot=0):
        self.ax.text(x, y, s, fontsize=size * MM2PT * 1.0, ha=ha, va=va, rotation=rot, **FONT)

    def frame(self):
        self.rect(20, 5, A3W - 25, A3H - 10, THICK)

    def title_block(self, title, code, material, scale, mass, n, total):
        x0, y0 = A3W - 5 - 185, 5
        self.rect(x0, y0, 185, 55, THICK)
        for y in (5, 10, 15, 20, 25, 30, 35, 40, 45, 50):
            self.line([x0, x0 + 65], [y0 + y, y0 + y], THIN if y not in (25, 30) else THICK)
        for x in (7, 17, 40, 55, 65):
            self.line([x0 + x, x0 + x], [y0, y0 + 55], THICK if x in (17, 40, 55, 65) else THIN)
        self.line([x0 + 65, x0 + 185], [y0 + 40, y0 + 40], THICK)
        self.line([x0 + 65, x0 + 185], [y0 + 15, y0 + 15], THICK)
        self.line([x0 + 135, x0 + 135], [y0, y0 + 40], THICK)
        self.line([x0 + 135, x0 + 185], [y0 + 20, y0 + 20], THICK)
        self.line([x0 + 135, x0 + 185], [y0 + 35, y0 + 35], THICK)
        for x in (152, 167):
            self.line([x0 + x, x0 + x], [y0 + 20, y0 + 40], THICK)
        self.line([x0 + 135, x0 + 185], [y0 + 15, y0 + 15], THICK)
        self.line([x0 + 155, x0 + 155], [y0 + 15, y0 + 20], THIN)
        rows = ["Утв.", "Н. контр.", "", "Т. контр.", "Пров.", "Разраб."]
        for i, r in enumerate(rows):
            self.text(x0 + 1, y0 + 1 + 5 * i, r, 2.5)
        self.text(x0 + 18, y0 + 26, "Гаврилов Л.Г.", 2.5)
        self.text(x0 + 18, y0 + 21, "Claude (черн.)", 2.5)
        self.text(x0 + 1, y0 + 51, "Изм.  Лист  № докум.   Подп.  Дата", 2.2)
        self.text(x0 + 125, y0 + 47.5, code, 7, ha="center", va="center")
        self.text(x0 + 100, y0 + 27.5, title, 4.5, ha="center", va="center")
        self.text(x0 + 125, y0 + 7.5, material, 3.2, ha="center", va="center")
        self.text(x0 + 137, y0 + 36, "Лит.", 2.5)
        self.text(x0 + 154, y0 + 36, "Масса", 2.5)
        self.text(x0 + 169, y0 + 36, "Масштаб", 2.5)
        self.text(x0 + 159.5, y0 + 27, mass, 3.2, ha="center")
        self.text(x0 + 176, y0 + 27, scale, 3.5, ha="center")
        self.text(x0 + 137, y0 + 16, f"Лист {n}", 2.5)
        self.text(x0 + 157, y0 + 16, f"Листов {total}", 2.5)
        self.text(x0 + 160, y0 + 7.5, "Проект «Борей»", 3.2, ha="center", va="center")
        # графа 26 (обозначение, повёрнутое) — ГОСТ 2.104
        self.rect(20, A3H - 5 - 14, 70, 14, THICK)
        self.text(55, A3H - 12, code, 4, ha="center", va="center", rot=180)

    # размеры ГОСТ 2.307: выносные тонкие, стрелки, число над линией
    def dim(self, p1, p2, off, value, size=3.5):
        p1, p2 = np.array(p1, float), np.array(p2, float)
        d = p2 - p1
        n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) or 1)
        a, b = p1 + n * off, p2 + n * off
        for p, q in ((p1, a), (p2, b)):
            e = q + n * 2 * np.sign(off or 1)
            self.line([p[0], e[0]], [p[1], e[1]], THIN)
        self.ax.annotate("", xy=b, xytext=a, arrowprops={"arrowstyle": "<|-|>", "lw": THIN * MM2PT,
                                                           "mutation_scale": 6, "color": "k"})
        mid = (a + b) / 2 + n * 1.2 * np.sign(off or 1)
        ang = math.degrees(math.atan2(d[1], d[0]))
        if ang > 90 or ang < -90:
            ang += 180
        self.text(mid[0], mid[1], value, size, ha="center", va="bottom" if off >= 0 else "top", rot=ang)

    def label(self, x, y, s, size=5):
        self.text(x, y, s, size, ha="center")

    def save(self, pdf: PdfPages, png: Path):
        pdf.savefig(self.fig)
        self.fig.savefig(png, dpi=120)
        plt.close(self.fig)


# ---------- геометрия плетения такро ----------
PHI = (1 + 5 ** 0.5) / 2
AXES = np.array([[0, 1, PHI], [0, -1, PHI], [1, PHI, 0], [-1, PHI, 0], [PHI, 0, 1], [-PHI, 0, 1]], float)
AXES /= np.linalg.norm(AXES, axis=1)[:, None]


def hoop_basis(n):
    a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(n, a)
    u /= np.linalg.norm(u)
    return u, np.cross(n, u)


def crossings():
    out = []
    for i, j in itertools.combinations(range(len(AXES)), 2):
        d = np.cross(AXES[i], AXES[j])
        d /= np.linalg.norm(d)
        out += [(i, j, d), (i, j, -d)]
    return out


def weave():
    """Порядок «над/под»: вдоль каждого обруча чередовать; подобрать фазы так, чтобы в каждом
    перекрестье один обруч сверху, другой снизу. Возвращает {(i,j,k): верхний обруч} и признак успеха."""
    cr = crossings()
    order = {}
    for h in range(len(AXES)):
        u, v = hoop_basis(AXES[h])
        mine = [(math.atan2(p[2] @ v, p[2] @ u), k) for k, p in enumerate(cr) if h in p[:2]]
        order[h] = [k for _, k in sorted(mine)]
    for phases in itertools.product((0, 1), repeat=len(AXES)):
        top = {}
        ok = True
        for k, (i, j, _) in enumerate(cr):
            oi = (order[i].index(k) + phases[i]) % 2 == 0
            oj = (order[j].index(k) + phases[j]) % 2 == 0
            if oi == oj:
                ok = False
                break
            top[k] = i if oi else j
        if ok:
            return cr, top, True
    return cr, {}, False


def project(p, view):
    x, y, z = p
    return {"front": (x, z), "left": (y, z), "top": (x, -y)}[view]


def sheet_cage(pdf):
    s = Sheet("Клетка плетёная W6.\nСхема переплетения", "БРЖ.01.000 СП", "см. спецификацию", "1:20", "≈3,7 кг", 1, 3)
    k = 1 / 20
    centers = {"front": (110, 190), "left": (230, 190), "top": (110, 85)}
    names = {"front": "Главный вид", "left": "Вид слева", "top": "Вид сверху"}
    t = np.linspace(0, 2 * math.pi, 361)
    for view, (cx, cy) in centers.items():
        for n in AXES:
            u, v = hoop_basis(n)
            pts = [SPHERE_R * (math.cos(a) * u + math.sin(a) * v) for a in t]
            xy = np.array([project(p, view) for p in pts]) * k
            s.line(cx + xy[:, 0], cy + xy[:, 1], THICK)
        r = SPHERE_R * k
        s.line([cx - r - 5, cx + r + 5], [cy, cy], THIN, "c")
        s.line([cx, cx], [cy - r - 5, cy + r + 5], THIN, "c")
        s.label(cx, cy + r + 8, names[view], 3.5)
    s.dim((centers["front"][0] - SPHERE_R * k, centers["front"][1] - SPHERE_R * k - 2),
          (centers["front"][0] + SPHERE_R * k, centers["front"][1] - SPHERE_R * k - 2), -6, "⌀1540")
    # схема переплетения: вид вдоль оси вершины, видимая полусфера
    cr, top, ok = weave()
    cx, cy, k2 = 330, 160, 1 / 12
    view_dir = AXES[0]
    ub, vb = hoop_basis(view_dir)
    for h, n in enumerate(AXES):
        u, v = hoop_basis(n)
        seg = []
        for a in t:
            p = SPHERE_R * (math.cos(a) * u + math.sin(a) * v)
            seg.append((p @ ub * k2, p @ vb * k2, p @ view_dir >= -1e-6))
        for (x1, y1, f1), (x2, y2, f2) in zip(seg, seg[1:]):
            if f1 and f2:
                s.line([cx + x1, cx + x2], [cy + y1, cy + y2], THICK)
    for kk, (i, j, d) in enumerate(cr):
        if d @ view_dir < 0:
            continue
        x, y = cx + d @ ub * SPHERE_R * k2, cy + d @ vb * SPHERE_R * k2
        s.ax.add_patch(plt.Circle((x, y), 2.2, fill=True, color="white", zorder=3))
        s.text(x, y - 1.2, str(top.get(kk, -1) + 1), 2.5, ha="center", va="bottom")
    s.label(cx, cy + SPHERE_R * k2 + 8, "Схема переплетения (вид по оси вершины, М 1:12)", 3.5)
    tr = [
        "1. Обручей 6 (БРЖ.01.001), оси — оси вершин икосаэдра.",
        "2. Перекрестий 30; окон 32 (12 пятиугольных, 20 треугольных).",
        "3. Цифра в кружке — номер обруча, идущего СВЕРХУ;",
        "   вдоль каждого обруча «над — под» чередуются.",
        f"4. Схема чередования проверена расчётом: {'да' if ok else 'НЕТ — см. журнал'}.",
        "5. Перекрестья стянуть стяжкой PA66 (УФ) с ходом ~2 мм.",
        "6. Нахлёсты обручей разнести по кругу не менее 60°.",
        "7. *Размеры для справок.",
    ]
    s.text(240, 95, "Технические требования", 4)
    for i, line in enumerate(tr):
        s.text(240, 88 - 5.5 * i, line, 3)
    return s, ok


def sheet_hoop(pdf):
    s = Sheet("Обруч", "БРЖ.01.001", "Стеклопл. полоса 20×2 + лента PET 19×1 (2 шт.)", "1:10", "≈0,62 кг", 2, 3)
    k = 1 / 10
    cx, cy, R = 120, 170, SPHERE_R
    t = np.linspace(0, 2 * math.pi, 361)
    for rr in (R, R - HOOP_T):
        s.line(cx + rr * k * np.cos(t), cy + rr * k * np.sin(t), THICK)
    s.line([cx - R * k - 5, cx + R * k + 5], [cy, cy], THIN, "c")
    s.line([cx, cx], [cy - R * k - 5, cy + R * k + 5], THIN, "c")
    s.label(cx, cy + R * k + 7, "Главный вид", 3.5)
    s.dim((cx - R * k, cy - R * k - 3), (cx + R * k, cy - R * k - 3), -6, "⌀1540")
    # вид слева: полоса ребром (ширина 20 × высота 1540)
    lx = 225
    s.rect(lx - HOOP_W * k / 2, cy - R * k, HOOP_W * k, 2 * R * k)
    s.line([lx, lx], [cy - R * k - 5, cy + R * k + 5], THIN, "c")
    s.label(lx, cy + R * k + 7, "Вид слева", 3.5)
    # вид сверху: полоса сверху (1540 × толщина 4)
    s.rect(cx - R * k, 55, 2 * R * k, HOOP_W * k)
    s.line([cx - R * k - 5, cx + R * k + 5], [55 + HOOP_W * k / 2, 55 + HOOP_W * k / 2], THIN, "c")
    s.label(cx, 63, "Вид сверху", 3.5)
    # сечение А-А, 5:1
    sx, sy, k5 = 300, 175, 5.0
    s.rect(sx, sy, GFRP_T * k5, HOOP_W * k5)
    s.rect(sx - PET_T * k5, sy + 0.5 * k5, PET_T * k5, PET_W * k5, THIN)
    s.rect(sx + GFRP_T * k5, sy + 0.5 * k5, PET_T * k5, PET_W * k5, THIN)
    for yy in np.arange(sy, sy + HOOP_W * k5, 3):
        s.line([sx, sx + GFRP_T * k5], [yy, min(yy + 3, sy + HOOP_W * k5)], THIN)
    s.label(sx + 5, sy + HOOP_W * k5 + 6, "А–А (5:1)", 3.5)
    s.dim((sx - PET_T * k5, sy), (sx + (GFRP_T + PET_T) * k5, sy), -6, "4")
    s.dim((sx + (GFRP_T + PET_T) * k5, sy), (sx + (GFRP_T + PET_T) * k5, sy + HOOP_W * k5), -8, "20")
    s.text(lx + 6, cy + 2, "А", 5)
    s.text(lx + 6, cy - 6, "А", 5)
    developed = 2 * math.pi * (R - HOOP_T / 2) + OVERLAP
    tr = [
        f"1. Длина заготовки полосы {developed:.0f} ±2 мм (развёртка по средней линии",
        f"   ⌀{2 * R - HOOP_T:.0f} мм + нахлёст {OVERLAP:.0f} мм).",
        "2. Нахлёст склеить эпоксидным клеем, обмотать стеклотканью 3 слоя,",
        "   ширина обмотки 200 мм; выдержка 24 ч при +20 °C.",
        "3. Ленту PET 19×1 наклеить с двух сторон по всей длине.",
        "4. Отклонение от круглости не более 10 мм.",
        "5. Торцы полосы зашкурить, покрыть лаком.",
        "6. Количество на изделие — 6 шт. (вариант W10 — 10 шт.).",
    ]
    s.text(255, 120, "Технические требования", 4)
    for i, line in enumerate(tr):
        s.text(255, 113 - 5.5 * i, line, 3)
    return s


def sheet_holder(pdf):
    b = BH
    s = Sheet("Держатель щётки", "БРЖ.01.002", "ASA (печать FDM, Neptune 4 Pro)", "2:1", "≈12 г", 3, 3)
    k = 2.0
    # главный вид (спереди): длина × высота
    fx, fy = 40, 175
    L, W, H = b["L"] * k, b["W"] * k, b["H"] * k
    s.rect(fx, fy, L, H)
    sz = (b["H"] - b["neck"] - b["slot"]) * k
    s.rect(fx + b["stop"] * k, fy + sz, L - 2 * b["stop"] * k, b["slot"] * k, THIN, "h")
    s.rect(fx, fy, L, b["gh"] * k, THIN, "h")
    for x in (-b["tie_x"], b["tie_x"]):
        s.rect(fx + L / 2 + (x - b["tie_w"] / 2) * k, fy + (b["gh"] + 1.5) * k, b["tie_w"] * k, b["tie_h"] * k)
    s.line([fx + L / 2, fx + L / 2], [fy - 5, fy + H + 5], THIN, "c")
    s.label(fx + L / 2, fy + H + 18, "Главный вид", 3.5)
    s.dim((fx, fy + H), (fx + L, fy + H), 8, "150")
    s.dim((fx + L, fy), (fx + L, fy + H), -8, "14")
    s.dim((fx + L / 2 - b["tie_x"] * k, fy), (fx + L / 2 + b["tie_x"] * k, fy), -10, "70")
    # вид слева: ширина × высота (профиль Т-паза и паза обруча)
    lx, ly = fx + L + 35, fy
    s.rect(lx, ly, W, H)
    gw, gh = b["gw"] * k, b["gh"] * k
    s.rect(lx + (W - gw) / 2, ly, gw, gh)
    s.rect(lx + (W - b["slot"] * k) / 2, ly + sz, b["slot"] * k, b["slot"] * k)
    s.rect(lx + (W - b["neck"] * k) / 2, ly + H - b["neck"] * k, b["neck"] * k, b["neck"] * k)
    s.line([lx + W / 2, lx + W / 2], [ly - 5, ly + H + 5], THIN, "c")
    s.label(lx + W / 2, ly + H + 18, "Вид слева", 3.5)
    s.dim((lx, ly + H), (lx + W, ly + H), 8, "26")
    s.dim((lx + (W - gw) / 2, ly), (lx + (W + gw) / 2, ly), -8, "20,6")
    s.dim((lx + W, ly), (lx + W, ly + gh), -8, "4,4")
    s.dim((lx + (W - b["slot"] * k) / 2, ly + sz + b["slot"] * k), (lx + (W + b["slot"] * k) / 2, ly + sz + b["slot"] * k), 14, "5,5")
    s.dim((lx + (W - b["neck"] * k) / 2, ly + H), (lx + (W + b["neck"] * k) / 2, ly + H), 20, "3,2")
    # вид сверху: длина × ширина
    tx, ty = fx, 85
    s.rect(tx, ty, L, W)
    s.rect(tx + b["stop"] * k, ty + (W - b["neck"] * k) / 2, L - 2 * b["stop"] * k, b["neck"] * k)
    s.rect(tx, ty + (W - b["slot"] * k) / 2, b["stop"] * k, b["slot"] * k)
    s.line([tx - 5, tx + L + 5], [ty + W / 2, ty + W / 2], THIN, "c")
    s.label(tx + L / 2, ty - 10, "Вид сверху", 3.5)
    s.dim((tx, ty + W), (tx + b["stop"] * k, ty + W), 8, "5")
    tr = [
        "1. Печать ASA, сопло 0,4, слой 0,2 мм, 4 периметра, заполнение 40 %,",
        "   ориентация — пазом вверх; поддержки не нужны.",
        "2. Неуказанные предельные отклонения размеров — ±0,2 мм.",
        "3. Основание щётки 5×5 (Mebax 00-00001495) вводить с открытого торца.",
        "4. Крепление к обручу — 2 стяжки PA66 7,6 мм (УФ-стойкие).",
        "5. Количество на изделие — 112 шт.",
        "6. Острые кромки притупить R0,5.",
    ]
    s.text(250, 120, "Технические требования", 4)
    for i, line in enumerate(tr):
        s.text(250, 113 - 5.5 * i, line, 3)
    return s


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with PdfPages(OUT / "BOREAS_cage_drawings.pdf") as pdf:
        s, ok = sheet_cage(pdf)
        s.save(pdf, OUT / "BRZH_01_000_cage.png")
        sheet_hoop(pdf).save(pdf, OUT / "BRZH_01_001_hoop.png")
        sheet_holder(pdf).save(pdf, OUT / "BRZH_01_002_holder.png")
    print("weave consistent:", ok)


if __name__ == "__main__":
    main()
