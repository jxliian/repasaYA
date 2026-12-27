"""Simulador de planificación de tiempo real para la relación del Tema 4 de SCD.

Tiempo discreto (unidades enteras), un procesador. Sirve para comprobar los
cronogramas y las cifras de los problemas 79–106 y para generar las figuras
TikZ de `relaciones/SCD/temas34/`. Convenios de la relación: P = 1 es la
máxima prioridad, empates por menor índice, terminar en el plazo es válido.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from fractions import Fraction
from functools import reduce
from itertools import product


def lcm(*xs: int) -> int:
    return reduce(lambda a, b: a * b // math.gcd(a, b), xs)


def liu_layland(n: int) -> float:
    return n * (2 ** (1 / n) - 1)


def utilization(tasks) -> Fraction:
    return sum(Fraction(c, t) for c, t, *_ in tasks)


# ---------------------------------------------------------------------------
# Análisis del tiempo de respuesta (prioridades fijas)
# ---------------------------------------------------------------------------

def rta(tasks, blocking=None, limit_key="D"):
    """tasks: lista (C, T, D) ordenada por prioridad decreciente.

    Devuelve por tarea la lista de iteraciones w y el veredicto.
    Se detiene al converger o al superar D.
    """
    out = []
    for i, (c, t, d) in enumerate(tasks):
        b = blocking[i] if blocking else 0
        w = c + b + sum(cj for cj, *_ in tasks[:i])
        it = [w]
        while True:
            nw = c + b + sum(math.ceil(w / tj) * cj for cj, tj, _ in tasks[:i])
            it.append(nw)
            if nw == w or nw > d:
                break
            w = nw
        out.append({"iters": it, "R": it[-1], "ok": it[-1] <= d})
    return out


# ---------------------------------------------------------------------------
# Ejecutivo cíclico: búsqueda exhaustiva de asignación de trabajos a marcos
# ---------------------------------------------------------------------------

def cyclic_candidates(tasks):
    tm = lcm(*[t for _, t, _ in tasks])
    cmax = max(c for c, *_ in tasks)
    dmin = min(d for *_, d in tasks)
    divs = [ts for ts in range(1, tm + 1) if tm % ts == 0]
    return tm, [ts for ts in divs if cmax <= ts <= dmin], divs


def cyclic_plan(tasks, ts):
    """Asigna cada trabajo a un marco [kTs,(k+1)Ts) con ta <= kTs y (k+1)Ts <= d.

    Devuelve (plan, None) o (None, motivo). plan[k] = lista de (tarea, nº trabajo).
    Búsqueda con retroceso, trabajos ordenados por plazo.
    """
    tm = lcm(*[t for _, t, _ in tasks])
    nf = tm // ts
    jobs = []
    for i, (c, t, d) in enumerate(tasks):
        for k in range(tm // t):
            ta = k * t
            frames = [f for f in range(nf) if f * ts >= ta and (f + 1) * ts <= ta + d]
            if not frames:
                return None, f"el trabajo {k + 1} de τ{i + 1} (activo en {ta}, plazo {ta + d}) no cabe en ningún marco completo"
            jobs.append((ta + d, i, k, c, frames))
    jobs.sort()
    load = [0] * nf
    plan = [[] for _ in range(nf)]

    def bt(j):
        if j == len(jobs):
            return True
        _, i, k, c, frames = jobs[j]
        for f in frames:
            if load[f] + c <= ts:
                load[f] += c
                plan[f].append((i, k))
                if bt(j + 1):
                    return True
                load[f] -= c
                plan[f].pop()
        return False

    if bt(0):
        for p in plan:
            p.sort()
        return plan, None
    return None, "no hay asignación de trabajos a marcos que respete la capacidad de los marcos"


# ---------------------------------------------------------------------------
# Simulación general
# ---------------------------------------------------------------------------

@dataclass
class Job:
    task: str          # nombre de la tarea o petición
    release: int
    cost: int
    deadline: int | None
    prio: int = 99     # prioridad nominal (menor = más prioritaria)
    idx: int = 0       # nº de activación
    left: int = 0
    start: int | None = None
    finish: int | None = None
    segments: list = field(default_factory=list)

    def __post_init__(self):
        self.left = self.cost


def periodic_jobs(tasks, horizon, names=None, prios=None):
    jobs = []
    for i, tk in enumerate(tasks):
        c, t = tk[0], tk[1]
        d = tk[2] if len(tk) > 2 else t
        phase = tk[3] if len(tk) > 3 else 0
        name = names[i] if names else f"τ{i + 1}"
        p = prios[i] if prios else i + 1
        k = 0
        while phase + k * t < horizon:
            jobs.append(Job(name, phase + k * t, c, phase + k * t + d, p, k))
            k += 1
    return jobs


def _add_seg(job, t):
    if job.segments and job.segments[-1][1] == t:
        job.segments[-1][1] = t + 1
    else:
        job.segments.append([t, t + 1])


def simulate(jobs, horizon, policy="fp", keep_running_on_tie=False, server=None,
             aperiodic=None, stop_when_done=False):
    """Simula hasta `horizon` (o más si stop_when_done y quedan trabajos).

    policy: 'fp' prioridades fijas (Job.prio), 'edf', 'llf'.
    server: dict opcional con kind in {'background','polling','deferred','sporadic'},
            Cs, Ts, prio (posición entre las periódicas). Atiende `aperiodic`
            (lista de Job) en FIFO.
    Devuelve dict con trace (lista por instante del nombre que ejecuta),
    budget (presupuesto al inicio de cada instante), eventos y trabajos.
    """
    aperiodic = sorted(aperiodic or [], key=lambda j: (j.release, j.task))
    trace, budget_trace, events = [], [], []
    running = None
    cs = server["Cs"] if server else 0
    repl = []  # servidor esporádico: (instante, cantidad)
    t = 0
    misses = []
    while True:
        pending = aperiodic if aperiodic else jobs
        if t >= horizon and (not stop_when_done or all(j.finish is not None for j in pending)):
            break
        if t > 10 * horizon + 200:
            break
        # recargas
        if server:
            if server["kind"] in ("polling", "deferred") and t % server["Ts"] == 0:
                if cs != server["Cs"] and t:
                    events.append((t, "recarga", server["Cs"]))
                cs = server["Cs"]
            if server["kind"] == "sporadic":
                for tr, q in [r for r in repl if r[0] == t]:
                    cs = min(server["Cs"], cs + q)
                    events.append((t, "reposición", q))
                repl = [r for r in repl if r[0] != t]
        # plazos incumplidos (se registran una vez)
        for j in jobs:
            if j.deadline is not None and j.finish is None and t >= j.deadline and j.release < t and j not in misses and j.left > 0:
                misses.append(j)
                events.append((j.deadline, "incumple", j.task))
        ready = [j for j in jobs if j.release <= t and j.left > 0]
        pend_ap = [j for j in aperiodic if j.release <= t and j.left > 0]
        cand = list(ready)
        srv_job = None
        if server and pend_ap:
            if server["kind"] == "background":
                srv_job = pend_ap[0]
            elif cs > 0:
                srv_job = pend_ap[0]
        # servidor sondeante: si le toca y no hay peticiones, pierde el presupuesto
        if server and server["kind"] == "polling" and cs > 0 and not pend_ap:
            higher = [j for j in ready if j.prio < server["prio"]]
            if not higher:
                events.append((t, "sondeo sin peticiones", cs))
                cs = 0
        choice = None
        if policy == "fp":
            pool = [(j.prio, j.release, j.task, j) for j in cand]
            if srv_job is not None:
                sp = server["prio"] if server["kind"] != "background" else 999
                pool.append((sp, srv_job.release, "S", srv_job))
            if pool:
                pool.sort(key=lambda x: (x[0], x[1], x[2]))
                choice = pool[0][3]
                if keep_running_on_tie and running in [p[3] for p in pool] and running.left > 0:
                    best = pool[0][0]
                    rp = [p for p in pool if p[3] is running][0][0]
                    if rp == best:
                        choice = running
        elif policy in ("edf", "llf"):
            def key(j):
                if policy == "edf":
                    return (j.deadline, j.prio)
                return (j.deadline - t - j.left, j.prio)
            if cand:
                cand.sort(key=key)
                choice = cand[0]
                if policy == "llf" and running in cand and key(running)[0] == key(choice)[0]:
                    choice = running
        if choice is None:
            trace.append(None)
        else:
            if choice.start is None:
                choice.start = t
            _add_seg(choice, t)
            choice.left -= 1
            name = choice.task
            if server and choice in aperiodic and server["kind"] != "background":
                cs -= 1
                if server["kind"] == "sporadic":
                    repl.append((t + server["Ts"], 1))
                name = "S:" + choice.task
            trace.append(name)
            if choice.left == 0:
                choice.finish = t + 1
        budget_trace.append(cs)
        running = choice if choice is not None and choice.left > 0 else None
        t += 1
    return {"trace": trace, "budget": budget_trace, "events": events, "jobs": jobs,
            "aperiodic": aperiodic, "misses": misses}


# ---------------------------------------------------------------------------
# Protocolos de recursos (problema 94)
# ---------------------------------------------------------------------------

def simulate_resources(spec, protocol, horizon=30):
    """spec: lista de dicts {name, prio, release, steps}; steps = lista de
    ('cpu', n) | ('lock', r) | ('unlock', r). Protocolos: 'none', 'npcs'
    (sección crítica no expulsable), 'pip', 'ppp' (techo inmediato).
    Empate de prioridad efectiva: se mantiene la tarea en ejecución.
    """
    ceil = {}
    for s in spec:
        for st in s["steps"]:
            if st[0] == "lock":
                ceil[st[1]] = min(ceil.get(st[1], 99), s["prio"])
    tasks = []
    for s in spec:
        prog = []
        for st in s["steps"]:
            if st[0] == "cpu":
                prog += [("cpu", None)] * st[1]
            else:
                prog.append(st)
        tasks.append({**s, "prog": prog, "pc": 0, "held": [], "done": None, "seg": [], "cs": []})
    owner = {}
    trace = []
    running = None

    now = {"t": 0}

    def eff(tk):
        p = tk["prio"]
        if protocol == "npcs" and tk["held"]:
            p = 0
        if protocol == "ppp":
            for r in tk["held"]:
                p = min(p, ceil[r])
        if protocol == "pip":
            # herencia transitiva: prioridad de las tareas que bloquea
            for o in tasks:
                if o is not tk and blocked_by(o) is tk:
                    p = min(p, eff(o))
        return p

    def blocked_by(tk):
        if tk["done"] is not None or tk["pc"] >= len(tk["prog"]) or tk["release"] > now["t"]:
            return None
        op = tk["prog"][tk["pc"]]
        if op[0] == "lock" and op[1] in owner and owner[op[1]] is not tk:
            return owner[op[1]]
        return None

    for t in range(horizon):
        now["t"] = t
        # ejecuta operaciones instantáneas (lock/unlock) de la tarea elegida
        ready = [tk for tk in tasks if tk["release"] <= t and tk["done"] is None]
        if not ready:
            trace.append(None)
            continue
        while True:
            runnable = [tk for tk in ready if blocked_by(tk) is None]
            runnable.sort(key=lambda tk: (eff(tk), tk["prio"]))
            if not runnable:
                choice = None
                break
            choice = runnable[0]
            if running in runnable and eff(running) == eff(choice):
                choice = running
            op = choice["prog"][choice["pc"]]
            if op[0] == "lock":
                owner[op[1]] = choice
                choice["held"].append(op[1])
                choice["pc"] += 1
                continue
            if op[0] == "unlock":
                del owner[op[1]]
                choice["held"].remove(op[1])
                choice["pc"] += 1
                if choice["pc"] >= len(choice["prog"]):
                    choice["done"] = t
                    ready = [tk for tk in ready if tk is not choice]
                continue
            break
        if choice is None:
            trace.append(None)
            running = None
            continue
        incs = bool(choice["held"])
        trace.append((choice["name"], eff(choice), incs))
        choice["pc"] += 1
        if choice["pc"] >= len(choice["prog"]):
            choice["done"] = t + 1
        running = choice if choice["done"] is None else None
    return {"trace": trace, "tasks": tasks, "ceil": ceil}


def segments_from_trace(trace, name):
    segs = []
    for t, x in enumerate(trace):
        n = x if isinstance(x, str) or x is None else x[0]
        if n == name:
            if segs and segs[-1][1] == t:
                segs[-1][1] = t + 1
            else:
                segs.append([t, t + 1])
    return segs
