"""Геометрический расчёт струй несущих винтов «Борея» v4.1 и v4.2.

Модель — импульсная теория плюс геометрия; это не CFD. Струя каждого винта
считается цилиндром радиуса R_w = R/sqrt(2) (сжатие дальнего следа по импульсной
теории) вдоль оси, обратной тяге. Поворот задан как в OpenSCAD:
rotate([a, b, 0]) = Ry(b)·Rx(a), затем поворот луча Rz(i·60°).

Считается:
  1. вертикальная доля тяги;
  2. глубина, на которой струи соседних винтов начинают перекрываться;
  3. где ось струи пробивает сферу-клетку (широта);
  4. какая доля сечения струи перекрыта лопатками клетки по фазе качания ±25°.
Единицы: мм, градусы. Все входы взяты из hardware/openscad/params.scad.
"""

from __future__ import annotations

import json
import math
import sys

import numpy as np

SPHERE_R = 770.0
ARM_R = 490.0
PROP_R = 457.0 / 2
ROTOR_DZ = 50.0  # плоскость винта над центром сферы (motor_h + 8), мм
N = 6
PADDLE_LATS = (-65.0, -15.0)  # v4.2; v4.1 было (-55, -35)
PADDLE_PER_ROW = 12
PADDLE_W, PADDLE_H = 140.0, 60.0
SWING = 25.0
WAKE_R = PROP_R / math.sqrt(2)
SOLIDITY = 1.0  # доля непрозрачной площади лопатки: 1.0 сплошная, 0.4 расчёска v4.3


def rx(a: float) -> np.ndarray:
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a: float) -> np.ndarray:
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a: float) -> np.ndarray:
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def rotors(cant: float, dihedral: float) -> list[tuple[np.ndarray, np.ndarray]]:
    out = []
    for i in range(N):
        sign = 1 if i % 2 == 0 else -1
        r = rz(i * 360 / N) @ ry(dihedral) @ rx(sign * cant)
        pos = rz(i * 360 / N) @ np.array([ARM_R, 0.0, ROTOR_DZ])
        thrust = r @ np.array([0.0, 0.0, 1.0])
        out.append((pos, -thrust))  # ось струи = против тяги
    return out


def overlap_depth(p1, d1, p2, d2, max_depth=4000.0, step=5.0) -> float | None:
    s = 0.0
    while s <= max_depth:
        if np.linalg.norm((p1 + d1 * s) - (p2 + d2 * s)) < 2 * WAKE_R:
            return s
        s += step
    return None


def sphere_hit(p, d) -> np.ndarray:
    b = float(p @ d)
    c = float(p @ p) - SPHERE_R**2
    s = -b + math.sqrt(b * b - c)
    return p + d * s


def paddle_points(swing_deg: float) -> list[np.ndarray]:
    pts = []
    for lat in PADDLE_LATS:
        for k in range(PADDLE_PER_ROW):
            lon = k * 360 / PADDLE_PER_ROW
            la, lo = math.radians(lat), math.radians(lon)
            v = SPHERE_R * np.array(
                [math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]
            )
            pts.append(rx(swing_deg) @ v)  # качание клетки вокруг оси кардана X
    return pts


FULL_COVER = False  # v4.4: расчёски по всей сфере, зубья наружу
COMB_LATS = range(-50, 81, 15)
COMB_ARC = 300.0


def comb_points_full(swing_deg: float) -> list[np.ndarray]:
    pts = []
    r_c = SPHERE_R + PADDLE_H / 2  # зубья наружу: центр расчёски над сеткой
    for j, lat in enumerate(COMB_LATS):
        n = max(4, round(2 * math.pi * SPHERE_R * math.cos(math.radians(lat)) / COMB_ARC))
        for k in range(n):
            lon = k * 360 / n + (j % 2) * 180 / n
            la, lo = math.radians(lat), math.radians(lon)
            v = r_c * np.array(
                [math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]
            )
            pts.append(rx(swing_deg) @ v)
    return pts


def blockage(p, d) -> tuple[float, float]:
    hit = sphere_hit(p, d)
    area = math.pi * WAKE_R**2
    fr = []
    for sw in np.linspace(-SWING, SWING, 21):
        pts = comb_points_full(sw) if FULL_COVER else paddle_points(sw)
        n_in = sum(1 for q in pts if np.linalg.norm(q - hit) < WAKE_R)
        fr.append(n_in * PADDLE_W * PADDLE_H * SOLIDITY / area)
    return float(np.mean(fr)), float(np.max(fr))


def analyse(name: str, cant: float, dihedral: float) -> dict:
    rs = rotors(cant, dihedral)
    vert = float(np.mean([-d[2] for _, d in rs]))
    depths = [overlap_depth(*rs[i], *rs[(i + 1) % N]) for i in range(N)]
    lats, bl_mean, bl_max = [], [], []
    for p, d in rs:
        h = sphere_hit(p, d)
        lats.append(math.degrees(math.asin(h[2] / SPHERE_R)))
        m, x = blockage(p, d)
        bl_mean.append(m)
        bl_max.append(x)
    return {
        "variant": name,
        "cant_deg": cant,
        "dihedral_deg": dihedral,
        "vertical_thrust_fraction": round(vert, 4),
        "adjacent_wake_overlap_depth_mm": [None if x is None else round(x) for x in depths],
        "wake_hit_latitude_deg": [round(x, 1) for x in lats],
        "paddle_blockage_mean": round(float(np.mean(bl_mean)), 3),
        "paddle_blockage_max": round(float(np.max(bl_max)), 3),
    }


def run(
    name: str,
    cant: float,
    dihedral: float,
    lats: tuple[float, float],
    solidity: float,
    full: bool = False,
) -> dict:
    global PADDLE_LATS, SOLIDITY, FULL_COVER
    PADDLE_LATS, SOLIDITY, FULL_COVER = lats, solidity, full
    return analyse(name, cant, dihedral)


if __name__ == "__main__":
    res = [
        run("v4.1 (сплошные, -55/-35)", 20, 5, (-55.0, -35.0), 1.0),
        run("v4.2 (сплошные, -65/-15)", 15, -12, (-65.0, -15.0), 1.0),
        run("v4.3 (расчёска 0.4, -65/-15)", 15, -12, (-65.0, -15.0), 0.4),
        run("v4.3b (расчёска 0.4, -55/-35)", 15, -12, (-55.0, -35.0), 0.4),
        run(
            "v4.4 (расчёски наружу по всей сфере, 112 шт.)", 15, -12, (-65.0, -15.0), 0.4, full=True
        ),
    ]
    json.dump(res, sys.stdout, ensure_ascii=False, indent=1)
