"""Genera los cronogramas TikZ (fig/*.tex) de la relación del Tema 4.

Todos salen de simulaciones (`str_sim.py`), no de dibujos a mano: si cambia
un dato, se vuelve a ejecutar y las figuras cuadran con el texto.

    python3 gen_figuras.py
"""
import copy
import os

from str_sim import Job, periodic_jobs, simulate, simulate_resources, cyclic_plan

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "fig")
COL = ["scdPrimary", "scdOrange", "scdTeal", "scdAccent", "scdRed", "scdGreen", "gray"]


def gantt(path, rows, horizon, width=15.0, label_every=None, budget=None, notes=None, title=None):
    """rows: lista de dicts {label, segs, rel, dl, color, hatch(segs opcionales)}."""
    u = min(0.55, width / horizon)
    if label_every is None:
        label_every = next(s for s in (1, 2, 4, 5, 10, 20, 40, 50, 100) if horizon / s <= 26)
    h = 0.55
    gap = 0.9
    n = len(rows) + (1 if budget else 0)
    L = []
    L.append(r"\begin{tikzpicture}[x=%.4fcm,y=1cm,font=\scriptsize]" % u)
    top = n * gap
    # rejilla
    for t in range(0, horizon + 1):
        if t % label_every == 0:
            L.append(r"\draw[scdBorderGray] (%d,0) -- (%d,%.2f);" % (t, t, top))
            L.append(r"\node[below,gray] at (%d,0) {%d};" % (t, t))
    L.append(r"\draw[->,gray] (0,0) -- (%.2f,0) node[right] {$t$};" % (horizon + 0.6 / u * 0.3))
    for r_i, row in enumerate(rows):
        y = top - (r_i + 1) * gap + 0.15
        c = row.get("color", COL[r_i % len(COL)])
        L.append(r"\node[left] at (0,%.2f) {%s};" % (y + h / 2, row["label"]))
        L.append(r"\draw[gray!50] (0,%.2f) -- (%d,%.2f);" % (y, horizon, y))
        for a, b in row.get("segs", []):
            L.append(r"\fill[%s!70] (%s,%.2f) rectangle (%s,%.2f);" % (c, a, y, b, y + h))
            L.append(r"\draw[%s!90!black] (%s,%.2f) rectangle (%s,%.2f);" % (c, a, y, b, y + h))
        for a, b in row.get("cs", []):  # sección crítica: rayado oscuro
            L.append(r"\fill[pattern=north east lines,pattern color=black!70] (%s,%.2f) rectangle (%s,%.2f);" % (a, y, b, y + h))
        for a, b in row.get("wait", []):  # bloqueado esperando un recurso
            L.append(r"\draw[scdRed,thick,dashed] (%s,%.2f) -- (%s,%.2f);" % (a, y + h / 2, b, y + h / 2))
        for t in row.get("rel", []):
            L.append(r"\draw[-{Latex[length=1.6mm]},thick,scdDarkBlue] (%s,%.2f) -- (%s,%.2f);" % (t, y, t, y + h + 0.28))
        for t in row.get("dl", []):
            L.append(r"\draw[-{Latex[length=1.6mm]},thick,scdRed] (%s,%.2f) -- (%s,%.2f);" % (t, y + h + 0.28, t, y))
        for t, txt in row.get("marks", []):
            L.append(r"\node[above,font=\tiny] at (%s,%.2f) {%s};" % (t, y + h + 0.05, txt))
    if budget:
        y = 0.2
        k = 0.5 / max(1, budget["max"])
        L.append(r"\node[left] at (0,%.2f) {$c_s$};" % (y + 0.25))
        pts = []
        for t, v in enumerate(budget["values"][:horizon]):
            pts.append("(%d,%.2f) -- (%d,%.2f)" % (t, y + v * k, t + 1, y + v * k))
        L.append(r"\draw[scdGreen,thick] " + " -- ".join(pts) + ";")
        L.append(r"\draw[gray!50] (0,%.2f) -- (%d,%.2f);" % (y, horizon, y))
        for v in range(0, budget["max"] + 1):
            L.append(r"\node[right,gray,font=\tiny] at (%d,%.2f) {%d};" % (horizon, y + v * k, v))
    L.append(r"\end{tikzpicture}")
    with open(os.path.join(FIG, path), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


def rows_from_sim(res, names, horizon, labels=None, show_dl=True):
    rows = []
    for i, n in enumerate(names):
        js = [j for j in res["jobs"] + res["aperiodic"] if j.task == n]
        segs = [s for j in js for s in j.segments if s[0] < horizon]
        rel = [j.release for j in js if j.release <= horizon]
        dl = [j.deadline for j in js if j.deadline is not None and j.deadline <= horizon] if show_dl else []
        rows.append({"label": (labels or names)[i], "segs": segs, "rel": rel, "dl": dl})
    return rows


def lab(n):
    return "$\\tau_%s$" % n[1:] if n.startswith("τ") else "$%s_%s$" % (n[0], n[1:])


def periodic_fig(path, tasks, horizon, policy="fp", prios=None, notes=None):
    js = periodic_jobs(tasks, horizon, prios=prios)
    r = simulate(js, horizon, policy=policy)
    names = [f"τ{i + 1}" for i in range(len(tasks))]
    gantt(path, rows_from_sim(r, names, horizon, [lab(n) for n in names]), horizon)
    return r


def cyclic_fig(path, tasks, ts):
    plan, _ = cyclic_plan(tasks, ts)
    tm = len(plan) * ts
    rows = []
    for i, (c, t, d) in enumerate(tasks):
        segs = []
        for f, p in enumerate(plan):
            off = f * ts + sum(tasks[a][0] for a, _ in p[: [x for x, _ in p].index(i)]) if i in [x for x, _ in p] else None
            if off is not None:
                segs.append([off, off + c])
        rows.append({"label": lab(f"τ{i + 1}"), "segs": segs, "rel": list(range(0, tm + 1, t)), "dl": []})
    gantt(path, rows, tm)
    # marcos
    with open(os.path.join(FIG, path), encoding="utf-8") as fh:
        s = fh.read()
    n = len(tasks)
    extra = "\n".join(r"\draw[scdDarkBlue,very thick] (%d,0) -- (%d,%.2f);" % (f * ts, f * ts, n * 0.9) for f in range(len(plan) + 1))
    s = s.replace(r"\end{tikzpicture}", extra + "\n" + r"\end{tikzpicture}")
    with open(os.path.join(FIG, path), "w", encoding="utf-8") as fh:
        fh.write(s)


def server_fig(path, kind, cs, ts, prio, tasks, reqs, horizon):
    js = periodic_jobs(tasks, horizon + 12)
    ap = [Job(n, t, c, None) for n, t, c in reqs]
    srv = dict(kind=kind, Cs=cs, Ts=ts, prio=prio)
    r = simulate(js, horizon, server=srv, aperiodic=ap, stop_when_done=True)
    hz = max(horizon, max(j.finish for j in ap))
    names = [f"τ{i + 1}" for i in range(len(tasks))]
    rows = rows_from_sim(r, names, hz, [lab(n) for n in names])
    for j in ap:
        rows.append({"label": lab(j.task), "segs": j.segments, "rel": [j.release], "dl": [], "color": "scdGreen"})
    budget = None if kind == "background" else {"values": r["budget"], "max": cs}
    gantt(path, rows, hz, budget=budget)
    return r


def resource_fig(path, spec, protocol, horizon=12):
    r = simulate_resources(copy.deepcopy(spec), protocol, horizon)
    rows = []
    for s in spec:
        segs, cs = [], []
        for t, x in enumerate(r["trace"]):
            if x and x[0] == s["name"]:
                segs.append([t, t + 1])
                if x[2]:
                    cs.append([t, t + 1])
        rows.append({"label": lab(s["name"]), "segs": segs, "cs": cs, "rel": [s["release"]], "dl": []})
    gantt(path, rows, horizon)
    return r


def main():
    os.makedirs(FIG, exist_ok=True)
    cyclic_fig("p81_ts20.tex", [(10, 40, 40), (18, 50, 50), (10, 200, 200), (20, 200, 200)], 20)
    cyclic_fig("p82_ts4.tex", [(2, 6, 6), (2, 8, 8), (3, 12, 12)], 4)
    cyclic_fig("p83_ts10.tex", [(3, 10, 10), (2, 10, 10), (4, 20, 20), (5, 40, 40)], 10)
    cyclic_fig("p83_ts5.tex", [(3, 10, 10), (2, 10, 10), (4, 20, 20), (5, 40, 40)], 5)
    periodic_fig("p85.tex", [(10, 40), (20, 60), (20, 80)], 240)
    periodic_fig("p86.tex", [(20, 60), (20, 80), (20, 120)], 240)
    periodic_fig("p87_rms.tex", [(1, 5), (1, 10), (2, 20), (10, 20), (7, 100)], 100)
    periodic_fig("p87_edf.tex", [(1, 5), (1, 10), (2, 20), (10, 20), (7, 100)], 100, policy="edf")
    periodic_fig("p89.tex", [(1, 3, 2), (3, 6, 5), (2, 13, 13)], 13)
    periodic_fig("p90.tex", [(1, 4), (2, 6), (3, 8)], 24, policy="edf")
    periodic_fig("p91.tex", [(2, 6, 5), (2, 8, 4), (4, 12, 8)], 24, policy="edf")
    periodic_fig("p92_dm.tex", [(2, 6, 5), (2, 8, 4), (4, 12, 8)], 24, prios=[2, 1, 3])
    for pol in ("edf", "llf"):
        js = [Job("J1", 0, 3, 7, 1), Job("J2", 1, 2, 5, 2), Job("J3", 2, 2, 8, 3)]
        r = simulate(js, 9, policy=pol)
        gantt(f"p93_{pol}.tex", rows_from_sim(r, ["J1", "J2", "J3"], 9, ["$J_1$", "$J_2$", "$J_3$"]), 9)
    spec94 = [
        dict(name="τ1", prio=1, release=2, steps=[("lock", "x"), ("cpu", 1), ("unlock", "x"), ("cpu", 1)]),
        dict(name="τ2", prio=2, release=3, steps=[("cpu", 3)]),
        dict(name="τ3", prio=3, release=0, steps=[("cpu", 1), ("lock", "x"), ("cpu", 4), ("unlock", "x"), ("cpu", 1)]),
    ]
    for prot in ("none", "npcs", "pip", "ppp"):
        resource_fig(f"p94_{prot}.tex", spec94, prot, 12)
    reqs = [("J1", 2, 2), ("J2", 7, 2), ("J3", 17, 1)]
    t99 = [(1, 5), (2, 8)]
    server_fig("p100_bg.tex", "background", 0, 6, 999, t99, reqs, 24)
    server_fig("p101_poll.tex", "polling", 1, 6, 1.5, t99, reqs, 24)
    server_fig("p103_def.tex", "deferred", 1, 6, 1.5, t99, reqs, 24)
    server_fig("p105_spor.tex", "sporadic", 1, 6, 1.5, t99, reqs, 24)
    server_fig("p104_def.tex", "deferred", 1, 4, 0, [(1, 5), (2, 10)],
               [("J1", 3, 1), ("J2", 4, 1), ("J3", 9, 1), ("J4", 10, 1), ("J5", 15, 1)], 20)
    server_fig("p106_spor.tex", "sporadic", 2, 6, 1.5, [(1, 4), (2, 6)], [("J1", 2, 2), ("J2", 5, 1), ("J3", 10, 2)], 24)
    print("figuras:", sorted(os.listdir(FIG)))


if __name__ == "__main__":
    main()


def teoria():
    """Figuras de los ejemplos de las diapositivas para el documento de teoría."""
    # Ejecutivo cíclico de la diapositiva 4.19: A B C | A B D E | A B C | A B D
    tareas = {"A": 10, "B": 8, "C": 5, "D": 4, "E": 2}
    plan = [["A", "B", "C"], ["A", "B", "D", "E"], ["A", "B", "C"], ["A", "B", "D"]]
    segs = {k: [] for k in tareas}
    for f, p in enumerate(plan):
        t = f * 25
        for k in p:
            segs[k].append([t, t + tareas[k]])
            t += tareas[k]
    per = {"A": 25, "B": 25, "C": 50, "D": 50, "E": 100}
    rows = [{"label": k, "segs": segs[k], "rel": list(range(0, 101, per[k])), "dl": []} for k in tareas]
    gantt("t_ciclico.tex", rows, 100)
    with open(os.path.join(FIG, "t_ciclico.tex"), encoding="utf-8") as fh:
        s = fh.read()
    extra = "\n".join(r"\draw[scdDarkBlue,very thick] (%d,0) -- (%d,%.2f);" % (x, x, 5 * 0.9) for x in range(0, 101, 25))
    with open(os.path.join(FIG, "t_ciclico.tex"), "w", encoding="utf-8") as fh:
        fh.write(s.replace(r"\end{tikzpicture}", extra + "\n" + r"\end{tikzpicture}"))
    # RMS sin pasar Liu-Layland (4.40-4.41), ventana [0,160]
    periodic_fig("t_rms_ll.tex", [(10, 30), (10, 40), (10, 50)], 160)
    # EDF frente a RMS (4.44): (2,5) y (4,7)
    periodic_fig("t_edf.tex", [(2, 5), (4, 7)], 22, policy="edf")
    periodic_fig("t_rms.tex", [(2, 5), (4, 7)], 22)
    # Servidor esporádico (4.72): Cs=2, Ts=6, J1(2,2), J2(5,1), sin periódicas
    ap = [Job("J1", 2, 2, None), Job("J2", 5, 1, None)]
    r = simulate([], 12, server=dict(kind="sporadic", Cs=2, Ts=6, prio=0), aperiodic=ap, stop_when_done=True)
    rows = [{"label": "$J_1$", "segs": ap[0].segments, "rel": [2], "dl": [], "color": "scdGreen"},
            {"label": "$J_2$", "segs": ap[1].segments, "rel": [5], "dl": [], "color": "scdGreen"}]
    gantt("t_espor.tex", rows, 12, budget={"values": r["budget"], "max": 2})


if __name__ == "__main__":
    teoria()
