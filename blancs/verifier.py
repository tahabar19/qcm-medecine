#!/usr/bin/env python3
"""Refait les calculs de contrôle (lignes « V: ») des fichiers de questions.
  V: 2*633e-9*2/1e-4 ~ 0.0253    à 2 % près
  V: 3/16*320 = 60               exact
Intégrales : integ(lambda x: …, a, b) ; limites : lim(lambda x: …, x0) ; dérivées : der(lambda x: …, x0)."""
import cmath, glob, math, os, re, sys
ICI = os.path.dirname(os.path.abspath(__file__))
INF = float("inf")


def integ(f, a, b, n=4000):
    h = (b - a) / n
    return h / 3 * (f(a) + f(b) + 4 * sum(f(a + (2 * i + 1) * h) for i in range(n // 2)) + 2 * sum(f(a + 2 * i * h) for i in range(1, n // 2)))


def der(f, x, h=1e-5): return (f(x + h) - f(x - h)) / (2 * h)


def lim(f, x0, cote=0):
    """Limite numérique ; cote = +1 ou -1 pour une limite à droite ou à gauche."""
    if x0 in (INF, -INF): return f(math.copysign(1e6, x0))
    e = 1e-5
    return f(x0 + e) if cote > 0 else f(x0 - e) if cote < 0 else (f(x0 + e) + f(x0 - e)) / 2


ENV = {**{k: getattr(math, k) for k in dir(math) if not k.startswith("_")}, "ln": math.log, "log10": math.log10, "integ": integ, "der": der, "lim": lim, "INF": INF, "cexp": cmath.exp, "csqrt": cmath.sqrt,
       "abs": abs, "sum": sum, "range": range, "round": round, "C": math.comb, "max": max, "min": min, "complex": complex, "all": all, "any": any}
total = faux = 0
for f in sorted(glob.glob(os.path.join(ICI, (sys.argv[1] if len(sys.argv) > 1 else "") + "*.txt"))):
    q = 0
    for l in open(f, encoding="utf-8"):
        if l.startswith("T:"): q += 1
        if not l.startswith("V:"): continue
        total += 1
        m = re.match(r"V:\s*(.+?)\s+(~|=)\s+(\S.*?)\s*$", l)
        try:
            a, op, b = m.groups(); a, b = eval(a, ENV), eval(b, ENV)
            tol = .02 if op == "~" else 1e-6
            ok = abs(a - b) <= tol * max(abs(b), 1e-300) or (abs(b) < 1e-12 and abs(a) < 1e-4)
        except Exception as e: ok, a, b = False, repr(e), "?"
        if not ok: faux += 1; print(f"FAUX {os.path.basename(f)} Q{q} : {l.strip()}   → {a}")
print(f"{total} calculs refaits, {faux} faux")
