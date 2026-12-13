"""Выбор вело-аккумулятора для посадки v4.5 из 88 конфигураций (8 элементов × 11 схем).
Данные элементов — паспортные (номинал, макс. длит. ток, масса); корпус+BMS = +25 % массы.
Задача: 48 В шина (13S или 14S), ток посадки P/U при P=5 кВт (не замерено для v4.5), ≥28 Вт·ч.
"""
import json

P, E_NEED = 5000.0, 27.8
CELLS = {  # имя: (Ач, А длит., г)
    "Molicel P45B 21700": (4.5, 45, 70), "Molicel P42A 21700": (4.2, 45, 70),
    "Samsung 40T 21700": (4.0, 35, 67), "Samsung 50E 21700": (5.0, 10, 69),
    "LG M50LT 21700": (5.0, 7.3, 69), "Samsung 30Q 18650": (3.0, 15, 48),
    "Sony VTC6 18650": (3.0, 20, 47), "LG MJ1 18650": (3.5, 10, 49),
}
CONF = [(s, p) for s in (13, 14) for p in (1, 2, 3, 4, 5)] + [(13, 6)]
rows = []
for name, (ah, amax, g) in CELLS.items():
    for s, p in CONF:
        U = 3.6 * s
        I = P / U
        Imax = amax * p
        Wh = U * ah * p
        kg = s * p * g / 1000 * 1.25
        ok = Imax >= 1.3 * I and Wh * 0.8 >= E_NEED
        rows.append(dict(cell=name, cfg=f"{s}S{p}P", U=round(U, 1), I=round(I), Imax=Imax,
                         Wh=round(Wh), kg=round(kg, 2), ok=ok))
good = sorted([r for r in rows if r["ok"]], key=lambda r: r["kg"])
print(f"всего {len(rows)}, подходят {len(good)}")
for r in good[:6]:
    print(r)
json.dump({"P_W": P, "all": rows, "best": good[0]}, open("result.json", "w"), ensure_ascii=False, indent=1)
