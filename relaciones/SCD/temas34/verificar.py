"""Comprobaciones independientes de las soluciones de las relaciones 3 y 4 de SCD.

Tema 3: explora TODOS los entrelazamientos de cada protocolo (procesos finitos,
citas y envíos asíncronos FIFO) y comprueba seguridad y ausencia de interbloqueo.
Tema 4: no vuelve a simular; revisa instante a instante que las trazas de
`str_sim` cumplen las reglas del enunciado y contrasta con cálculos aparte.

    python3 verificar.py
"""
import copy
import math
from collections import deque
from itertools import combinations, permutations, product

import str_sim as S

# ------------------------------------------------------------------ Tema 3
# Un proceso es una función estado -> lista de transiciones:
#   ("tau", nuevo) | ("ssend", destino, valor, nuevo) | ("send", destino, valor, nuevo)
#   | ("recv", origen, f) con f(valor) -> nuevo estado (o None si no concuerda)


def explora(procs, inicio, check=None, fin=None, limite=600_000):
    """Devuelve (nº de estados, estados de interbloqueo). `check` hace asertos."""
    names = list(procs)
    ini = (tuple(inicio[n] for n in names), ())
    vistos, cola, muertos = {ini}, deque([ini]), []
    while cola:
        est = cola.popleft()
        loc, can = est
        chans = dict(can)
        if check:
            check(dict(zip(names, loc)), chans)
        trans = {n: procs[n](loc[i]) for i, n in enumerate(names)}
        sig = []

        def pon(cambios, ch):
            nl = tuple(cambios.get(n, loc[i]) for i, n in enumerate(names))
            sig.append((nl, tuple(sorted((k, v) for k, v in ch.items() if v))))

        for n in names:
            for t in trans[n]:
                if t[0] == "tau":
                    pon({n: t[1]}, chans)
                elif t[0] == "send":
                    ch = dict(chans)
                    ch[(n, t[1])] = ch.get((n, t[1]), ()) + (t[2],)
                    pon({n: t[3]}, ch)
                elif t[0] == "recv":
                    q = chans.get((t[1], n), ())
                    if q:
                        nuevo = t[2](q[0])
                        if nuevo is not None:
                            ch = dict(chans)
                            ch[(t[1], n)] = q[1:]
                            pon({n: nuevo}, ch)
                    for u in trans[t[1]]:
                        if u[0] == "ssend" and u[1] == n:
                            nuevo = t[2](u[2])
                            if nuevo is not None:
                                pon({n: nuevo, t[1]: u[3]}, chans)
        if not sig and not (fin and fin(dict(zip(names, loc)))):
            muertos.append(dict(zip(names, loc)))
        for x in sig:
            if x not in vistos:
                vistos.add(x)
                cola.append(x)
        assert len(vistos) < limite, "demasiados estados"
    return len(vistos), muertos


def p64(con_fin):
    def cliente(i):
        def f(s):
            if s == "pide":
                return [("send", "C", "PET", "espera")]
            if s == "espera":
                return [("recv", "C", lambda v: "tarea")]
            if s == "tarea":
                return [("send", "C", "FIN", "pide")] if con_fin else [("tau", "pide")]
        return f

    def ctrl(s):
        n, grupo, env, activos = s
        if env < 3 and n == 3:  # enviando los tres permisos
            return [("send", f"P{grupo[env]}", "PERMISO", (0, (), 0, 3 if con_fin else 0) if env == 2 else (3, grupo, env + 1, activos))]
        r = []
        for i in range(6):
            if n < 3 and activos == 0:
                r.append(("recv", f"P{i}", lambda v, i=i: (n + 1, grupo + (i,), 0, 0) if v == "PET" else None))
            if activos > 0:
                r.append(("recv", f"P{i}", lambda v, i=i: (n, grupo, 0, activos - 1) if v == "FIN" else None))
        return r

    def check(l, ch):
        n, g, *_ = l["C"]
        assert n <= 3 and len(set(g)) == len(g)
        if con_fin:
            assert sum(l[f"P{i}"] == "tarea" for i in range(6)) <= 3

    procs = {f"P{i}": cliente(i) for i in range(6)}
    procs["C"] = ctrl
    ini = {f"P{i}": "pide" for i in range(6)}
    ini["C"] = (0, (), 0, 0)
    return explora(procs, ini, check)


def p65(activos):
    def prod(i):
        return lambda s: [("ssend", "B", i, 0)] if i in activos else []

    def buf(s):
        cola, ult = s
        r = [("recv", f"P{i}", lambda v, i=i: (cola + (v,), i)) for i in range(3) if len(cola) < 4 and i != ult]
        if len(cola) >= 2:
            r.append(("ssend", "K", cola[0], (cola[1:], ult)))
        return r

    def cons(s):
        return [("recv", "B", lambda v: "consume")] if s == "recibe" else [("tau", "recibe")]

    def check(l, ch):
        c, _ = l["B"]
        assert len(c) <= 4 and all(a != b for a, b in zip(c, c[1:]))

    procs = {f"P{i}": prod(i) for i in range(3)}
    procs.update(B=buf, K=cons)
    return explora(procs, {"P0": 0, "P1": 0, "P2": 0, "B": ((), -1), "K": "recibe"}, check)


def p66(B, total=5):
    """Con datos numerados 0..total-1 en un vector circular real de tamaño B."""
    def prod(s):
        return [("ssend", "B", s, s + 1)] if s < total else []

    def cons(c):
        def f(s):
            fase, leidos = s
            if leidos == total:
                return []
            if fase == "pide":
                return [("ssend", "B", "PET", ("recibe", leidos))]
            def ok(v):
                assert v == leidos, f"consumidor {c} recibe {v}, esperaba {leidos}"
                return ("pide", leidos + 1)
            return [("recv", "B", ok)]
        return f

    def buf(s):
        d, np, sig = s
        r = []
        if np - min(sig) < B:
            r.append(("recv", "P", lambda v: (d[: np % B] + (v,) + d[np % B + 1:], np + 1, sig)))
        # respuesta con send: se modela como paso siguiente
        for c in range(3):
            if sig[c] < np:
                r.append(("recv", f"C{c}", lambda v, c=c: ("resp", c, d, np, sig)))
        return r

    def buf2(s):
        if s[0] == "resp":
            _, c, d, np, sig = s
            return [("send", f"C{c}", d[sig[c] % B], (d, np, sig[:c] + (sig[c] + 1,) + sig[c + 1:]))]
        return buf(s)

    procs = {"P": prod, "B": buf2, **{f"C{c}": cons(c) for c in range(3)}}
    ini = {"P": 0, "B": ((None,) * B, 0, (0, 0, 0)), **{f"C{c}": ("pide", 0) for c in range(3)}}
    return explora(procs, ini, fin=lambda l: all(l[f"C{c}"][1] == total for c in range(3)))


def p67(M):
    def com(s):
        return [("ssend", "O", "PEDIR", "come")] if s == "pide" else [("tau", "pide")]

    def olla(s):
        rac, pend, ordenar = s
        if ordenar:
            return [("send", "K", "REPONER", (rac, True, False))]
        r = []
        if rac > 0:
            r += [("recv", f"S{i}", lambda v: (rac - 1, pend, rac == 1)) for i in range(3)]
        if pend:
            r.append(("recv", "K", lambda v: (M, False, False)))
        return r

    def coc(s):
        if s == "duerme":
            return [("recv", "O", lambda v: "prepara")]
        return [("send", "O", "LLENA", "duerme")]

    def check(l, ch):
        rac, pend, _ = l["O"]
        assert 0 <= rac <= M and len(ch.get(("O", "K"), ())) <= 1
        assert not (pend and rac > 0)

    procs = {**{f"S{i}": com for i in range(3)}, "O": olla, "K": coc}
    return explora(procs, {"S0": "pide", "S1": "pide", "S2": "pide", "O": (M, False, False), "K": "duerme"}, check)


def secuencial(progs):
    """Programas rectos: lista de ('ssend',dst) | ('send',dst) | ('recv',src); el dato es (emisor, nº de envío)."""
    def proc(n):
        def f(s):
            pc, rec = s
            if pc == len(progs[n]):
                return []
            op, otro = progs[n][pc]
            if op == "recv":
                return [("recv", otro, lambda v: (pc + 1, rec + (v,)))]
            val = n if op == "ssend*" else n
            return [("ssend" if op.startswith("ssend") else "send", otro, val, (pc + 1, rec))]
        return f
    fin = lambda l: all(l[n][0] == len(progs[n]) for n in progs)
    return explora({n: proc(n) for n in progs}, {n: (0, ()) for n in progs}, fin=fin)


def p68(N, modo, rondas=None):
    """Anillo con datos reales: valor local 2^i, así la suma dice qué valores se han contado."""
    R = N - 1 if rondas is None else rondas
    res = {}

    def proc(i):
        primero_recibe = {"todos": False, "uno": i == 0, "paridad": i % 2 == 1}[modo]
        nxt, ant = f"P{(i + 1) % N}", f"P{(i - 1) % N}"

        def f(s):
            r, paso, suma, env, rec = s
            if r == R:
                return []
            ops = ["recv", "ssend"] if primero_recibe else ["ssend", "recv"]
            def avanza(rec):
                return (r, 1, suma, env, rec) if paso == 0 else (r + 1, 0, suma + rec, rec, None)
            if ops[paso] == "ssend":
                return [("ssend", nxt, env, avanza(rec))]
            return [("recv", ant, lambda v: avanza(v))]
        return f

    def check(l, ch):
        for n, s in l.items():
            if s[0] == R:
                res[n] = s[2]

    out = explora({f"P{i}": proc(i) for i in range(N)}, {f"P{i}": (0, 0, 2 ** i, 2 ** i, None) for i in range(N)},
                  check, fin=lambda l: all(s[0] == R for s in l.values()))
    return out, all(res.get(f"P{i}") == 2 ** N - 1 for i in range(N))


def p70(K, n):
    """Versión a escala: prohibido exactamente K usuarios, n clientes."""
    maxi = [0]

    def cli(s):
        return {"entra": [("send", "C", "ENTRAR", "esp1")], "esp1": [("recv", "C", lambda v: "usa")],
                "usa": [("send", "C", "SALIR", "esp2")], "esp2": [("recv", "C", lambda v: "entra")]}[s]

    def ctrl(s):
        oc, resp = s
        if resp is not None:
            return [("send", f"P{resp}", "OK", (oc, None))]
        r = []
        for i in range(n):
            if oc != K - 1:
                r.append(("recv", f"P{i}", lambda v, i=i: (oc + 1, i) if v == "ENTRAR" else None))
            if oc > 0:
                r.append(("recv", f"P{i}", lambda v, i=i: (oc - 1, i) if v == "SALIR" else None))
        return r

    def check(l, ch):
        maxi[0] = max(maxi[0], l["C"][0])
        assert l["C"][0] != K

    procs = {**{f"P{i}": cli for i in range(n)}, "C": ctrl}
    return explora(procs, {**{f"P{i}": "entra" for i in range(n)}, "C": (0, None)}, check), maxi[0]


def p71(L=9):
    """Las secuencias que acepta el impresor son EXACTAMENTE las que cumplen a) y b)."""
    acept = {()}
    frontera = {((), 0, -1)}
    for _ in range(L):
        nueva = set()
        for seq, k, ult in frontera:
            nueva.add((seq + (2,), k + 2, ult))
            if k >= 1 and ult != 0:
                nueva.add((seq + (0,), k - 1, 0))
            if k >= 1 and ult != 1:
                nueva.add((seq + (1,), k - 1, 1))
        frontera = nueva
        acept |= {s for s, *_ in nueva}

    def legal(seq):
        pr = [d for d in seq if d != 2]
        if any(a == b for a, b in zip(pr, pr[1:])):
            return False
        return all(sum(d != 2 for d in seq[:i]) <= 2 * seq[:i].count(2) for i in range(1, len(seq) + 1))

    return acept == {s for l in range(L + 1) for s in product(range(3), repeat=l) if legal(s)}


def p74(N, modo):
    progs = {}
    for i in range(N):
        otros = [j for j in range(N) if j != i]
        if modo == "todos_primero":
            p = [("ssend", f"P{j}") for j in otros] + [("recv", f"P{j}") for j in otros]
        elif modo == "async":
            p = [("send", f"P{j}") for j in otros] + [("recv", f"P{j}") for j in otros]
        else:
            p = []
            for j in otros:
                p += [("ssend", f"P{j}"), ("recv", f"P{j}")] if i < j else [("recv", f"P{j}"), ("ssend", f"P{j}")]
        progs[f"P{i}"] = p
    return secuencial(progs)


# ------------------------------------------------------------------ Tema 4
def revisa_fp(tareas, prios, trace, horizonte):
    """Regla del desplazamiento: en cada instante ejecuta el trabajo pendiente más prioritario."""
    n = len(tareas)
    hecho = [0] * n
    resp = [0] * n
    for t in range(horizonte):
        dem = [(t // T + 1) * C for C, T, *_ in tareas]
        pend = [i for i in range(n) if hecho[i] < dem[i]]
        x = trace[t]
        if not pend:
            assert x is None, t
            continue
        esperado = min(pend, key=lambda i: (prios[i], i))
        assert x == f"τ{esperado + 1}", (t, x, esperado)
        hecho[esperado] += 1
        C, T = tareas[esperado][:2]
        if hecho[esperado] % C == 0:
            k = hecho[esperado] // C - 1
            resp[esperado] = max(resp[esperado], t + 1 - k * T)
    return resp


def revisa_servidor(tareas, reqs, kind, Cs, Ts, encima, trace):
    """Reconstruye el presupuesto solo a partir de la traza y comprueba quién debía ejecutar.
    `encima` = nº de periódicas más prioritarias que el servidor."""
    n, H = len(tareas), len(trace)
    hecho, dado, gastos = [0] * n, 0, []
    total = sum(c for _, _, c in reqs)
    fin = {}
    c_s = Cs
    for t in range(H):
        if kind in ("polling", "deferred") and t % Ts == 0:
            c_s = Cs
        if kind == "sporadic":
            c_s = Cs - sum(1 for g in gastos if g > t - Ts)
        pend = [i for i in range(n) if hecho[i] < (t // tareas[i][1] + 1) * tareas[i][0]]
        # petición FIFO en curso
        ac, cur = 0, None
        for nom, ta, c in reqs:
            ac += c
            if dado < ac:
                cur = (nom, ta, ac) if ta <= t else None
                break
        alta = [i for i in pend if i < encima]
        if alta:
            esp = f"τ{min(alta) + 1}"
        elif cur and c_s > 0 and kind != "background":
            esp = "S:" + cur[0]
        else:
            if kind == "polling" and not cur:
                c_s = 0
            esp = f"τ{min(pend) + 1}" if pend else (cur[0] if cur and kind == "background" else None)
        assert trace[t] == esp, (kind, t, trace[t], esp)
        if esp and esp.startswith("τ"):
            hecho[int(esp[1:]) - 1] += 1
        elif esp:
            dado += 1
            c_s -= 1
            gastos.append(t)
            if dado == cur[2]:
                fin[cur[0]] = t + 1
    assert dado == total
    return [fin[nom] - ta for nom, ta, _ in reqs]


def edf_por_demanda(tareas):
    """Criterio de la demanda (h(t) <= t): decide EDF sin simular nada."""
    H = S.lcm(*[T for _, T, *_ in tareas])
    for t in range(1, H + 1):
        h = sum(max(0, (t - (tk[2] if len(tk) > 2 else tk[1])) // tk[1] + 1) * tk[0] for tk in tareas)
        if h > t:
            return False, t
    return sum(C / T for C, T, *_ in tareas) <= 1, None


def marcos(tareas, TS, estricto):
    """¿Hay plan sin fragmentar? estricto: el trabajo va en un marco que empieza ya activado.
    Si no: basta con que, dentro de su marco, empiece después de activarse (con huecos si hace falta)."""
    H = S.lcm(*[T for _, T, _ in tareas])
    F = H // TS
    jobs = sorted(((k * T, k * T + D, C, f"τ{i + 1}.{k + 1}") for i, (C, T, D) in enumerate(tareas) for k in range(H // T)),
                  key=lambda j: (j[1], j[0]))

    def cabe(f, asign):
        ini, fin = f * TS, (f + 1) * TS
        if estricto:
            return sum(j[2] for j in asign) <= TS
        for orden in permutations(asign):
            t = ini
            for r, d, c, _ in orden:
                t = max(t, r) + c
                if t > min(d, fin):
                    break
            else:
                return True
        return not asign

    plan = [[] for _ in range(F)]

    def bt(i):
        if i == len(jobs):
            return True
        r, d, c, _ = jobs[i]
        for f in range(F):
            a, b = f * TS, (f + 1) * TS
            if (a >= r and b <= d) if estricto else (max(a, r) + c <= min(b, d)):
                plan[f].append(jobs[i])
                if cabe(f, plan[f]) and bt(i + 1):
                    return True
                plan[f].pop()
        return False

    return [[j[3] for j in p] for p in plan] if bt(0) else None


def main():
    print("== Tema 3: exploración exhaustiva ==")
    for f in (False, True):
        n, m = p64(f)
        print(f"64 {'con FIN' if f else 'básico '}: {n} estados, interbloqueos {len(m)}")
        assert not m
    n, m = p65({0, 1, 2}); print(f"65 tres productores: {n} estados, interbloqueos {len(m)}"); assert not m
    n, m = p65({0}); print(f"65 solo P0: {n} estados, se detiene con búfer {[x['B'] for x in m]}"); assert m
    for B in (1, 2, 3):
        n, m = p66(B); print(f"66 B={B}: {n} estados, interbloqueos {len(m)}"); assert not m
    for M in (1, 2, 3):
        n, m = p67(M); print(f"67 M={M}: {n} estados, interbloqueos {len(m)}"); assert not m
    for N in range(2, 7):
        (_, a), _ = p68(N, "todos"); (_, b), ok = p68(N, "uno"); (_, c), ok2 = p68(N, "paridad")
        _, mal = p68(N, "uno", rondas=N)
        print(f"68 N={N}: todos envían -> bloqueo {bool(a)}; P0 recibe antes -> bloqueo {bool(b)}, suma ok {ok}; paridad -> bloqueo {bool(c)}, suma ok {ok2}; con N rondas suma ok {mal}")
        assert a and not b and ok and not c and ok2 and not mal
    (n, m), mx = p70(3, 5); print(f"70 (a escala, prohibido 3): {n} estados, máximo {mx}, interbloqueos {len(m)}"); assert mx == 2 and not m
    print("71 acepta exactamente las secuencias legales:", p71()); assert p71()
    for N in (2, 3, 4):
        a, b, c = p74(N, "todos_primero")[1], p74(N, "parejas")[1], p74(N, "async")[1]
        print(f"74 N={N}: s_send primero -> bloqueo {bool(a)}; parejas -> bloqueo {bool(b)}; send -> bloqueo {bool(c)}")
        assert a and not b and not c

    print("\n== Tema 4: revisión de trazas y criterios aparte ==")
    for nom, ts, pr in [("84", [(9, 30), (10, 40), (10, 50)], None), ("85", [(10, 40), (20, 60), (20, 80)], None),
                        ("86", [(20, 60), (20, 80), (20, 120)], None), ("87", [(1, 5), (1, 10), (2, 20), (10, 20), (7, 100)], None),
                        ("89", [(1, 3, 2), (3, 6, 5), (2, 13, 13)], None), ("83", [(3, 10), (2, 10), (4, 20), (5, 40)], None),
                        ("4.40", [(10, 30), (10, 40), (10, 50)], None)]:
        H = S.lcm(*[t[1] for t in ts])
        r = S.simulate(S.periodic_jobs(ts, H), H)
        resp = revisa_fp(ts, list(range(1, len(ts) + 1)), r["trace"], H)
        rt = [x["R"] for x in S.rta([(t[0], t[1], t[2] if len(t) > 2 else t[1]) for t in ts])]
        print(f"{nom}: traza correcta en [0,{H}); R máximos {resp}; recurrencia {rt}")
        assert resp == rt
    for nom, ts in [("87", [(1, 5), (1, 10), (2, 20), (10, 20), (7, 100)]), ("90", [(1, 4), (2, 6), (3, 8)]),
                    ("91", [(2, 6, 5), (2, 8, 4), (4, 12, 8)]), ("4.44", [(2, 5), (4, 7)])]:
        H = S.lcm(*[t[1] for t in ts])
        r = S.simulate(S.periodic_jobs(ts, H), H, policy="edf")
        ok, t = edf_por_demanda(ts)
        print(f"{nom} EDF: criterio de demanda {ok}; incumplimientos en la simulación {len(r['misses'])}")
        assert ok == (not r["misses"])
    t99, r100 = [(1, 5), (2, 8)], [("J1", 2, 2), ("J2", 7, 2), ("J3", 17, 1)]
    casos = [("100", t99, r100, "background", 0, 6, 2, 24), ("101", t99, r100, "polling", 1, 6, 1, 24),
             ("103", t99, r100, "deferred", 1, 6, 1, 24), ("105", t99, r100, "sporadic", 1, 6, 1, 24),
             ("104", [(1, 5), (2, 10)], [("J1", 3, 1), ("J2", 4, 1), ("J3", 9, 1), ("J4", 10, 1), ("J5", 15, 1)], "deferred", 1, 4, 0, 20),
             ("106", [(1, 4), (2, 6)], [("J1", 2, 2), ("J2", 5, 1), ("J3", 10, 2)], "sporadic", 2, 6, 1, 24)]
    for nom, ts, rq, kind, cs, tsv, enc, hz in casos:
        r = S.simulate(S.periodic_jobs(ts, hz + 12), hz, aperiodic=[S.Job(a, b, c, None) for a, b, c in rq], stop_when_done=True,
                       server=dict(kind=kind, Cs=cs, Ts=tsv, prio=enc + 0.5 if kind != "background" else 999))
        print(f"{nom} {kind}: traza correcta; respuestas {revisa_servidor(ts, rq, kind, cs, tsv, enc, r['trace'])}; plazos periódicos incumplidos {len(r['misses'])}")
        assert not r["misses"]
    print("ejecutivo cíclico (estricto = marco que empieza con la tarea ya activada):")
    for nom, ts, cand in [("81", [(10, 40, 40), (18, 50, 50), (10, 200, 200), (20, 200, 200)], (20, 25, 40)),
                          ("82", [(2, 6, 6), (2, 8, 8), (3, 12, 12)], (3, 4, 6)),
                          ("83", [(3, 10, 10), (2, 10, 10), (4, 20, 20), (5, 40, 40)], (5, 8, 10))]:
        for c in cand:
            e, l = marcos(ts, c, True), marcos(ts, c, False)
            print(f"  {nom} TS={c}: estricto {'sí' if e else 'no'}; con activación dentro del marco {'sí ' + str(l) if l else 'no'}")


if __name__ == "__main__":
    main()
