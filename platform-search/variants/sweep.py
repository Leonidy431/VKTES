"""Скрининговый расчёт 888 вариантов уборки крыш с воздуха.

ВАЖНО: это модель для отсева, не предсказание. Все допущения собраны в ASSUMP и
варьируются в Монте-Карло (устойчивость рейтинга). Подтверждённые источники: config.py
проекта (сопротивление снега, тяга, мощность) и физические константы (лёд: L=334 кДж/кг).
"""
import csv, itertools, math, random, statistics, sys

G = 9.81
SNOW = {"POWDER": dict(rho=100, w=0.4), "SETTLED": dict(rho=350, w=0.4), "WET": dict(rho=500, w=0.2)}
ROOFS = {"FLAT_MEMBRANE": 0.3, "PITCHED_METAL": 0.4, "GREENHOUSE": 0.3}
FRAGILE = {"FLAT_MEMBRANE": False, "PITCHED_METAL": False, "GREENHOUSE": True}
DEPTH = 0.2          # м
ROOF_AREA = 200.0    # м2

BASE = dict(
    thr={"POWDER": 5.0, "SETTLED": 15.0, "WET": 1e9},   # м/с, порог сдува у поверхности (ДОПУЩЕНИЕ)
    resist={"POWDER": 7.0, "SETTLED": 20.0, "WET": 55.0},  # кгс/м при 0.3 м (config.py)
    p15=15.0, tw=2.7, f_blow=0.85, decay_h=4.0, v0=0.5,
    edf_eta=0.35, brush_k=0.35, heat_eta=0.5, spray_kg_per_kg_snow=0.1, e_cut=5000.0, cage_k=0.15, unload=0.8, ref_rate=100.0,
    mu=0.1,
)

POWER = {  # P_avg кВт, P_peak кВт
    "SUPERCAP_SOCKET": (3.5, 15.0, 3.0),
    "TETHER_12KW": (12.0, 15.0, 1.5),
    "BATTERY": (None, None, 1.0),
}
MECH_BASE = {"BLOW": 1, "PLOW": 2, "TOW_SLED": 3, "THERMAL": 2, "SPRAY": 3, "SWARM_BLOW": 4,
             "EDF_JET": 3, "BRUSH": 2.5, "HYBRID": 3.5, "CAGE_MILL": 3}
CONTACT = {"PLOW", "TOW_SLED", "BRUSH", "HYBRID"}
SETUP_MIN = {"BLOW": 5, "PLOW": 10, "TOW_SLED": 15, "THERMAL": 5, "SPRAY": 8, "SWARM_BLOW": 8,
             "EDF_JET": 10, "BRUSH": 10, "HYBRID": 10, "CAGE_MILL": 8}
VERIF = {"PLOW": .7, "TOW_SLED": .5, "BLOW": .4, "THERMAL": .9, "SPRAY": .3, "SWARM_BLOW": .35,
         "EDF_JET": .3, "BRUSH": .35, "HYBRID": .5, "CAGE_MILL": .2}
RISK = {"BLOW": .15, "PLOW": .35, "TOW_SLED": .5, "THERMAL": .45, "SPRAY": .3, "SWARM_BLOW": .4,
        "EDF_JET": .4, "BRUSH": .35, "HYBRID": .4, "CAGE_MILL": .2}


WEIGHTS = (0.35, 0.30, 0.20, 0.15)  # производительность, безопасность, архитектура, проверяемость
if "--weights" in sys.argv:
    WEIGHTS = tuple(float(x) for x in sys.argv[sys.argv.index("--weights") + 1].split(","))


def P_kw(T, a):
    return a["p15"] * (T / 50.0) ** 1.5


def hardware():
    """888 = 8 механизмов x 3 числа винтов x 4 тяги x 3 питания x 3 геометрии (864) + 24 гибрида."""
    out = []
    for m in ["BLOW", "PLOW", "TOW_SLED", "THERMAL", "SPRAY", "SWARM_BLOW", "EDF_JET", "BRUSH"]:
        for n, T, pw, g in itertools.product((4, 6, 8), (20, 35, 50, 70), POWER, (0, 1, 2)):
            out.append((m, n, T, pw, g))
    for n, T, pw in itertools.product((6, 8), (20, 35, 50, 70), POWER):
        out.append(("HYBRID", n, T, pw, 1))
    assert len(out) == 888
    # +108 вариантов для идеи оператора: дрон в защитной сетке, винты рубят снег
    for n, T, pw, g in itertools.product((4, 6, 8), (20, 35, 50, 70), POWER, (0, 1, 2)):
        out.append(("CAGE_MILL", n, T, pw, g))
    return out


def geom_value(m, g):
    if m in ("PLOW", "TOW_SLED", "BRUSH", "EDF_JET", "HYBRID"):
        return (1.0, 1.2, 1.6)[g]          # ширина захвата, м
    if m == "BLOW":
        return (1.0, 1.5, 2.5)[g]          # высота зависания, м
    if m == "SWARM_BLOW":
        return (2, 3, 4)[g]                # число дронов
    if m == "THERMAL":
        return (1.0, 1.5, 2.0)[g]          # ширина нагревателя, м (справочно)
    return (2, 3, 4)[g]                    # SPRAY: число заправок до перерыва (справочно)


def blow_rate(T, n, h, snow, a, ndrone=1):
    t = T / ndrone / n
    D = 0.76 * math.sqrt(t / 6.25)
    A = n * math.pi * D * D / 4
    Tn = a["f_blow"] * (T / ndrone) * G
    if a["f_blow"] * (T / ndrone) < 1.1 * (T / ndrone) / a["tw"]:
        return 0.0, 0.0
    vw = math.sqrt(Tn / (2 * 1.2 * A))
    Deq = math.sqrt(4 * A / math.pi)
    vs = vw * max(0.0, 1 - h / (a["decay_h"] * Deq))
    m = vs / a["thr"][snow]
    if m < 1:
        return 0.0, 0.0
    vadv = a["v0"] * min(1.0, (m - 1) / 0.5) * (0.2 / DEPTH)
    swath = 0.8 * Deq
    return swath * vadv * 3600 * ndrone, P_kw(a["f_blow"] * T, a)


def rate(mech, n, T, pw, g, snow, roof, a):
    """Возвращает (м2/ч эффективный, кВт рабочая) или (0, 0)."""
    W = T / a["tw"]
    geom = geom_value(mech, g)
    pavg, ppk, _ = POWER[pw]
    if FRAGILE[roof] and mech in CONTACT and mech != "CAGE_MILL":
        return 0.0, 0.0
    if mech == "CAGE_MILL":
        w = geom
        Wc = W * (1 + a["cage_k"] * w)              # масса с сеткой
        if T < 1.1 * Wc or snow == "WET":
            return 0.0, 0.0                          # мокрый снег забивает сетку/винты (допущение)
        phov = P_kw(a["unload"] * Wc * 1.1, a)
        if pavg is None:
            return 0.0, 0.0
        avail = (pavg - phov) * 1000
        if avail <= 0:
            return 0.0, 0.0
        rho = SNOW[snow]["rho"]
        r_pow = avail / (a["e_cut"] * rho * DEPTH) * 3600      # м2/ч, ограничение мощностью
        r_geo = w * a["v0"] * 3600
        r = min(r_pow, r_geo)
        p = phov + r / 3600 * rho * DEPTH * a["e_cut"] / 1000
        if p > ppk:
            return 0.0, 0.0
        return r, p                                  # питание уже учтено через avail
    if mech == "HYBRID":
        r, p = rate("BLOW", n, T, pw, 1, snow, roof, a)
        if r == 0:
            r, p = rate("PLOW", n, T, pw, g, snow, roof, a)
        return r * 0.95, p
    if mech == "BLOW":
        r, p = blow_rate(T, n, geom, snow, a)
    elif mech == "SWARM_BLOW":
        r, p = blow_rate(T, n, 1.5, snow, a, ndrone=geom)
    elif mech == "PLOW":
        F = a["resist"][snow] * geom * (DEPTH / 0.3) + a["mu"] * W
        ok = 0.5 * T >= 1.2 * F and T * math.cos(math.radians(30)) >= 1.1 * W
        r, p = (geom * a["v0"] * 3600, P_kw(T, a)) if ok else (0.0, 0.0)
    elif mech == "TOW_SLED":
        F = a["resist"][snow] * geom * (DEPTH / 0.3) + 0.5 * a["mu"] * W
        th = min(45.0, math.degrees(math.acos(min(1.0, 1.1 * W / T))))
        ok = T * math.sin(math.radians(th)) * 0.9 >= 1.2 * F and th > 5
        r, p = (geom * a["v0"] * 3600, P_kw(T, a)) if ok else (0.0, 0.0)
    elif mech == "EDF_JET":
        F = a["resist"][snow] * geom * (DEPTH / 0.3)
        ok = 0.5 * T >= 1.2 * F / a["edf_eta"] and 0.9 * T >= 1.1 * W
        r, p = (geom * 0.3 * 3600, P_kw(T, a)) if ok else (0.0, 0.0)
    elif mech == "BRUSH":
        F = a["brush_k"] * a["resist"][snow] * geom * (DEPTH / 0.3)
        ok = snow != "WET" and 0.5 * T >= 1.2 * F and T * 0.866 >= 1.1 * W
        r, p = (geom * 0.4 * 3600, P_kw(0.6 * T, a) + 0.4 * geom) if ok else (0.0, 0.0)
    elif mech == "THERMAL":
        rho = SNOW[snow]["rho"]
        E = rho * DEPTH * (2.1 * 5 + 334) * 1000          # Дж/м2 (c=2.1 кДж/кгK, dT=5K, L=334 кДж/кг)
        phov = P_kw(W * 1.2, a)
        if pavg is None:
            return 0.0, 0.0
        avail = max(0.0, pavg - phov) * 1000
        r, p = (avail * a["heat_eta"] * 3600 / E, pavg) if avail > 0 else (0.0, 0.0)
        return r, p
    elif mech == "SPRAY":
        pay = T / 1.2 - W
        if pay <= 2:
            return 0.0, 0.0
        area = pay / (a["spray_kg_per_kg_snow"] * SNOW[snow]["rho"] * DEPTH)
        tsort = 12.0 / 60.0
        r, p = area / tsort, P_kw(T * 0.85, a)
        if snow == "WET":
            r *= 0.5
    else:
        raise ValueError(mech)
    if r <= 0:
        return 0.0, 0.0
    # ограничение источником питания
    if pavg is None:           # батарея: 0.25 массы аппарата, 200 Вт·ч/кг, замена АКБ 0.5 ч
        e_kwh = 0.25 * W * 0.2
        t_h = e_kwh / max(p, 0.1)
        return r * t_h / (t_h + 0.5), p
    duty = min(1.0, pavg / p)
    if p > ppk:
        return 0.0, 0.0
    return r * duty, p


def score_variant(v, a):
    mech, n, T, pw, g = v
    pc = 0.0
    det = {}
    for roof, rw in ROOFS.items():
        s = 0.0
        for snow, sw in SNOW.items():
            r, _ = rate(mech, n, T, pw, g, snow, roof, a)
            s += sw["w"] * min(1.0, r / a["ref_rate"])
            if roof == "PITCHED_METAL":
                det[snow] = r
        pc += rw * s
    perf = pc
    risk = RISK[mech] + (0.25 if pw != "BATTERY" else 0.0) + (0.05 * (n - 4) / 4)
    safety = max(0.0, 1 - risk)
    cx = MECH_BASE[mech] + POWER[pw][2] + (1 if n == 4 else 1.5 if n == 6 else 2)
    arch = max(0.0, 1 - cx / 12)
    verif = VERIF[mech]
    tot = WEIGHTS[0] * perf + WEIGHTS[1] * safety + WEIGHTS[2] * arch + WEIGHTS[3] * verif
    if perf == 0:
        tot = 0.0
    return tot, perf, safety, arch, verif, det


def evaluate(a):
    return [(v,) + score_variant(v, a) for v in hardware()]


def perturb(rng):
    a = {k: (dict(v) if isinstance(v, dict) else v) for k, v in BASE.items()}
    for s in ("POWDER", "SETTLED"):
        a["thr"][s] *= rng.uniform(0.6, 1.5)
    for s in a["resist"]:
        a["resist"][s] *= rng.uniform(0.7, 1.4)
    a["decay_h"] *= rng.uniform(0.6, 1.6)
    a["edf_eta"] *= rng.uniform(0.6, 1.4)
    a["brush_k"] *= rng.uniform(0.6, 1.4)
    a["heat_eta"] *= rng.uniform(0.6, 1.2)
    a["spray_kg_per_kg_snow"] *= rng.uniform(0.5, 3.0)
    a["e_cut"] *= rng.uniform(0.4, 3.0)
    a["cage_k"] *= rng.uniform(0.7, 1.6)
    return a


if __name__ == "__main__":
    base = evaluate(BASE)
    base_sorted = sorted(base, key=lambda r: -r[1])
    rng = random.Random(888)
    N = 300
    top1, top10 = {}, {}
    for _ in range(N):
        res = sorted(evaluate(perturb(rng)), key=lambda r: -r[1])
        top1[res[0][0]] = top1.get(res[0][0], 0) + 1
        for r in res[:10]:
            top10[r[0]] = top10.get(r[0], 0) + 1
    out_csv = "variants_888.csv" if WEIGHTS == (0.35, 0.30, 0.20, 0.15) else "variants_888_w%s.csv" % "-".join(str(w) for w in WEIGHTS)
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rank", "mechanism", "rotors", "Tmax_kgf", "power", "geom_idx", "geom_value", "score",
                    "perf", "safety", "architecture", "verifiability", "rate_powder_m2h", "rate_settled_m2h",
                    "rate_wet_m2h", "mc_top10_share"])
        for i, (v, tot, perf, saf, arch, ver, det) in enumerate(base_sorted, 1):
            w.writerow([i, v[0], v[1], v[2], v[3], v[4], geom_value(v[0], v[4]), round(tot, 3), round(perf, 3),
                        round(saf, 3), round(arch, 3), round(ver, 3), round(det["POWDER"], 1),
                        round(det["SETTLED"], 1), round(det["WET"], 1), round(top10.get(v, 0) / N, 2)])
    feas = [r for r in base if r[1] > 0]
    print("variants", len(base), "feasible(score>0)", len(feas))
    by = {}
    for r in base:
        by.setdefault(r[0][0], []).append(r[1])
    for m, xs in sorted(by.items(), key=lambda kv: -max(kv[1])):
        print(f"{m:11s} n={len(xs):3d} feasible={sum(1 for x in xs if x>0):3d} best={max(xs):.3f}")
    print("TOP10 base:")
    for r in base_sorted[:10]:
        print(r[0], round(r[1], 3), "MC top10 share", round(top10.get(r[0], 0) / N, 2))
    print("MC top1 winners:", sorted(top1.items(), key=lambda kv: -kv[1])[:5])
