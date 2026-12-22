"""Figures des questions, dessinées en SVG (aucune dépendance).

Chaque figure est une fonction décorée par @figure("nom") ; on l'appelle dans un test avec « F: nom ».
Aperçu de toutes les figures : python3 blancs/figures.py > /tmp/figures.html
"""
import html, math, re

N, G, B, R, V, O, VI = "#1d2433", "#98a2b3", "#1f5fbf", "#c0392b", "#157a4f", "#b7791f", "#8e44ad"
FIGURES = {}
HALO = ' paint-order="stroke" stroke="#fff" stroke-width="4" stroke-linejoin="round"'   # fond blanc derrière les nombres des axes


def figure(nom):
    def deco(f):
        FIGURES[nom] = f
        return f
    return deco


def n1(v): return f"{v:.1f}".rstrip("0").rstrip(".")


class Fig:
    def __init__(s, w, h, titre): s.w, s.h, s.titre, s.o = w, h, titre, []
    def _d(s, d): return f' stroke-dasharray="{d}"' if d else ""
    def ligne(s, x1, y1, x2, y2, c=N, e=1.6, d=None): s.o.append(f'<line x1="{n1(x1)}" y1="{n1(y1)}" x2="{n1(x2)}" y2="{n1(y2)}" stroke="{c}" stroke-width="{e}"{s._d(d)}/>'); return s
    def fleche(s, x1, y1, x2, y2, c=N, e=1.6, d=None, t=8):
        a = math.atan2(y2 - y1, x2 - x1)
        s.ligne(x1, y1, x2 - math.cos(a) * t * .7, y2 - math.sin(a) * t * .7, c, e, d)
        return s.poly([(x2, y2), (x2 - t * math.cos(a - .42), y2 - t * math.sin(a - .42)), (x2 - t * math.cos(a + .42), y2 - t * math.sin(a + .42))], c)
    def double(s, x1, y1, x2, y2, c=N, e=1.3, t=7): mx, my = (x1 + x2) / 2, (y1 + y2) / 2; return s.fleche(mx, my, x1, y1, c, e, t=t).fleche(mx, my, x2, y2, c, e, t=t)
    def courbe(s, pts, c=B, e=2.3, d=None): s.o.append(f'<polyline fill="none" stroke="{c}" stroke-width="{e}" stroke-linejoin="round"{s._d(d)} points="{" ".join(n1(x) + "," + n1(y) for x, y in pts)}"/>'); return s
    def poly(s, pts, f, c="none", e=1): s.o.append(f'<polygon fill="{f}" stroke="{c}" stroke-width="{e}" points="{" ".join(n1(x) + "," + n1(y) for x, y in pts)}"/>'); return s
    def cercle(s, x, y, r, c=N, f="none", e=1.6, d=None): s.o.append(f'<circle cx="{n1(x)}" cy="{n1(y)}" r="{n1(r)}" fill="{f}" stroke="{c}" stroke-width="{e}"{s._d(d)}/>'); return s
    def ellipse(s, x, y, rx, ry, c=N, f="none", e=1.6, d=None): s.o.append(f'<ellipse cx="{n1(x)}" cy="{n1(y)}" rx="{n1(rx)}" ry="{n1(ry)}" fill="{f}" stroke="{c}" stroke-width="{e}"{s._d(d)}/>'); return s
    def rect(s, x, y, w, h, c=N, f="none", e=1.6, r=0, d=None): s.o.append(f'<rect x="{n1(x)}" y="{n1(y)}" width="{n1(w)}" height="{n1(h)}" rx="{r}" fill="{f}" stroke="{c}" stroke-width="{e}"{s._d(d)}/>'); return s
    def chemin(s, d, c=N, f="none", e=1.6, p=None, bout="round"): s.o.append(f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{e}" stroke-linecap="{bout}"{s._d(p)}/>'); return s
    def texte(s, x, y, t, a="middle", n=13, c=N, g=False, halo=False):
        """« u_C » ou « x_{max} » met en indice, « 10^{-3} » en exposant."""
        bouts = re.split(r"([_^](?:\{[^}]*\}|.))", str(t)); r = ""
        for b in bouts:
            if b[:1] in "_^" and len(b) > 1:
                i = b[1:].strip("{}"); dy = 4 if b[0] == "_" else -5
                r += f'<tspan dy="{dy}" font-size="{n - 3}">{html.escape(i)}</tspan><tspan dy="{-dy}">\u200b</tspan>'
            else: r += html.escape(b)
        s.o.append(f'<text x="{n1(x)}" y="{n1(y)}" text-anchor="{a}" font-size="{n}" fill="{c}"{" font-weight=" + chr(34) + "700" + chr(34) if g else ""}{HALO if halo else ""}>{r}</text>'); return s
    def repere(s, x, y, w, h, tx="", ty="", c=N):
        """Axes : origine (x, y), longueurs w (vers la droite) et h (vers le haut)."""
        s.fleche(x, y, x + w, y, c, 1.4).fleche(x, y, x, y - h, c, 1.4)
        if tx: s.texte(x + w, y + 32, tx, "end", 12)
        if ty: s.texte(x + 8, y - h + 9, ty, "start", 12)
        return s
    def grad(s, x, y, t, axe="x", c=N, pointille=None):
        if axe == "x": s.ligne(x, y - 3, x, y + 3, c, 1.2).texte(x, y + 17, t, n=12, halo=True)
        else: s.ligne(x - 3, y, x + 3, y, c, 1.2).texte(x - 7, y + 4, t, "end", 12, halo=True)
        return s
    def num(s, x, y, t, c=N): s.cercle(x, y, 10.5, c, "#fff", 1.3); return s.texte(x, y + 4.5, t, n=12.5, c=c, g=True)
    def svg(s): return f'<svg viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{html.escape(s.titre, quote=True)}" font-family="system-ui,-apple-system,Segoe UI,Roboto,sans-serif">{"".join(sorted(s.o, key=lambda x: x.startswith("<text")))}</svg>'   # textes au-dessus des traits


def trace(f, a, b, n=120): return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


# ------------------------------------------------------------------ SVT : noyau, mitose, ADN
def acetabulaire(g, x, chapeau, haut, c, coupe=None):
    g.chemin(f"M{x-13} 196 q6 -14 13 -6 q7 -8 13 6 z", c, c, 1.2)
    g.cercle(x, 193, 4, "#fff", N, 1)
    g.ligne(x, 188, x, haut, c, 5)
    if chapeau == "entier": g.ellipse(x, haut, 27, 9, c, "#fff", 2.4); [g.ligne(x, haut, x + 26 * math.cos(a), haut + 8.4 * math.sin(a), c, 1) for a in [i * math.pi / 5 for i in range(10)]]
    if chapeau == "decoupe":
        for a in [i * math.pi / 4 for i in range(8)]: g.ellipse(x + 17 * math.cos(a), haut + 7 * math.sin(a), 8.5, 4.2, c, "#fff", 2)


@figure("acetabulaires")
def f_():
    g = Fig(500, 232, "Greffe entre deux acétabulaires")
    acetabulaire(g, 65, "entier", 70, V); g.texte(65, 218, "espèce 1", n=12.5).texte(65, 40, "chapeau entier", n=12)
    acetabulaire(g, 185, "decoupe", 70, O); g.texte(185, 218, "espèce 2", n=12.5).texte(185, 40, "chapeau découpé", n=12)
    g.fleche(238, 130, 280, 130)
    x = 330
    g.chemin(f"M{x-13} 196 q6 -14 13 -6 q7 -8 13 6 z", V, V, 1.2).cercle(x, 193, 4, "#fff", N, 1).ligne(x, 188, x, 160, V, 5).ligne(x, 158, x, 80, O, 5)
    g.ligne(x - 12, 159, x + 12, 159, N, 1.2, "3 2")
    g.texte(x + 18, 192, "pied de l'espèce 1", "start", 11.5).texte(x + 18, 122, "tige de", "start", 11.5).texte(x + 18, 137, "l'espèce 2", "start", 11.5).texte(x, 66, "chapeau ?", n=13, g=True)
    g.texte(x + 18, 206, "(avec son noyau)", "start", 11.5)
    return g.svg()


def chromo(g, x, y, c, l=26, double=True, angle=0, e=5):
    """Chromosome vertical ; double = deux chromatides."""
    ca, sa = math.cos(angle), math.sin(angle)
    def r(dx, dy): return n1(x + dx * ca - dy * sa) + " " + n1(y + dx * sa + dy * ca)
    h = l / 2
    if double:
        for s in (-1, 1): g.chemin(f"M{r(s*6, -h)} Q{r(s*1.2, 0)} {r(s*6, h)}", c, "none", e)
        g.cercle(x, y, 2.6, N, N, .5)
    else:
        g.chemin(f"M{r(0, -h)} L{r(0, h)}", c, "none", e); g.cercle(x, y, 2.2, N, N, .5)


def vchromo(g, x, y, c, sens, l=20, e=5, w=8):
    """Chromatide en V, tirée vers le pôle (sens = -1 vers le haut, +1 vers le bas)."""
    g.chemin(f"M{n1(x-w)} {n1(y - sens*l*.55)} L{n1(x)} {n1(y + sens*l*.35)} L{n1(x+w)} {n1(y - sens*l*.55)}", c, "none", e); g.cercle(x, y + sens * l * .35, 2.2, N, N, .5)


def fuseau(g, x, y, r):
    for dx in (-26, -9, 9, 26): g.chemin(f"M{x} {y-r} Q{x+dx*1.5} {y} {x} {y+r}", G, "none", .9)


@figure("mitose-4-cellules")
def f_():
    g = Fig(500, 170, "Quatre cellules animales (2n = 4) à des stades différents de la mitose"); y = 78
    # 1 : anaphase
    x = 65; g.ellipse(x, y, 50, 62); fuseau(g, x, y, 54)
    for dx, c in ((-32, B), (-11, R), (11, B), (32, R)): vchromo(g, x + dx, y - 27 + abs(dx) * .12, c, -1, 17, 3.4, 5.5); vchromo(g, x + dx, y + 27 - abs(dx) * .12, c, 1, 17, 3.4, 5.5)
    # 2 : prophase
    x = 188; g.cercle(x, y, 55); g.cercle(x, y, 38, G, "none", 1.4, "4 4")
    for dx, dy, c, a in ((-15, -12, B, .6), (14, -14, R, -.5), (-12, 15, R, -.9), (15, 13, B, .3)): chromo(g, x + dx, y + dy, c, 20, True, a, 4)
    # 3 : télophase
    x = 312
    g.chemin(f"M{x-10} {y} C{x-52} {y-8} {x-48} {y-62} {x} {y-62} C{x+48} {y-62} {x+52} {y-8} {x+10} {y} C{x+52} {y+8} {x+48} {y+62} {x} {y+62} C{x-48} {y+62} {x-52} {y+8} {x-10} {y} z", N, "none", 1.6)
    for s in (-1, 1):
        g.cercle(x, y + s * 34, 19, G, "none", 1.4)
        for dx, dy, c in ((-8, -5, B), (6, -7, R), (-5, 7, R), (8, 6, B)): g.chemin(f"M{x+dx-4} {y+s*34+dy} q4 -5 8 1", c, "none", 3)
    # 4 : métaphase
    x = 435; g.ellipse(x, y, 54, 62); fuseau(g, x, y, 56)
    for dx, c in ((-34, B), (-12, R), (12, B), (34, R)): chromo(g, x + dx * .9, y, c, 20, True, 0, 4)
    for i, x in enumerate((65, 188, 312, 435), 1): g.num(x, 156, i)
    return g.svg()


@figure("adn-cellule-mitose")
def f_():
    g = Fig(480, 222, "Quantité d'ADN par cellule en fonction du temps"); x0, y0 = 60, 180
    g.repere(x0, y0, 400, 160, "temps (h)", "quantité d'ADN par cellule (u.a.)")
    X = lambda t: x0 + t * 15.5; Y = lambda q: y0 - q * 52
    g.courbe([(X(0), Y(1)), (X(9), Y(1)), (X(16), Y(2)), (X(20), Y(2)), (X(20.7), Y(2)), (X(20.7), Y(1)), (X(24.5), Y(1))])
    g.grad(x0, Y(1), "q", "y").grad(x0, Y(2), "2q", "y"); g.ligne(x0, Y(2), X(16), Y(2), G, 1, "3 3")
    for t in (0, 9, 16, 21): g.grad(X(t if t != 21 else 20.7), y0, t)
    for t, l in ((4.5, "a"), (11.8, "b"), (18, "c")): g.texte(X(t), Y(1) - 8 if l == "a" else Y(1.62) if l == "b" else Y(2) - 8, l, g=True, n=15, c=R)
    g.texte(X(22.9), Y(1) - 8, "d", g=True, n=15, c=R)
    return g.svg()


@figure("adn-meiose")
def f_():
    g = Fig(480, 235, "Quantité d'ADN par noyau au cours du temps"); x0, y0 = 60, 195
    g.repere(x0, y0, 400, 178, "temps", "quantité d'ADN par noyau")
    X = lambda t: x0 + t * 38; Y = lambda q: y0 - q * 36
    g.courbe([(X(0), Y(2)), (X(1.6), Y(2)), (X(2.8), Y(4)), (X(4.4), Y(4)), (X(4.4), Y(2)), (X(6), Y(2)), (X(6), Y(1)), (X(7.8), Y(1)), (X(7.8), Y(2)), (X(9.4), Y(2))])
    for q, t in ((1, "q"), (2, "2q"), (4, "4q")): g.grad(x0, Y(q), t, "y"); g.ligne(x0, Y(q), x0 + 360, Y(q), "#e3e6ec", 1)
    g.courbe([(X(0), Y(2)), (X(1.6), Y(2)), (X(2.8), Y(4)), (X(4.4), Y(4)), (X(4.4), Y(2)), (X(6), Y(2)), (X(6), Y(1)), (X(7.8), Y(1)), (X(7.8), Y(2)), (X(9.4), Y(2))])
    for t, q, n in ((2.05, 3.35, 1), (4.75, 3.2, 2), (6.35, 1.6, 3), (7.45, 1.6, 4)): g.num(X(t) + (0 if n in (2, 3) else -6), Y(q), n, R)
    return g.svg()


@figure("adn-schema")
def f_():
    g = Fig(420, 250, "Portion de molécule d'ADN"); x1, x2 = 130, 290
    paires = [("A", "T", 2), ("G", "C", 3), ("T", "A", 2)]
    for i, (a, b, n) in enumerate(paires):
        y = 55 + i * 66
        for x, s, l in ((x1, 1, a), (x2, -1, b)):
            g.poly([(x - 13 * s, y - 4), (x, y - 14), (x + 13 * s, y - 4), (x + 8 * s, y + 11), (x - 8 * s, y + 11)], "#fdf3e1", O, 1.5)
            g.rect(x + 13 if s == 1 else x - 45, y - 11, 32, 22, B if l in "AT" else V, "#eef4fd" if l in "AT" else "#e5f4ec", 1.5, 3).texte(x + 29 * s, y + 5, l, g=True)
        for k in range(n): yy = y + (k - (n - 1) / 2) * 7; g.ligne(x1 + 48, yy, x2 - 48, yy, R, 1.6, "4 4")
        if i < 2:
            for x, s in ((x1, 1), (x2, -1)):
                g.ligne(x - 9 * s, y + 11, x - 14 * s, y + 24, N, 1.3); g.cercle(x - 15 * s, y + 33, 9, R, "#fbeaea", 1.5).texte(x - 15 * s, y + 37, "P", n=11, c=R, g=True); g.ligne(x - 14 * s, y + 42, x - 10 * s, y + 58, N, 1.3)
    g.ligne(50, 88, 104, 88, N, 1).num(40, 88, 1).ligne(50, 121, 114, 121, N, 1).num(40, 121, 2).ligne(262, 212, 262, 199, N, 1).num(262, 223, 3).ligne(205, 212, 205, 195, N, 1).num(205, 223, 4)
    g.texte(x1 - 4, 24, "brin 1", n=12, c=G).texte(x2 + 4, 24, "brin 2", n=12, c=G)
    return g.svg()


@figure("meselson")
def f_():
    g = Fig(480, 215, "Position des bandes d'ADN dans les tubes de centrifugation")
    def tube(x, bandes, t1, t2=""):
        g.chemin(f"M{x-20} 30 V135 A20 20 0 0 0 {x+20} 135 V30", N, "#fafbfd", 1.6)
        for y, e in bandes: g.rect(x - 19, y - e / 2, 38, e, "none", B, 0)
        g.texte(x, 176, t1, n=12).texte(x, 191, t2, n=12)
    tube(55, [(125, 9)], "ADN ^{15}N", "(témoin lourd)"); tube(160, [(65, 9)], "ADN ^{14}N", "(témoin léger)")
    tube(285, [(95, 9)], "après 1", "génération"); tube(395, [(95, 6), (65, 6)], "après 2", "générations")
    g.ligne(222, 25, 222, 195, G, 1, "4 4")
    for y, t in ((65, "léger"), (95, "hybride"), (125, "lourd")): g.texte(472, y + 4, t, "end", 11, G)
    return g.svg()


# ------------------------------------------------------------------ SVT : énergie et muscle
@figure("mitochondrie")
def f_():
    g = Fig(440, 215, "Schéma d'une mitochondrie"); cx, cy = 210, 100
    g.ellipse(cx, cy, 150, 72, N, "#fdf3e1", 2.2)
    d = f"M{cx-136} {cy} C{cx-136} {cy-46} {cx-90} {cy-60} {cx-74} {cy-61} "
    xs = [-74, -38, -2, 34, 70]
    for i, x in enumerate(xs): d += f"L{cx+x} {cy-61} L{cx+x} {cy+14} Q{cx+x+7} {cy+24} {cx+x+14} {cy+14} L{cx+x+14} {cy-61} "
    d += f"C{cx+120} {cy-54} {cx+136} {cy-30} {cx+136} {cy} C{cx+136} {cy+34} {cx+90} {cy+59} {cx} {cy+60} C{cx-90} {cy+59} {cx-136} {cy+34} {cx-136} {cy} z"
    g.chemin(d, R, "#eaf2fd", 1.9)
    for lx, ly, tx, ty, n in ((cx - 118, cy - 45, 45, 28, 1), (cx + 142, cy + 8, 405, 60, 2), (cx + 48, cy - 10, 405, 150, 3), (cx - 40, cy + 45, 60, 190, 4)):
        g.ligne(lx, ly, tx, ty, N, 1); g.cercle(lx, ly, 2.2, N, N); g.num(tx, ty, n)
    return g.svg()


@figure("o2-mitochondries")
def f_():
    g = Fig(480, 228, "Concentration en dioxygène dans une suspension de mitochondries"); x0, y0 = 60, 185
    g.repere(x0, y0, 400, 165, "temps (min)", "[O_2] (u.a.)")
    X = lambda t: x0 + t * 45; Y = lambda q: y0 - q * 1.35
    g.courbe([(X(0), Y(95)), (X(2), Y(93)), (X(4), Y(91)), (X(6), Y(38)), (X(8), Y(37))])
    for t in range(0, 9, 2): g.grad(X(t), y0, t)
    for q in (0, 50, 100): g.grad(x0, Y(q), q, "y")
    for t, q, l, dy in ((2, 93, "glucose", 30), (4, 91, "pyruvate + ADP + Pi", 58), (6, 38, "cyanure", -34)):
        yy = Y(q) + dy
        g.fleche(X(t), yy, X(t), Y(q) + (6 if dy > 0 else -6), R, 1.4).texte(X(t) + (6 if t == 4 else 0), yy + (14 if dy > 0 else -6), l, "end" if t == 4 else "middle", 12, R)
    return g.svg()


def dents(g, x, y, h, c): g.chemin(f"M{x} {y} " + " ".join(f"l{4 if i % 2 == 0 else -4} {h/10}" for i in range(10)), c, "none", 2)


@figure("sarcomere")
def f_():
    g = Fig(480, 235, "Schéma d'un sarcomère au repos"); z1, z2 = 90, 390; y0 = 50
    for x in (z1, z2): dents(g, x - 2, y0, 95, N)
    for i in range(5): g.ligne(150, y0 + 9 + i * 19, 330, y0 + 9 + i * 19, R, 6)
    for i in range(4):
        y = y0 + 18.5 + i * 19
        g.ligne(z1 + 2, y, 205, y, B, 2.4).ligne(275, y, z2, y, B, 2.4)
    for x in (z1, z2):
        s = -1 if x == z1 else 1
        for i in range(4): g.ligne(x + 2 * s, y0 + 18.5 + i * 19, x + 45 * s, y0 + 18.5 + i * 19, B, 2.4)
    for i in range(5): g.ligne(z1 - 45, y0 + 9 + i * 19, z1 - 60, y0 + 9 + i * 19, R, 6).ligne(z2 + 45, y0 + 9 + i * 19, z2 + 60, y0 + 9 + i * 19, R, 6)
    def acc(a, b, y, n):
        g.double(a, y, b, y); g.ligne(a, y - 6, a, y + 6, N, 1).ligne(b, y - 6, b, y + 6, N, 1); g.num((a + b) / 2, y + (17 if y > 120 else -15), n)
    acc(150, 330, 162, 2); acc(205, 275, 34, 3); acc(330, 435, 162, 4)
    g.ligne(z1, y0 - 2, z1, 26, N, 1).num(z1, 17, 1)
    g.ligne(200, 214, 220, 214, R, 6).texte(228, 218, "filaments épais", "start", 12).ligne(330, 214, 350, 214, B, 2.4).texte(358, 218, "filaments fins", "start", 12)
    return g.svg()


def bosse(t, a, b, c, h):
    """Secousse : départ a, sommet b, fin c."""
    if t <= a or t >= c: return 0
    if t < b: return h * math.sin((t - a) / (b - a) * math.pi / 2) ** 1.6
    return h * math.cos((t - b) / (c - b) * math.pi / 2) ** 1.5


@figure("secousse")
def f_():
    g = Fig(480, 222, "Myogramme d'une secousse musculaire"); x0, y0 = 50, 165
    g.repere(x0, y0, 410, 145, "temps (ms)", "tension (u.a.)"); X = lambda t: x0 + 25 + t * 2.7
    g.courbe([(x0, y0)] + [(X(t), y0 - bosse(t, 10, 50, 120, 105)) for t in range(0, 126, 2)] + [(X(132), y0)])
    g.fleche(X(0), y0 + 44, X(0), y0 + 24, R).texte(X(0) + 8, y0 + 42, "stimulation", "start", 12, R)
    for t in (0, 10, 50, 120): g.grad(X(t), y0, t)
    g.ligne(X(50), y0, X(50), y0 - 105, G, 1, "3 3")
    return g.svg()


@figure("myogrammes")
def f_():
    g = Fig(500, 200, "Trois enregistrements du même muscle selon la fréquence des stimulations"); y0 = 140
    def cadre(x, n, pts, stims):
        g.ligne(x, y0, x + 140, y0, G, 1); g.courbe(pts, B, 2.2)
        for s in stims: g.ligne(s, y0 + 8, s, y0 + 17, R, 1.6)
        g.num(x + 70, y0 + 42, n)
    x = 15; cadre(x, 1, [(x, y0)] + [(x + t, y0 - sum(bosse(t, a, a + 10, a + 34, 42) for a in (4, 50, 96))) for t in range(141)], [x + 2, x + 48, x + 94])
    x = 180
    pts = [(x, y0)]
    for t in range(141):
        base = 78 * (1 - math.exp(-t / 16)); pts.append((x + t, y0 - (base + 9 * math.sin(t / 14 * 2 * math.pi - 1) * min(1, t / 12) if t < 112 else max(0, 78 * math.cos((t - 112) / 28 * math.pi / 2)))))
    cadre(x, 2, pts, [x + 2 + 14 * i for i in range(8)])
    x = 345; pts = [(x, y0)] + [(x + t, y0 - (104 * (1 - math.exp(-t / 14)) if t < 112 else 104 * math.cos((t - 112) / 28 * math.pi / 2))) for t in range(141)]
    cadre(x, 3, pts, [x + 2 + 5.5 * i for i in range(20)])
    g.ligne(15, y0 + 12.5, 8, y0 + 12.5, "none", 0); g.texte(495, 16, "les traits rouges marquent les stimulations", "end", 11.5, R)
    return g.svg()


@figure("voies-energie")
def f_():
    g = Fig(480, 235, "Part de chaque voie dans la fourniture d'ATP selon la durée de l'effort"); x0, y0 = 60, 190
    g.repere(x0, y0, 405, 172, "durée de l'effort", "part de l'ATP fourni (%)"); W = 380
    X = lambda s: x0 + W * math.log10(1 + s) / math.log10(1 + 600); Y = lambda p: y0 - p * 1.45
    g.courbe([(X(s), Y(92 * math.exp(-(s / 14) ** 1.1))) for s in [i / 4 for i in range(0, 400)]], R)
    g.courbe([(X(s), Y(68 * math.exp(-((math.log(1 + s) - math.log(48)) ** 2) / 1.15))) for s in [i / 2 for i in range(0, 1200)]], O)
    g.courbe([(X(s), Y(96 / (1 + (115 / max(s, .01)) ** 1.9))) for s in [i for i in range(0, 600)]], V)
    for s, t in ((10, "10 s"), (60, "1 min"), (180, "3 min"), (600, "10 min")): g.grad(X(s), y0, t)
    for p in (0, 50, 100): g.grad(x0, Y(p), p, "y")
    g.num(X(1.2), Y(66), 1, R).num(X(45), Y(80), 2, O).num(X(330), Y(66), 3, V)
    return g.svg()


# ------------------------------------------------------------------ SVT : génie génétique
@figure("plasmide")
def f_():
    g = Fig(520, 235, "Carte d'un plasmide"); cx, cy, r = 240, 118, 78
    def arc(a1, a2, c, e):
        p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))); (x1, y1), (x2, y2) = p(a1), p(a2)
        g.chemin(f"M{n1(x1)} {n1(y1)} A{r} {r} 0 {1 if (a2-a1) % 360 > 180 else 0} 1 {n1(x2)} {n1(y2)}", c, "none", e, bout="butt")
    g.cercle(cx, cy, r, N, "none", 3); arc(195, 265, R, 11); arc(-60, 20, B, 11); arc(75, 110, V, 11)
    g.texte(cx - 86, cy - 58, "gène amp^R", "end", 12.5, R, True).texte(cx - 86, cy - 43, "(résistance à l'ampicilline)", "end", 11, R)
    g.texte(cx + 82, cy - 62, "gène tet^R", "start", 12.5, B, True).texte(cx + 82, cy - 47, "(résistance à la tétracycline)", "start", 11, B)
    g.texte(cx - 6, cy + 102, "origine de réplication", n=12, c=V, g=True)
    a = math.radians(-20); x, y = cx + r * math.cos(a), cy + r * math.sin(a)
    g.fleche(x + 46, y + 14, x + 8, y + 1, N, 1.5).texte(x + 50, y + 20, "site de coupure de", "start", 12).texte(x + 50, y + 35, "l'enzyme de restriction", "start", 12)
    return g.svg()


@figure("electrophorese")
def f_():
    g = Fig(420, 235, "Électrophorèse de fragments d'ADN"); xs = [105, 175, 245, 315]; Y = lambda kb: 40 + (math.log(10) - math.log(kb)) / math.log(10) * 150
    g.rect(70, 25, 285, 180, N, "#f4f7fb", 1.5)
    for x, t in zip(xs, ("témoins", "père", "mère", "enfant")): g.texte(x, 18, t, n=12); g.rect(x - 20, 30, 40, 5, N, "#fff", 1)
    for kb in (8, 5, 3, 2): g.rect(xs[0] - 18, Y(kb) - 2.5, 36, 5, "none", N, 0); g.texte(62, Y(kb) + 4, f"{kb} kb", "end", 11.5)
    for x, l in ((xs[1], (5, 3)), (xs[2], (5, 3)), (xs[3], (5,))):
        for kb in l: g.rect(x - 18, Y(kb) - (3.5 if len(l) == 1 else 2.5), 36, 7 if len(l) == 1 else 5, "none", B, 0)
    g.texte(372, 45, "–", n=18, g=True).texte(372, 203, "+", n=18, g=True).fleche(372, 60, 372, 180, G)
    return g.svg()


# ------------------------------------------------------------------ SVT : arbres, caryotypes, méiose
def arbre(titre, w, h, gens, unions, notes=None):
    """gens : {id: (x, génération, sexe, atteint)} ; unions : [(père, mère, [enfants])]"""
    g = Fig(w, h, titre); Y = lambda k: 38 + (k - 1) * 72; r = 12
    for p, m, enf in unions:
        x1, x2, y = gens[p][0], gens[m][0], Y(gens[p][1]); xm = (x1 + x2) / 2
        g.ligne(min(x1, x2) + r, y, max(x1, x2) - r, y, N, 1.5)
        if enf:
            yb = Y(gens[enf[0]][1]) - 32; xe = [gens[e][0] for e in enf]
            g.ligne(xm, y, xm, yb, N, 1.5).ligne(min(xe + [xm]), yb, max(xe + [xm]), yb, N, 1.5)
            for x in xe: g.ligne(x, yb, x, yb + 32 - r, N, 1.5)
    for i, (x, k, s, a) in gens.items():
        f = N if a else "#fff"; y = Y(k)
        if s == "H": g.rect(x - r, y - r, 2 * r, 2 * r, N, f, 1.6)
        elif s == "F": g.cercle(x, y, r, N, f, 1.6)
        else: g.poly([(x, y - r - 2), (x + r + 2, y), (x, y + r + 2), (x - r - 2, y)], "#fff", N, 1.6)
        g.texte(x, y + r + 14, i.split("-")[1] if "-" in i else i, n=11.5, c="#667085")
        if s == "?": g.texte(x, y + 5, "?", g=True)
    rom = {1: "I", 2: "II", 3: "III", 4: "IV"}
    for k in sorted({v[1] for v in gens.values()}): g.texte(14, Y(k) + 5, rom[k], "start", 14, N, True)
    ly = h - 12
    g.rect(40, ly - 10, 11, 11, N, "#fff", 1.3).texte(56, ly, "homme", "start", 11.5).cercle(118, ly - 4.5, 5.8, N, "#fff", 1.3).texte(129, ly, "femme", "start", 11.5).rect(185, ly - 10, 11, 11, N, N, 1.3).cercle(205, ly - 4.5, 5.8, N, N, 1.3).texte(216, ly, "personnes atteintes", "start", 11.5)
    return g.svg()


@figure("arbre-1")   # autosomique récessive : parents sains, fille atteinte
def f_():
    return arbre("Arbre généalogique d'une famille touchée par une maladie héréditaire", 440, 270, {
        "I-1": (110, 1, "H", 0), "I-2": (190, 1, "F", 0), "I-3": (290, 1, "H", 0), "I-4": (370, 1, "F", 0),
        "II-1": (70, 2, "F", 1), "II-2": (130, 2, "H", 0), "II-3": (200, 2, "H", 0), "II-4": (290, 2, "F", 0), "II-5": (370, 2, "H", 1),
        "III-1": (190, 3, "H", 0), "III-2": (245, 3, "F", 1), "III-3": (300, 3, "?", 0)},
        [("I-1", "I-2", ["II-1", "II-2", "II-3"]), ("I-3", "I-4", ["II-4", "II-5"]), ("II-3", "II-4", ["III-1", "III-2", "III-3"])])


@figure("arbre-2")   # autosomique dominante : père atteint, fils et fille atteints, deux atteints donnent un enfant sain
def f_():
    return arbre("Arbre généalogique d'une famille touchée par une maladie héréditaire", 440, 270, {
        "I-1": (130, 1, "H", 1), "I-2": (210, 1, "F", 0),
        "II-1": (80, 2, "H", 1), "II-2": (140, 2, "F", 0), "II-3": (200, 2, "F", 1), "II-4": (280, 2, "H", 1),
        "III-1": (180, 3, "F", 0), "III-2": (240, 3, "H", 1), "III-3": (300, 3, "F", 1)},
        [("I-1", "I-2", ["II-1", "II-2", "II-3"]), ("II-4", "II-3", ["III-1", "III-2", "III-3"])])


@figure("arbre-3")   # récessive liée à X : seuls les garçons, transmise par des mères saines
def f_():
    return arbre("Arbre généalogique d'une famille touchée par l'hémophilie", 460, 342, {
        "I-1": (150, 1, "H", 1), "I-2": (230, 1, "F", 0),
        "II-1": (60, 2, "H", 0), "II-2": (130, 2, "F", 0), "II-3": (200, 2, "H", 0), "II-4": (270, 2, "F", 0), "II-5": (350, 2, "H", 0),
        "III-1": (70, 3, "H", 1), "III-2": (120, 3, "F", 0), "III-3": (280, 3, "H", 1), "III-4": (340, 3, "F", 0), "III-5": (420, 3, "H", 0),
        "IV-1": (380, 4, "?", 0)},
        [("I-1", "I-2", ["II-2", "II-3", "II-4"]), ("II-1", "II-2", ["III-1", "III-2"]), ("II-5", "II-4", ["III-3", "III-4"]), ("III-5", "III-4", ["IV-1"])])


@figure("arbre-4")   # dominante liée à X : le père atteint transmet à toutes ses filles et à aucun fils
def f_():
    return arbre("Arbre généalogique d'une famille touchée par une maladie héréditaire", 460, 270, {
        "I-1": (160, 1, "H", 1), "I-2": (240, 1, "F", 0),
        "II-1": (70, 2, "H", 0), "II-2": (130, 2, "F", 1), "II-3": (200, 2, "F", 1), "II-4": (260, 2, "H", 0), "II-5": (330, 2, "F", 1), "II-6": (410, 2, "H", 0),
        "III-1": (80, 3, "H", 1), "III-2": (130, 3, "F", 0), "III-3": (330, 3, "F", 1), "III-4": (380, 3, "H", 0), "III-5": (430, 3, "H", 1)},
        [("I-1", "I-2", ["II-2", "II-3", "II-4", "II-5"]), ("II-1", "II-2", ["III-1", "III-2"]), ("II-6", "II-5", ["III-3", "III-4", "III-5"])])


@figure("arbre-5")   # récessive liée à X : myopathie de Duchenne, la mère II-4 a un frère et un fils atteints
def f_():
    return arbre("Arbre généalogique d'une famille touchée par la myopathie de Duchenne", 460, 270, {
        "I-1": (140, 1, "H", 0), "I-2": (220, 1, "F", 0),
        "II-1": (70, 2, "F", 0), "II-2": (135, 2, "H", 0), "II-3": (200, 2, "H", 1), "II-4": (275, 2, "F", 0), "II-5": (365, 2, "H", 0),
        "III-1": (225, 3, "F", 0), "III-2": (285, 3, "H", 0), "III-3": (345, 3, "H", 1), "III-4": (405, 3, "?", 0)},
        [("I-1", "I-2", ["II-1", "II-2", "II-3", "II-4"]), ("II-5", "II-4", ["III-1", "III-2", "III-3", "III-4"])])


def caryotype(titre, extra=None, sexe="XY"):
    g = Fig(480, 262, titre); t = [46, 44, 38, 36, 35, 33, 31, 29, 28, 27, 27, 27, 22, 21, 20, 18, 17, 16, 13, 13, 10, 11]
    pos = [(1, 5), (6, 12), (13, 18), (19, 23)]; y = 8
    for a, b in pos:
        n = b - a + 1; pas = 460 / n
        for i in range(n):
            k = a + i; x = 10 + pas * (i + .5)
            if k <= 22:
                nb = 3 if extra == k else 2
                for j in range(nb): h = t[k - 1]; g.rect(x + (j - (nb - 1) / 2) * 11 - 3.6, y + 47 - h, 7.2, h, N, "#c9d6ea", 1.1, 3.5)
                g.texte(x, y + 60, k, n=11)
            else:
                for j, s in enumerate(sexe): h = 34 if s == "X" else 14; g.rect(x + (j - (len(sexe) - 1) / 2) * 13 - 3.6, y + 47 - h, 7.2, h, N, "#f5cfc9" if s == "X" else "#cfe8d9", 1.1, 3.5); g.texte(x + (j - (len(sexe) - 1) / 2) * 13, y + 60, s, n=11)
        y += 63
    return g.svg()


@figure("caryotype-t21")
def f_(): return caryotype("Caryotype humain à étudier", extra=21, sexe="XY")


@figure("caryotype-t18")
def f_(): return caryotype("Caryotype humain à étudier", extra=18, sexe="XX")


@figure("caryotype-xxy")
def f_(): return caryotype("Caryotype humain à étudier", sexe="XXY")


@figure("caryotype-x")
def f_(): return caryotype("Caryotype humain à étudier", sexe="X")


@figure("meiose-4-cellules")
def f_():
    g = Fig(500, 172, "Quatre cellules (2n = 4) à des stades différents de la méiose"); y = 78
    x = 435; g.ellipse(x, y, 52, 62); fuseau(g, x, y, 56)      # 4 : métaphase II (n = 2)
    for dx, c, l in ((-16, B, 26), (16, R, 18)): chromo(g, x + dx, y, c, l, True, 0, 4)
    x = 312; g.ellipse(x, y, 52, 62); fuseau(g, x, y, 56)      # 3 : métaphase I
    for dx, l in ((-22, 26), (22, 18)): chromo(g, x + dx, y - 16, B, l, True, 0, 4); chromo(g, x + dx, y + 16, R, l, True, 0, 4)
    x = 65; g.ellipse(x, y, 52, 62); fuseau(g, x, y, 56)       # 1 : anaphase II
    for dx, c, l in ((-16, B, 20), (16, R, 14)): vchromo(g, x + dx, y - 28, c, -1, l, 4); vchromo(g, x + dx, y + 28, c, 1, l, 4)
    x = 188; g.ellipse(x, y, 52, 62); fuseau(g, x, y, 56)      # 2 : anaphase I
    for dx, l, c1, c2 in ((-16, 24, B, R), (16, 16, R, B)): chromo(g, x + dx, y - 34, c1, l, True, 0, 4); chromo(g, x + dx, y + 34, c2, l, True, 0, 4)
    for i, x in enumerate((65, 188, 312, 435), 1): g.num(x, 157, i)
    return g.svg()


@figure("crossing-over")
def f_():
    g = Fig(440, 190, "Une paire de chromosomes homologues avant et après un échange")
    def bras(x, c1, c2, coupe, al):
        """Une chromatide : couleur c1 au-dessus de la coupe, c2 en dessous."""
        g.ligne(x, 30, x, coupe, c1, 7).ligne(x, coupe, x, 150, c2, 7)
        for y, a in al: g.texte(x - 11, y, a, "end", 12.5, N, True)
    for x0, ech in ((60, False), (290, True)):
        for i, (c1, c2, al) in enumerate(((B, B, "AB"), (B, R if ech else B, "Ab" if ech else "AB"), (R, B if ech else R, "aB" if ech else "ab"), (R, R, "ab"))):
            x = x0 + i * 32 + (6 if i > 1 else 0)
            g.ligne(x, 28, x, 92, c1, 7).ligne(x, 92, x, 150, c2, 7); g.texte(x - 6, 56, al[0], "end", 12.5, N, True).texte(x - 6, 132, al[1], "end", 12.5, N, True)
    g.fleche(205, 90, 255, 90, N, 2); g.texte(108, 176, "début de prophase I", n=12.5).texte(338, 176, "après l'échange", n=12.5)
    return g.svg()


# ------------------------------------------------------------------ SVT : immunologie
@figure("anticorps")
def f_():
    g = Fig(420, 235, "Schéma d'une molécule d'anticorps"); cx = 210
    for s in (-1, 1):
        g.chemin(f"M{cx+s*9} 205 V120 L{cx+s*66} 45", B, "none", 11, bout="butt"); g.chemin(f"M{cx+s*36} 122 L{cx+s*86} 56", O, "none", 11, bout="butt")
        g.chemin(f"M{cx+s*44} 74 L{cx+s*66} 45", R, "none", 11, bout="butt"); g.chemin(f"M{cx+s*65} 84 L{cx+s*86} 56", R, "none", 11, bout="butt")
        g.ligne(cx + s * 24, 101 + 6, cx + s * 41, 114, N, 2)
    g.ligne(cx - 5, 140, cx + 5, 140, N, 2).ligne(cx - 5, 152, cx + 5, 152, N, 2)
    for lx, ly, tx, ty, n in ((cx - 76, 47, 70, 30, 1), (cx + 50, 104, 340, 118, 2), (cx - 9, 185, 90, 178, 3), (cx + 8, 146, 340, 170, 4)): g.ligne(lx, ly, tx, ty, N, 1).num(tx, ty, n)
    g.rect(20, 212, 12, 9, "none", R, 0).texte(37, 221, "parties variables", "start", 12)
    return g.svg()


@figure("reponses-1-2")
def f_():
    g = Fig(480, 230, "Concentration d'anticorps anti-X après deux injections de l'antigène X"); x0, y0 = 60, 185
    g.repere(x0, y0, 405, 168, "temps (jours)", "anticorps anti-X dans le sang (u.a.)"); X = lambda t: x0 + t * 5.6; Y = lambda q: y0 - q * 1.35
    g.courbe([(X(t), Y(16 * math.exp(-((t - 14) / 6.5) ** 2) * (1 if t > 5 else (t / 5 if t > 3 else 0)) + (95 / (1 + math.exp(-(t - 33.5) * 1.25)) * math.exp(-max(0, t - 38) / 48) if t > 28 else 0))) for t in [i / 2 for i in range(0, 136)]])
    for t in (0, 14, 28, 42, 56): g.grad(X(t), y0, t)
    for t, l in ((0, "1re injection de X"), (28, "2e injection de X")): g.fleche(X(t) + (1 if t == 0 else 0), y0 + 38, X(t) + (1 if t == 0 else 0), y0 + 22, R).texte(X(t) + 7, y0 + 37, l, "start", 12, R)
    return g.svg()


@figure("vih-evolution")
def f_():
    g = Fig(500, 250, "Évolution de trois paramètres après la contamination par le VIH"); x0, y0 = 55, 190
    g.repere(x0, y0, 430, 172, "", "quantités relatives (u.a.)"); X = lambda t: x0 + t * 36; Y = lambda q: y0 - q * 1.45
    def interp(p): return [(X(a[0] + (b[0] - a[0]) * i / 12), Y(a[1] + (b[1] - a[1]) * (1 - math.cos(i / 12 * math.pi)) / 2)) for a, b in zip(p, p[1:]) for i in range(13)]
    g.courbe(interp([(0, 100), (.7, 62), (1.6, 82), (7, 40), (9, 18), (11, 3)]), B)
    g.courbe(interp([(0, 0), (.8, 88), (1.9, 14), (7, 22), (9, 55), (11, 98)]), R)
    g.courbe(interp([(0.4, 0), (1.9, 78), (4, 88), (8, 80), (11, 30)]), V)
    for t, l in ((0, "0"), (2, "quelques mois"), (8, "années")): g.grad(X(t), y0, l)
    g.ligne(X(1.9), y0, X(1.9), 24, G, 1, "4 4").ligne(X(8.3), y0, X(8.3), 24, G, 1, "4 4")
    for a, b, l in ((0, 1.9, "phase I"), (1.9, 8.3, "phase II"), (8.3, 11.4, "phase III")): g.texte((X(a) + X(b)) / 2, y0 + 38, l, n=12.5, g=True)
    g.num(X(5.5), Y(60) + 2, "a", B).num(X(5.5), Y(6), "b", R).num(X(5.5), Y(99), "c", V)
    return g.svg()


# ------------------------------------------------------------------ Physique : ondes
def quadrillage(g, x, y, nx, ny, pas):
    for i in range(nx + 1): g.ligne(x + i * pas, y, x + i * pas, y + ny * pas, "#dbe1ea", 1)
    for j in range(ny + 1): g.ligne(x, y + j * pas, x + nx * pas, y + j * pas, "#dbe1ea", 1)


@figure("corde")
def f_():
    g = Fig(480, 190, "Aspect d'une corde à un instant donné"); x0, y0 = 40, 90
    g.fleche(x0, y0, 460, y0, G, 1.2).texte(462, y0 + 17, "x", "end", 13)
    g.courbe([(x0 + t * 160, y0 - 45 * math.sin(2 * math.pi * t)) for t in [i / 60 for i in range(0, 151)]], B)
    for k in range(6): g.ligne(x0 + k * 80, y0 - 3, x0 + k * 80, y0 + 3, N, 1.2)
    g.double(x0 + 40, y0 - 62, x0 + 200, y0 - 62).ligne(x0 + 40, y0 - 68, x0 + 40, y0 - 46, G, 1, "3 3").ligne(x0 + 200, y0 - 68, x0 + 200, y0 - 46, G, 1, "3 3").texte(x0 + 120, y0 - 68, "40 cm", g=True)
    g.texte(x0 - 6, y0 - 8, "S", "end", 14, N, True).fleche(300, 160, 360, 160, V).texte(292, 164, "sens de propagation", "end", 12, V)
    return g.svg()


@figure("deux-micros")
def f_():
    g = Fig(480, 215, "Signaux reçus par deux microphones"); x0, y0, p = 40, 20, 40
    quadrillage(g, x0, y0, 10, 4, p)
    def salve(d, y, c): g.courbe([(x0 + t * p, y - (26 * math.exp(-1.1 * (t - d)) * math.sin((t - d) * 7) if t >= d else 0)) for t in [i / 40 for i in range(0, 401)]], c, 2)
    salve(1, y0 + 40, B); salve(3.5, y0 + 120, R)
    g.texte(x0 + 10 * p + 8, y0 + 44, "M_1", "start", 13, B, True).texte(x0 + 10 * p + 8, y0 + 124, "M_2", "start", 13, R, True)
    g.double(x0, 200, x0 + p, 200, N, 1.2, 6).texte(x0 + p + 8, 204, "1 division = 2 ms", "start", 12.5)
    return g.svg()


@figure("diffraction")
def f_():
    g = Fig(500, 215, "Diffraction d'un faisceau laser par une fente"); y = 100
    g.rect(14, y - 13, 74, 26, N, "#eef1f6", 1.4, 4).texte(51, y + 4, "laser", n=12.5).ligne(88, y, 160, y, R, 2.4)
    g.ligne(160, 38, 160, y - 7, N, 4).ligne(160, y + 7, 160, 162, N, 4); g.texte(160, 28, "fente (largeur a)", n=12.5)
    g.poly([(162, y), (430, 52), (430, 148)], "#fbeaea").ligne(162, y, 430, 52, R, 1.3).ligne(162, y, 430, 148, R, 1.3).ligne(162, y, 430, y, G, 1.1, "5 4")
    g.ligne(432, 20, 432, 182, N, 4).texte(432, 14, "écran", n=12.5)
    g.double(449, 52, 449, 148).texte(460, y + 5, "L", "start", 15, N, True).double(162, 186, 430, 186).texte(296, 205, "D", n=15, g=True)
    g.chemin("M250 100 A88 88 0 0 0 248.6 84.6", N, "none", 1.3).texte(264, 94, "θ", "start", 14, N, True)
    return g.svg()


@figure("L-et-1-sur-a")
def f_():
    g = Fig(440, 235, "Largeur de la tache centrale en fonction de 1/a"); x0, y0 = 70, 190
    for i in range(1, 6): g.ligne(x0 + i * 62, y0, x0 + i * 62, 36, "#e3e6ec", 1)
    for j in range(1, 5): g.ligne(x0, y0 - j * 36, x0 + 330, y0 - j * 36, "#e3e6ec", 1)
    g.repere(x0, y0, 350, 172, "1/a (10^4 m^{-1})", "L (cm)")
    for i, t in enumerate(("0", "0,5", "1", "1,5", "2", "2,5")): g.grad(x0 + i * 62, y0, t)
    for j, t in ((1, "1,2"), (2, "2,4"), (3, "3,6"), (4, "4,8")): g.grad(x0, y0 - j * 36, t, "y")
    g.ligne(x0, y0, x0 + 4.3 * 62, y0 - 4.3 * 36, B, 2.4)
    for i in range(1, 5): x, y = x0 + i * 62, y0 - i * 36; g.ligne(x - 4, y, x + 4, y, R, 1.8).ligne(x, y - 4, x, y + 4, R, 1.8)
    return g.svg()


# ------------------------------------------------------------------ Physique : nucléaire
@figure("diagramme-nz")
def f_():
    g = Fig(420, 250, "Diagramme (N, Z) et domaine de stabilité"); x0, y0 = 50, 205
    g.repere(x0, y0, 345, 188, "Z", "N"); X = lambda z: x0 + z * 3.6; Y = lambda n: y0 - n * 1.18
    st = [(X(z), Y(z + .0062 * z * z)) for z in range(1, 84)]
    g.courbe([(X(0), Y(0)), (X(88), Y(88))], G, 1.3, "5 4").texte(X(88) + 5, Y(88) + 3, "N = Z", "start", 12, G)
    g.courbe(st, V, 9); g.texte(X(72) - 14, Y(118), "noyaux stables", "end", 12.5, V, True)
    for z, n, t in ((38, 74, "A"), (62, 50, "B")): g.cercle(X(z), Y(n), 4.5, R, R).texte(X(z) + (-9 if t == "A" else 10), Y(n) + 5, t, "end" if t == "A" else "start", 14, R, True)
    return g.svg()


@figure("decroissance")
def f_():
    g = Fig(460, 240, "Nombre de noyaux restants en fonction du temps"); x0, y0 = 60, 195
    X = lambda t: x0 + t * 9.6; Y = lambda n: y0 - n * 19.5
    for t in range(8, 41, 8): g.ligne(X(t), y0, X(t), Y(8), "#e3e6ec", 1)
    for n in range(2, 9, 2): g.ligne(x0, Y(n), X(40), Y(n), "#e3e6ec", 1)
    g.repere(x0, y0, 395, 182, "t (jours)", "N (10^{20} noyaux)")
    g.courbe([(X(t), Y(8 * .5 ** (t / 8))) for t in [i / 4 for i in range(0, 161)]])
    for t in range(0, 41, 8): g.grad(X(t), y0, t)
    for n in (2, 4, 6, 8): g.grad(x0, Y(n), n, "y")
    return g.svg()


@figure("ln-activite")
def f_():
    g = Fig(440, 235, "Logarithme de l'activité en fonction du temps"); x0, y0 = 60, 190
    X = lambda t: x0 + t * 32; Y = lambda v: y0 - v * 14
    for t in range(2, 11, 2): g.ligne(X(t), y0, X(t), Y(11), "#e3e6ec", 1)
    for v in range(2, 11, 2): g.ligne(x0, Y(v), X(10.5), Y(v), "#e3e6ec", 1)
    g.repere(x0, y0, 360, 172, "t (h)", "ln(A)"); g.ligne(X(0), Y(10), X(10), Y(5), B, 2.4)
    for t in range(0, 11, 2): g.grad(X(t), y0, t)
    for v in range(2, 11, 2): g.grad(x0, Y(v), v, "y")
    return g.svg()


@figure("aston")
def f_():
    g = Fig(480, 235, "Courbe d'Aston"); x0, y0 = 60, 25
    g.fleche(x0, y0, 460, y0, N, 1.4).fleche(x0, 215, x0, 8, N, 1.4).texte(462, y0 + 17, "A", "end", 13).texte(x0 + 8, 214, "– E_l/A (MeV/nucléon)", "start", 12)
    X = lambda a: x0 + a * 1.55; Y = lambda e: y0 + e * 19
    pts = [(2, 1.1), (3, 2.7), (4, 7.0), (7, 5.6), (12, 7.6), (16, 8.0), (30, 8.45), (56, 8.8), (90, 8.7), (120, 8.5), (150, 8.25), (180, 8.0), (210, 7.8), (238, 7.6)]
    f = lambda a: next(e1 + (e2 - e1) * (a - a1) / (a2 - a1) for (a1, e1), (a2, e2) in zip(pts, pts[1:]) if a1 <= a <= a2)
    g.courbe([(X(a), Y(f(a))) for a in range(2, 239)])
    for a in (56, 100, 150, 200): g.ligne(X(a), y0 - 3, X(a), y0 + 3, N, 1.2).texte(X(a), y0 - 8, a, n=11.5)
    for e in (2, 4, 6, 8): g.ligne(x0 - 3, Y(e), x0 + 3, Y(e), N, 1.2).texte(x0 - 7, Y(e) + 4, f"–{e}", "end", 11.5)
    for a, t, dx, dy in ((3, "1", 14, 4), (56, "2", 0, -19), (232, "3", 0, -13)): g.cercle(X(a), Y(f(a)), 3.5, R, R).num(X(a) + dx + (8 if t == "1" else 0), Y(f(a)) + dy, t, R)
    return g.svg()


# ------------------------------------------------------------------ Physique : électricité
def resistance(g, x, y, t, vertical=False, l=44):
    if vertical: g.rect(x - 8, y - l / 2, 16, l, N, "#fff", 1.6)
    else: g.rect(x - l / 2, y - 8, l, 16, N, "#fff", 1.6)
    if t: g.texte(x + (16 if vertical else 0), y + (5 if vertical else -14), t, "start" if vertical else "middle", 13.5, N, True)


def bobine(g, x, y, t, l=60):
    """Bobine verticale."""
    n = 4; h = l / n
    g.o.append(f'<rect x="{n1(x-3)}" y="{n1(y-l/2)}" width="6" height="{n1(l)}" fill="#fff"/>')
    g.chemin(f"M{n1(x)} {n1(y-l/2)} " + " ".join(f"a{n1(h*.62)} {n1(h/2)} 0 0 1 0 {n1(h)}" for _ in range(n)), N, "none", 1.8)
    g.texte(x + 18, y + 5, t, "start", 13.5, N, True)


def condensateur(g, x, y, t):
    g.o.append(f'<rect x="{n1(x-3)}" y="{n1(y-4)}" width="6" height="8" fill="#fff"/>')
    g.ligne(x - 15, y - 4.5, x + 15, y - 4.5, N, 2.4).ligne(x - 15, y + 4.5, x + 15, y + 4.5, N, 2.4); g.texte(x + 21, y + 5, t, "start", 13.5, N, True)


def generateur(g, x, y, t): g.cercle(x, y, 15, N, "#fff", 1.7).ligne(x, y - 15, x, y + 15, N, 1.7).fleche(x - 26, y + 17, x - 26, y - 17, V, 1.4).texte(x - 34, y + 5, t, "end", 13.5, V, True)


@figure("circuit-rc")
def f_():
    g = Fig(440, 215, "Circuit de charge et de décharge d'un condensateur"); h, b = 40, 185
    g.ligne(90, h, 90, b, N, 1.6).ligne(90, b, 330, b, N, 1.6).ligne(330, h + 0, 330, b, N, 1.6).ligne(205, 72, 205, b, N, 1.6)
    g.ligne(90, h, 165, h, N, 1.6).ligne(215, h, 330, h, N, 1.6)
    g.cercle(170, h, 3.5, N, "#fff").cercle(205, 68, 3.5, N, "#fff").cercle(213, h, 3.5, N, N); g.ligne(213, h, 176, h - 10, N, 2)
    g.texte(166, h - 9, "1", "end", 13, N, True).texte(196, 66, "2", "end", 13, N, True).texte(222, h - 11, "K", "start", 13, N, True)
    generateur(g, 90, 112, "E"); resistance(g, 275, h, "R"); condensateur(g, 330, 112, "C")
    g.fleche(388, 132, 388, 92, V, 1.4).texte(396, 117, "u_C", "start", 13.5, V, True)
    return g.svg()


@figure("uc-charge")
def f_():
    g = Fig(460, 235, "Tension aux bornes du condensateur pendant la charge"); x0, y0 = 55, 190
    X = lambda t: x0 + t * 17.5; Y = lambda u: y0 - u * 24
    for t in range(4, 21, 4): g.ligne(X(t), y0, X(t), Y(6.4), "#e3e6ec", 1)
    for u in range(2, 7, 2): g.ligne(x0, Y(u), X(21), Y(u), "#e3e6ec", 1)
    g.ligne(x0, Y(6), X(21), Y(6), G, 1.3, "6 4"); g.repere(x0, y0, 390, 172, "t (ms)", "u_C (V)")
    g.courbe([(X(t), Y(6 * (1 - math.exp(-t / 4)))) for t in [i / 5 for i in range(0, 106)]]).ligne(X(0), Y(0), X(4.25), Y(6.38), R, 1.6, "6 4").texte(X(4.4), Y(6.25) - 4, "tangente à t = 0", "start", 12, R)
    for t in range(0, 21, 4): g.grad(X(t), y0, t)
    for u in (0, 2, 4, 6): g.grad(x0, Y(u), u, "y")
    return g.svg()


@figure("circuit-rl")
def f_():
    g = Fig(440, 215, "Circuit avec une bobine et un conducteur ohmique"); h, b = 40, 185
    g.ligne(90, h, 90, b, N, 1.6).ligne(90, b, 310, b, N, 1.6).ligne(310, h, 310, b, N, 1.6).ligne(90, h, 170, h, N, 1.6).ligne(212, h, 310, h, N, 1.6)
    g.cercle(173, h, 3.5, N, "#fff").cercle(210, h, 3.5, N, N).ligne(210, h, 176, h - 17, N, 2).texte(192, h - 20, "K", "middle", 13, N, True)
    generateur(g, 90, 112, "E"); bobine(g, 310, 80, "L, r", 56); resistance(g, 310, 150, "R", True, 40)
    g.fleche(255, h, 268, h, R, 1.6).texte(262, h - 9, "i", n=14, c=R, g=True)
    return g.svg()


@figure("i-rl")
def f_():
    g = Fig(460, 235, "Intensité du courant dans la bobine"); x0, y0 = 60, 190
    X = lambda t: x0 + t * 12.5; Y = lambda i: y0 - i * 430
    for t in range(5, 31, 5): g.ligne(X(t), y0, X(t), Y(.33), "#e3e6ec", 1)
    for i in (.1, .2, .3): g.ligne(x0, Y(i), X(30), Y(i), "#e3e6ec", 1)
    g.repere(x0, y0, 390, 172, "t (ms)", "i (A)").ligne(x0, Y(.3), X(30), Y(.3), G, 1.3, "6 4")
    g.courbe([(X(t), Y(.3 * (1 - math.exp(-t / 5)))) for t in [i / 5 for i in range(0, 151)]]).ligne(X(0), Y(0), X(5.2), Y(.312), R, 1.6, "6 4")
    for t in range(0, 31, 5): g.grad(X(t), y0, t)
    for i, t in ((0, "0"), (.1, "0,1"), (.2, "0,2"), (.3, "0,3")): g.grad(x0, Y(i), t, "y")
    return g.svg()


@figure("derivee-ur")
def f_():
    g = Fig(440, 235, "Dérivée de la tension du conducteur ohmique en fonction de cette tension"); x0, y0 = 75, 190
    X = lambda u: x0 + u * 34; Y = lambda d: y0 - d * .7
    for u in range(2, 9, 2): g.ligne(X(u), y0, X(u), Y(220), "#e3e6ec", 1)
    for d in (50, 100, 150, 200): g.ligne(x0, Y(d), X(9), Y(d), "#e3e6ec", 1)
    g.repere(x0, y0, 345, 172, "u_R (V)", "du_R/dt (V/s)").ligne(X(0), Y(200), X(8), Y(0), B, 2.4)
    for u in range(0, 9, 2): g.grad(X(u), y0, u)
    for d in (50, 100, 150, 200): g.grad(x0, Y(d), d, "y")
    return g.svg()


@figure("regimes-rlc")
def f_():
    g = Fig(500, 200, "Trois régimes de décharge d'un condensateur dans une bobine")
    def cadre(x, n, f):
        g.fleche(x, 95, x + 148, 95, N, 1.2, t=6).fleche(x, 165, x, 22, N, 1.2, t=6).texte(x + 7, 28, "u_C", "start", 12).texte(x + 146, 110, "t", "end", 12)
        g.courbe([(x + t, 95 - f(t)) for t in range(0, 141)]); g.num(x + 70, 182, n)
    cadre(18, 1, lambda t: 58 * math.exp(-t / 62) * math.cos(t / 6.1)); cadre(182, 2, lambda t: 58 * (1 + t / 13) * math.exp(-t / 13)); cadre(346, 3, lambda t: 58 * math.cos(t / 6.1))
    return g.svg()


@figure("energies-lc")
def f_():
    g = Fig(460, 225, "Énergies du condensateur et de la bobine"); x0, y0 = 60, 180
    X = lambda t: x0 + t * 42; Y = lambda e: y0 - e * 3.3
    for t in range(1, 9): g.ligne(X(t), y0, X(t), Y(42), "#eef1f6", 1)
    g.repere(x0, y0, 380, 162, "t (ms)", "énergie (µJ)").ligne(x0, Y(40), X(8.3), Y(40), G, 1.2, "5 4")
    g.courbe([(X(t), Y(40 * math.cos(math.pi * t / 4) ** 2)) for t in [i / 20 for i in range(0, 167)]], B).courbe([(X(t), Y(40 * math.sin(math.pi * t / 4) ** 2)) for t in [i / 20 for i in range(0, 167)]], R, 2.3, "7 4")
    for t in range(0, 9): g.grad(X(t), y0, t)
    for e in (0, 20, 40): g.grad(x0, Y(e), e, "y")
    g.ligne(150, 218, 174, 218, B, 2.4).texte(180, 222, "condensateur", "start", 12).ligne(275, 218, 299, 218, R, 2.4, "7 4").texte(305, 222, "bobine", "start", 12)
    return g.svg()


# ------------------------------------------------------------------ Physique : mécanique
@figure("vitesse-3-phases")
def f_():
    g = Fig(460, 220, "Vitesse d'un mobile en fonction du temps"); x0, y0 = 55, 175
    X = lambda t: x0 + t * 29; Y = lambda v: y0 - v * 16
    for t in range(2, 13, 2): g.ligne(X(t), y0, X(t), Y(9), "#e3e6ec", 1)
    for v in range(2, 9, 2): g.ligne(x0, Y(v), X(12.6), Y(v), "#e3e6ec", 1)
    g.repere(x0, y0, 390, 160, "t (s)", "v (m/s)").courbe([(X(0), Y(0)), (X(4), Y(8)), (X(10), Y(8)), (X(12), Y(0))])
    for t in range(0, 13, 2): g.grad(X(t), y0, t)
    for v in range(0, 9, 2): g.grad(x0, Y(v), v, "y")
    return g.svg()


@figure("vitesse-lancer")
def f_():
    g = Fig(440, 235, "Vitesse verticale d'une balle lancée vers le haut"); x0, y0 = 60, 112
    X = lambda t: x0 + t * 110; Y = lambda v: y0 - v * 5.6
    for t in (1, 2, 3): g.ligne(X(t), Y(16), X(t), Y(-16), "#e3e6ec", 1)
    for v in (-15, -10, -5, 5, 10, 15): g.ligne(x0, Y(v), X(3.2), Y(v), "#e3e6ec", 1)
    g.fleche(x0, y0, X(3.4), y0, N, 1.4).fleche(x0, Y(-18), x0, Y(18.5), N, 1.4).texte(X(3.4), y0 + 17, "t (s)", "end", 12).texte(x0 + 8, Y(17.2), "v_z (m/s), axe vers le haut", "start", 12)
    g.ligne(X(0), Y(15), X(3), Y(-15), B, 2.4)
    for t in (1, 2): g.grad(X(t), y0, t)
    for v in (-15, -10, -5, 0, 5, 10, 15): g.grad(x0, Y(v), str(v).replace("-", "–"), "y")
    return g.svg()


@figure("plan-incline")
def f_():
    g = Fig(440, 215, "Solide sur un plan incliné"); a = math.radians(30); x0, y0 = 40, 185
    l = 330; x1, y1 = x0 + l * math.cos(a), y0 - l * math.sin(a)
    g.poly([(x0, y0), (x1, y1), (x1, y0)], "#f4f7fb", N, 1.6)
    c = .56; px, py = x0 + l * c * math.cos(a), y0 - l * c * math.sin(a); u = (math.cos(a), -math.sin(a)); n = (-math.sin(a), -math.cos(a))
    q = lambda s, t: (px + s * u[0] + t * n[0], py + s * u[1] + t * n[1])
    g.poly([q(-22, 0), q(22, 0), q(22, 28), q(-22, 28)], "#eaf2fd", N, 1.6); G0 = q(0, 14); g.cercle(*G0, 2.6, N, N).texte(G0[0] + 7, G0[1] - 3, "G", "start", 12)
    hb = q(60, 40); hf = q(8, 40); g.fleche(hb[0] + 0, hb[1], q(20, 40)[0], q(20, 40)[1], V, 1.8).texte(q(66, 46)[0], q(66, 46)[1], "x", "start", 14, V, True)
    g.chemin(f"M{x0+52} {y0} A52 52 0 0 0 {n1(x0+52*math.cos(a))} {n1(y0-52*math.sin(a))}", N, "none", 1.4).texte(x0 + 64, y0 - 11, "α", "start", 15, N, True)
    g.texte(x1 + 8, y1 + 4, "A", "start", 13, N, True).texte(x0 - 8, y0 + 4, "B", "end", 13, N, True)
    return g.svg()


@figure("projectile")
def f_():
    g = Fig(460, 215, "Trajectoire d'un projectile"); x0, y0 = 50, 180
    g.repere(x0, y0, 390, 162, "x", "y"); P = 330; H = 95
    g.courbe([(x0 + x, y0 - 4 * H * x / P * (1 - x / P)) for x in range(0, P + 1, 3)])
    a = math.atan2(4 * H, P); g.fleche(x0, y0, x0 + 72 * math.cos(a), y0 - 72 * math.sin(a), R, 2.2).texte(x0 + 72 * math.cos(a) - 2, y0 - 72 * math.sin(a) - 8, "v_0", "middle", 14, R, True)
    g.chemin(f"M{x0+38} {y0} A38 38 0 0 0 {n1(x0+38*math.cos(a))} {n1(y0-38*math.sin(a))}", N, "none", 1.3).texte(x0 + 44, y0 - 13, "α", "start", 14, N, True)
    g.cercle(x0 + P / 2, y0 - H, 3.4, N, N).texte(x0 + P / 2, y0 - H - 10, "S", n=14, g=True).cercle(x0 + P, y0, 3.4, N, N).texte(x0 + P + 2, y0 - 9, "P", "start", 14, N, True).texte(x0 - 8, y0 + 14, "O", "end", 13, N, True)
    g.ligne(x0 + P / 2, y0, x0 + P / 2, y0 - H, G, 1.1, "4 4")
    return g.svg()


@figure("ressort-x-t")
def f_():
    g = Fig(480, 250, "Abscisse du solide en fonction du temps"); x0, y0 = 60, 125
    X = lambda t: x0 + t * 480; Y = lambda x: y0 - x * 21
    for t in range(1, 9): g.ligne(X(t / 10), Y(4.6), X(t / 10), Y(-4.6), "#e3e6ec", 1)
    for x in (-4, -2, 2, 4): g.ligne(x0, Y(x), X(.82), Y(x), "#e3e6ec", 1)
    g.fleche(x0, y0, X(.85), y0, N, 1.4).fleche(x0, Y(-5), x0, Y(5.4), N, 1.4).texte(X(.85), y0 + 32, "t (s)", "end", 12).texte(x0 + 8, Y(5), "x (cm)", "start", 12)
    g.courbe([(X(t), Y(4 * math.cos(5 * math.pi * t))) for t in [i / 200 for i in range(0, 165)]])
    for k in (2, 4, 6, 8): g.grad(X(k / 10), y0, f"0,{k}")
    for x in (-4, -2, 0, 2, 4): g.grad(x0, Y(x), str(x).replace("-", "–"), "y")
    return g.svg()


@figure("montage-oscillo")
def f_():
    g = Fig(460, 225, "Circuit RC et branchement d'un oscilloscope"); h, b = 55, 180
    g.ligne(110, h, 110, b, N, 1.6).ligne(110, b, 330, b, N, 1.6).ligne(330, h, 330, b, N, 1.6).ligne(110, h, 330, h, N, 1.6)
    generateur(g, 110, 118, "E"); resistance(g, 220, h, "R"); condensateur(g, 330, 118, "C")
    g.cercle(150, h, 3.2, N, N).texte(150, h - 10, "A", n=13.5, g=True).cercle(330, h, 3.2, N, N).texte(343, h + 16, "B", n=13.5, g=True).cercle(220, b, 3.2, N, N).texte(220, b - 10, "M", n=13.5, g=True)
    g.fleche(172, h, 172, 20, B, 1.6).texte(180, 22, "voie Y_1", "start", 13, B, True).ligne(330, h, 330, 40, R, 1.6).fleche(330, 40, 330, 20, R, 1.6).texte(338, 26, "voie Y_2", "start", 13, R, True)
    g.ligne(220, b, 220, 198, N, 1.6).ligne(208, 198, 232, 198, N, 1.8).ligne(212, 203, 228, 203, N, 1.6).ligne(216, 208, 224, 208, N, 1.4).texte(242, 206, "masse", "start", 12.5)
    return g.svg()


@figure("oscillo-rlc")
def f_():
    g = Fig(440, 275, "Tension du condensateur sur l'écran d'un oscilloscope"); x0, y0, p = 55, 12, 33
    quadrillage(g, x0, y0, 10, 8, p); m = y0 + 4 * p; g.ligne(x0, m, x0 + 10 * p, m, G, 1.3)
    g.courbe([(x0 + t * p, m - 3 * p * math.exp(-t / 14) * math.cos(math.pi * t / 2)) for t in [i / 40 for i in range(0, 401)]], B, 2.4)
    for t in range(0, 11): g.ligne(x0 + t * p, m - 3, x0 + t * p, m + 3, N, 1)
    g.texte(x0 - 8, m + 4, "0", "end", 12)
    return g.svg()


@figure("frottements")
def f_():
    g = Fig(500, 190, "Deux types d'amortissement")
    def cadre(x, n, env):
        g.fleche(x, 85, x + 222, 85, N, 1.2, t=6).fleche(x, 155, x, 14, N, 1.2, t=6).texte(x + 7, 20, "x", "start", 13).texte(x + 220, 101, "t", "end", 13)
        g.courbe([(x + t, 85 - env(t) * math.cos(2 * math.pi * t / 36)) for t in range(0, 211)]); g.courbe([(x + t, 85 - env(t)) for t in range(0, 211, 3)], R, 1.2, "5 4"); g.num(x + 105, 174, n)
    cadre(20, 1, lambda t: 58 * math.exp(-t / 70)); cadre(262, 2, lambda t: max(0, 58 - t * .3))
    return g.svg()


@figure("resonance")
def f_():
    g = Fig(460, 225, "Amplitude du résonateur en fonction de la fréquence de l'excitateur"); x0, y0 = 60, 180
    X = lambda f: x0 + f * 72; A = lambda f, k: 1 / math.sqrt((1 - (f / 2) ** 2) ** 2 + (k * f / 2) ** 2)
    for f in range(1, 6): g.ligne(X(f), y0, X(f), 25, "#eef1f6", 1)
    g.repere(x0, y0, 385, 162, "f (Hz)", "amplitude")
    g.courbe([(X(f), y0 - 27 * A(f, .19)) for f in [i / 50 for i in range(0, 251)]], B).courbe([(X(f), y0 - 27 * A(f, .6)) for f in [i / 50 for i in range(0, 251)]], R, 2.3, "7 4")
    for f in range(0, 6): g.grad(X(f), y0, f)
    g.num(X(2) + 34, 52, 1, B).num(X(2) + 46, y0 - 58, 2, R)
    return g.svg()


@figure("pere-fils")
def f_():
    g = Fig(460, 235, "Activités d'un noyau père (courbe 1) et de son noyau fils (courbe 2)"); x0, y0 = 55, 190
    X = lambda t: x0 + t * 15; Y = lambda a: y0 - a * 1.5
    for t in range(4, 25, 4): g.ligne(X(t), y0, X(t), Y(104), "#e3e6ec", 1)
    for a in (25, 50, 75, 100): g.ligne(x0, Y(a), X(24), Y(a), "#e3e6ec", 1)
    g.repere(x0, y0, 390, 172, "t (h)", "activité (%)")
    pere = lambda t: 100 * 2 ** (-t / 12); fils = lambda t: 400 / 3 * (2 ** (-t / 12) - 2 ** (-t / 3)); ts = [i / 5 for i in range(0, 121)]
    g.courbe([(X(t), Y(pere(t))) for t in ts], B).courbe([(X(t), Y(fils(t))) for t in ts], R)
    for t in range(0, 25, 4): g.grad(X(t), y0, t)
    for a in (0, 25, 50, 75, 100): g.grad(x0, Y(a), a, "y")
    g.num(X(2) + 12, Y(pere(2)) - 12, 1, B).num(X(2) + 14, Y(fils(2)) + 14, 2, R)
    return g.svg()


@figure("i-charge")
def f_():
    g = Fig(460, 235, "Intensité du courant pendant la charge du condensateur"); x0, y0 = 55, 190
    X = lambda t: x0 + t * 36; Y = lambda i: y0 - i * 30
    for t in range(1, 11): g.ligne(X(t), y0, X(t), Y(5.2), "#e3e6ec", 1)
    for i in range(1, 6): g.ligne(x0, Y(i), X(10), Y(i), "#e3e6ec", 1)
    g.repere(x0, y0, 390, 172, "t (s)", "i (mA)")
    g.courbe([(X(t), Y(5 * math.exp(-t / 2))) for t in [k / 10 for k in range(0, 101)]], B)
    for t in range(0, 11, 2): g.grad(X(t), y0, t)
    for i in range(0, 6): g.grad(x0, Y(i), i, "y")
    return g.svg()


# ------------------------------------------------------------------ Chimie
def grille(g, x0, y0, xs, ys, xm, ym):
    for x in xs: g.ligne(x, y0, x, ym, "#e3e6ec", 1)
    for y in ys: g.ligne(x0, y, xm, y, "#e3e6ec", 1)


@figure("x-de-t")
def f_():
    g = Fig(460, 240, "Avancement de la réaction en fonction du temps"); x0, y0 = 55, 195
    X = lambda t: x0 + t * 7.4; Y = lambda x: y0 - x * 37
    grille(g, x0, y0, [X(t) for t in range(5, 51, 5)], [Y(x) for x in (1, 2, 3, 4)], X(50), Y(4.4))
    g.repere(x0, y0, 390, 178, "t (min)", "x (mmol)").ligne(x0, Y(4), X(50), Y(4), G, 1.3, "6 4")
    g.courbe([(X(t), Y(4 * (1 - math.exp(-t / 10)))) for t in [i / 4 for i in range(0, 201)]]).ligne(X(0), Y(0), X(10.6), Y(4.24), R, 1.6, "6 4").texte(X(11), Y(4.2), "tangente à t = 0", "start", 12, R)
    for t in range(0, 51, 10): g.grad(X(t), y0, t)
    for x in range(0, 5): g.grad(x0, Y(x), x, "y")
    return g.svg()


@figure("trois-courbes")
def f_():
    g = Fig(460, 225, "Avancement pour trois expériences"); x0, y0 = 50, 185
    X = lambda t: x0 + t * 7.2; Y = lambda x: y0 - x * 34
    g.repere(x0, y0, 390, 168, "t", "x")
    g.courbe([(X(t), Y(2 * (1 - math.exp(-t / 14)))) for t in range(0, 51)], B).courbe([(X(t), Y(2 * (1 - math.exp(-t / 4)))) for t in [i / 2 for i in range(0, 101)]], R).courbe([(X(t), Y(4 * (1 - math.exp(-t / 11)))) for t in range(0, 51)], V)
    g.num(X(26), Y(2 * (1 - math.exp(-26 / 14))) + 17, 1, B).num(X(25), Y(2) - 15, 2, R).num(X(34), Y(4) - 6, 3, V)
    return g.svg()


def ph_dosage(ca, va, cb, vb, pka, base=False):
    """pH d'un dosage acide faible / base forte (ou base faible / acide fort)."""
    v = va + vb; c = ca * va / v; t = cb * vb / v
    def f(p):
        h, k = 10 ** -p, 10 ** -pka; o = 1e-14 / h
        return (h + t - o - c * k / (k + h)) if not base else (h + c * h / (k + h) - o - t)
    a, b = 0.0, 14.0
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if f(m) > 0 else (a, m)
    return (a + b) / 2


def cadre_ph(g, x0, y0, xmax, pas, unite="V_B (mL)"):
    X = lambda v: x0 + v * (360 / xmax); Y = lambda p: y0 - p * 14.2
    grille(g, x0, y0, [X(v) for v in range(pas, xmax + 1, pas)], [Y(p) for p in range(2, 14, 2)], X(xmax), Y(13))
    g.repere(x0, y0, 385, 200, unite, "pH")
    for v in range(0, xmax + 1, pas): g.grad(X(v), y0, v)
    for p in range(0, 13, 2): g.grad(x0, Y(p), p, "y")
    return X, Y


@figure("dosage-acide-faible")
def f_():
    g = Fig(470, 265, "Dosage d'un acide faible par une base forte"); X, Y = cadre_ph(g, 50, 222, 30, 5)
    vs = [i / 10 for i in range(0, 301)] + [19.95, 19.98, 19.99, 20.01, 20.02, 20.05]
    g.courbe([(X(v), Y(ph_dosage(.1, 20, .1, v, 4.8))) for v in sorted(vs)])
    pe = ph_dosage(.1, 20, .1, 20, 4.8)
    g.ligne(X(20), 222, X(20), Y(pe), R, 1.3, "5 4").ligne(50, Y(pe), X(20), Y(pe), R, 1.3, "5 4").cercle(X(20), Y(pe), 3.6, R, R).texte(X(20) + 9, Y(pe) + 5, "E", "start", 14, R, True)
    g.ligne(X(10), 222, X(10), Y(4.8), V, 1.2, "4 4").ligne(50, Y(4.8), X(10), Y(4.8), V, 1.2, "4 4").cercle(X(10), Y(4.8), 3.2, V, V)
    return g.svg()


@figure("dosage-base-faible")
def f_():
    g = Fig(470, 265, "Dosage d'une base faible par un acide fort"); X, Y = cadre_ph(g, 50, 222, 30, 5, "V_A (mL)")
    vs = [i / 10 for i in range(0, 301)] + [14.95, 14.98, 14.99, 15.01, 15.02, 15.05]
    g.courbe([(X(v), Y(ph_dosage(.1, 15, .1, v, 9.2, True))) for v in sorted(vs)])
    pe = ph_dosage(.1, 15, .1, 15, 9.2, True); g.cercle(X(15), Y(pe), 3.6, R, R).texte(X(15) + 9, Y(pe) + 5, "E", "start", 14, R, True)
    return g.svg()


@figure("distribution")
def f_():
    g = Fig(460, 235, "Diagramme de distribution d'un couple acide/base"); x0, y0 = 55, 190
    X = lambda p: x0 + (p - 2) * 62; Y = lambda q: y0 - q * 1.55
    grille(g, x0, y0, [X(p) for p in range(3, 9)], [Y(q) for q in (25, 50, 75, 100)], X(8), Y(104))
    g.repere(x0, y0, 390, 172, "pH", "%"); f = lambda p: 100 / (1 + 10 ** (p - 4.8))
    ps = [2 + i / 25 for i in range(0, 151)]
    g.courbe([(X(p), Y(f(p))) for p in ps], B).courbe([(X(p), Y(100 - f(p))) for p in ps], R)
    for p in range(2, 9): g.grad(X(p), y0, p)
    for q in (0, 50, 100): g.grad(x0, Y(q), q, "y")
    g.num(X(2.7), Y(86), 1, B).num(X(7.2), Y(86), 2, R).ligne(X(4.8), y0, X(4.8), Y(50), G, 1.2, "4 4").texte(X(4.8) - 6, y0 - 8, "4,8", "end", 12.5, N, True)
    return g.svg()


@figure("conductance-dosage")
def f_():
    g = Fig(450, 220, "Conductance pendant un dosage"); x0, y0 = 55, 178
    X = lambda v: x0 + v * 18; Y = lambda q: y0 - q * 14
    grille(g, x0, y0, [X(v) for v in range(4, 21, 4)], [], X(20), 20)
    g.repere(x0, y0, 380, 160, "V_B (mL)", "G").ligne(X(0), Y(10), X(12), Y(3), B, 2.4).ligne(X(12), Y(3), X(20), Y(6.6), B, 2.4).ligne(X(12), y0, X(12), Y(3), R, 1.2, "5 4")
    for v in range(0, 21, 4): g.grad(X(v), y0, v)
    return g.svg()


@figure("pile")
def f_():
    g = Fig(480, 265, "Pile avec deux demi-piles et un pont salin")
    for x, c in ((70, "#eef4fb"), (290, "#dcecfb")):
        g.rect(x + 2, 150, 116, 76, "none", c, 0, 4).chemin(f"M{x} 118 V222 Q{x} 230 {x+8} 230 H{x+112} Q{x+120} 230 {x+120} 222 V118", N, "none", 1.8).ligne(x, 150, x + 120, 150, "#8fb3da", 1.4)
    g.rect(98, 82, 18, 122, N, "#c9ced6", 1.5, 2).rect(364, 82, 18, 122, N, "#dda27a", 1.5, 2)
    g.chemin("M160 180 V112 Q160 92 180 92 H300 Q320 92 320 112 V180", N, "none", 14).chemin("M160 179 V112 Q160 92 180 92 H300 Q320 92 320 112 V179", "#f7f3e6", "none", 11).texte(240, 78, "pont salin", n=12.5)
    g.ligne(107, 82, 107, 36, N, 1.6).ligne(107, 36, 373, 36, N, 1.6).ligne(373, 36, 373, 82, N, 1.6); g.rect(214, 26, 52, 20, N, "#fff", 1.6, 2).texte(240, 20, "R", n=13, g=True)
    g.texte(90, 98, "zinc", "end", 13, N, True).texte(390, 98, "cuivre", "start", 13, N, True).texte(130, 249, "Zn^{2+} + SO_4^{2–}", n=13).texte(350, 249, "Cu^{2+} + SO_4^{2–}", n=13)
    return g.svg()


@figure("electrolyse")
def f_():
    g = Fig(460, 240, "Cellule d'électrolyse")
    g.rect(122, 132, 216, 76, "none", "#e8f1fb", 0, 4).chemin("M120 100 V204 Q120 212 128 212 H332 Q340 212 340 204 V100", N, "none", 1.8).ligne(120, 132, 340, 132, "#8fb3da", 1.4)
    g.rect(162, 78, 14, 112, N, "#c9ced6", 1.5, 2).rect(284, 78, 14, 112, N, "#c9ced6", 1.5, 2)
    g.ligne(169, 78, 169, 34, N, 1.6).ligne(169, 34, 205, 34, N, 1.6).ligne(255, 34, 291, 34, N, 1.6).ligne(291, 34, 291, 78, N, 1.6)
    g.rect(205, 20, 50, 28, N, "#fff", 1.7, 4).texte(230, 39, "G", n=14, g=True).texte(198, 27, "–", "end", 17, B, True).texte(262, 27, "+", "start", 17, R, True)
    g.texte(154, 94, "A", "end", 14, N, True).texte(307, 94, "B", "start", 14, N, True).texte(230, 178, "Cu^{2+} + 2Cl^{–}", n=13)
    return g.svg()


def refrigerant(g, x, y, l):
    g.rect(x - 15, y, 30, l, N, "#eaf4fb", 1.6, 5).rect(x - 5, y - 12, 10, l + 24, N, "#fff", 1.5)


@figure("reflux")
def f_():
    g = Fig(430, 300, "Montage de chauffage avec un réfrigérant vertical"); x = 170
    g.rect(x - 52, 232, 104, 44, N, "#d9dde4", 1.6, 6).rect(x - 8, 148, 16, 52, N, "#fff", 1.6)
    g.cercle(x, 212, 34, N, "#fff", 1.7).chemin(f"M{x-33.3} 218 A34 34 0 0 0 {x+33.3} 218 Z", "none", "#f6e2b8", 0).cercle(x, 212, 34, N, "none", 1.7).rect(x - 6.7, 172, 13.4, 14, "none", "#fff", 0)
    refrigerant(g, x, 36, 112)
    g.fleche(x + 62, 130, x + 18, 130, B, 1.7).texte(x + 68, 134, "eau froide", "start", 12.5, B).fleche(x - 17, 52, x - 58, 52, B, 1.7).texte(x - 62, 56, "eau", "end", 12.5, B)
    g.num(x + 78, 256, 1).ligne(x + 53, 256, x + 66, 256, G).num(x + 78, 212, 2).ligne(x + 35, 212, x + 66, 212, G).num(x + 78, 80, 3).ligne(x + 17, 80, x + 66, 80, G)
    return g.svg()


@figure("distillation")
def f_():
    g = Fig(500, 300, "Montage de distillation fractionnée"); x = 105
    g.rect(x - 48, 238, 96, 40, N, "#d9dde4", 1.6, 6).cercle(x, 218, 30, N, "#fff", 1.7).chemin(f"M{x-29.6} 223 A30 30 0 0 0 {x+29.6} 223 Z", "none", "#f6e2b8", 0).cercle(x, 218, 30, N, "none", 1.7)
    g.rect(x - 8, 82, 16, 108, N, "#fff", 1.6)
    for k in range(5): g.ligne(x - 8, 98 + k * 18, x - 1, 102 + k * 18, N, 1.3).ligne(x + 8, 106 + k * 18, x + 1, 110 + k * 18, N, 1.3)
    g.rect(x - 2.5, 26, 5, 66, N, "#fff", 1.3, 2).cercle(x, 90, 3.6, R, R)
    g.chemin(f"M{x+8} 84 L{x+36} 92", N, "none", 9).chemin(f"M{x+7} 83.7 L{x+37} 92.3", "#fff", "none", 6)
    a = (x + 34, 91); b = (x + 210, 160); dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); ux, uy = dx / l, dy / l
    g.poly([(a[0] + ux * 18 - uy * -13, a[1] + uy * 18 + ux * -13), (b[0] - ux * 18 - uy * -13, b[1] - uy * 18 + ux * -13), (b[0] - ux * 18 + uy * -13, b[1] - uy * 18 - ux * -13), (a[0] + ux * 18 + uy * -13, a[1] + uy * 18 - ux * -13)], "#eaf4fb", N, 1.5)
    g.chemin(f"M{n1(a[0])} {n1(a[1])} L{n1(b[0]+8)} {n1(b[1]+3)}", N, "none", 9).chemin(f"M{n1(a[0]-1)} {n1(a[1])} L{n1(b[0]+9)} {n1(b[1]+3.4)}", "#fff", "none", 6)
    g.poly([(b[0] + 2, 192), (b[0] + 16, 192), (b[0] + 40, 250), (b[0] - 22, 250)], "#fff", N, 1.6).poly([(b[0] - 11, 228), (b[0] + 29, 228), (b[0] + 40, 250), (b[0] - 22, 250)], "#eaf2fd", N, 1.2).fleche(b[0] + 9, 170, b[0] + 9, 188, N, 1.3, t=6)
    g.num(x - 40, 135, 1).ligne(x - 28, 135, x - 10, 135, G).num(x + 40, 34, 2).ligne(x + 28, 36, x + 5, 42, G).num(x + 150, 92, 3).ligne(x + 143, 102, x + 132, 116, G).num(b[0] + 66, 236, 4).ligne(b[0] + 54, 236, b[0] + 34, 236, G)
    return g.svg()


@figure("savon")
def f_():
    g = Fig(440, 110, "Ion carboxylate à longue chaîne")
    g.courbe([(40 + 20 * k, 50 + (9 if k % 2 else -9)) for k in range(14)], N, 2.4); g.ligne(300, 59, 322, 50, N, 2.4).cercle(348, 50, 26, B, "#eaf2fd", 2).texte(348, 55, "COO^{–}", n=14, g=True)
    g.double(40, 82, 300, 82, G, 1.2, 6).num(170, 98, 1).num(348, 98, 2)
    return g.svg()


@figure("ester-t")
def f_():
    g = Fig(460, 235, "Quantité d'ester formée en fonction du temps"); x0, y0 = 60, 190
    X = lambda t: x0 + t * 7.2; Y = lambda n: y0 - n * 190
    grille(g, x0, y0, [X(t) for t in range(10, 51, 10)], [Y(n) for n in (.2, .4, .6, .8)], X(50), Y(.85))
    g.repere(x0, y0, 385, 175, "t (h)", "n(ester) en mol").ligne(x0, Y(.667), X(50), Y(.667), G, 1.3, "6 4").texte(X(50) + 4, Y(.667) + 4, "0,67", "start", 12, N, True)
    g.courbe([(X(t), Y(.667 * (1 - math.exp(-t / 14)))) for t in [i / 2 for i in range(0, 101)]], B).courbe([(X(t), Y(.667 * (1 - math.exp(-t / 3)))) for t in [i / 4 for i in range(0, 201)]], R)
    for t in range(0, 51, 10): g.grad(X(t), y0, t)
    for n, t in ((0, "0"), (.2, "0,2"), (.4, "0,4"), (.6, "0,6"), (.8, "0,8")): g.grad(x0, Y(n), t, "y")
    g.num(X(6) - 6, Y(.6) - 12, 1, R).num(X(16), Y(.36), 2, B)
    return g.svg()


# ------------------------------------------------------------------ Maths
class Plan:
    """Repère quadrillé : une unité = u pixels, abscisses de xa à xb, ordonnées de ya à yb."""
    def __init__(self, titre, xa, xb, ya, yb, u, nx="x", ny="y", marge=26):
        self.xa, self.xb, self.ya, self.yb, self.u, self.m = xa, xb, ya, yb, u, marge
        self.g = Fig((xb - xa) * u + 2 * marge, (yb - ya) * u + 2 * marge, titre)
        for x in range(xa, xb + 1): self.g.ligne(self.X(x), self.Y(ya), self.X(x), self.Y(yb), "#e3e6ec", 1)
        for y in range(ya, yb + 1): self.g.ligne(self.X(xa), self.Y(y), self.X(xb), self.Y(y), "#e3e6ec", 1)
        self.g.fleche(self.X(xa) - 6, self.Y(0), self.X(xb) + 14, self.Y(0), N, 1.4).fleche(self.X(0), self.Y(ya) + 6, self.X(0), self.Y(yb) - 14, N, 1.4)
        self.g.texte(self.X(xb) + 14, self.Y(0) + 18, nx, "end", 13).texte(self.X(0) + 9, self.Y(yb) - 8, ny, "start", 13).texte(self.X(0) - 6, self.Y(0) + 15, "0", "end", 12)

    def X(self, x): return self.m + (x - self.xa) * self.u
    def Y(self, y): return self.m + (self.yb - y) * self.u

    def num(self, xs=(), ys=()):
        for x in xs: self.g.ligne(self.X(x), self.Y(0) - 3, self.X(x), self.Y(0) + 3, N, 1.2).texte(self.X(x), self.Y(0) + 16, str(x).replace("-", "–"), n=12, halo=True)
        for y in ys: self.g.ligne(self.X(0) - 3, self.Y(y), self.X(0) + 3, self.Y(y), N, 1.2).texte(self.X(0) - 7, self.Y(y) + 4, str(y).replace("-", "–"), "end", 12, halo=True)
        return self

    def f(self, f, a, b, c=B, e=2.4, d=""):
        self.g.courbe([(self.X(a + (b - a) * k / 160), self.Y(f(a + (b - a) * k / 160))) for k in range(161)], c, e, d); return self

    def pt(self, x, y, t="", c=R, dx=9, dy=-8, a="start"):
        self.g.cercle(self.X(x), self.Y(y), 3.6, c, c)
        if t: self.g.texte(self.X(x) + dx, self.Y(y) + dy, t, a, 14, c, True)
        return self


@figure("homographique")
def f_():
    p = Plan("Courbe d'une fonction f", -4, 6, -3, 7, 28); p.num((-3, -2, -1, 1, 2, 3, 4, 5), (-2, -1, 1, 2, 3, 4, 5, 6))
    p.g.ligne(p.X(1), p.Y(-3), p.X(1), p.Y(7), R, 1.4, "6 4").ligne(p.X(-4), p.Y(2), p.X(6), p.Y(2), R, 1.4, "6 4")
    p.f(lambda x: 2 + 1 / (x - 1), -4, .8).f(lambda x: 2 + 1 / (x - 1), 1.2, 6); p.g.texte(p.X(1.55), p.Y(5.1), "C_f", "start", 14, B, True)
    return p.g.svg()


@figure("courbe-derivee")
def f_():
    p = Plan("Courbe de la dérivée f ' ", -3, 5, -4, 3, 34, "x", "f ' (x)"); p.num((-2, -1, 1, 2, 3, 4), (-3, -2, -1, 1, 2))
    p.f(lambda x: -(x + 1) * (x - 3) / 2, -2.4, 4.4); p.pt(-1, 0).pt(3, 0)
    return p.g.svg()


@figure("escargot")
def f_():
    p = Plan("Courbe de f et droite y = x", 0, 5, 0, 4, 58, "x", "y", 30); p.num((1, 2, 3, 4), (1, 2, 3))
    f = lambda x: math.sqrt(2 * x + 3)
    p.f(f, 0, 5).f(lambda x: x, 0, 4, V, 1.8); p.g.texte(p.X(4.55), p.Y(f(4.55)) - 9, "C_f", "start", 14, B, True).texte(p.X(3.72), p.Y(3.95), "y = x", "end", 13, V, True)
    u, pts = 0, [(0, 0)]
    for _ in range(4): v = f(u); pts += [(u, v), (v, v)]; u = v
    p.g.courbe([(p.X(a), p.Y(b)) for a, b in pts], R, 1.5, "5 4"); p.g.cercle(p.X(0), p.Y(0), 3.6, R, R).texte(p.X(0) + 8, p.Y(0) + 17, "u_0", "start", 13, R, True)
    return p.g.svg()


@figure("aire-parabole")
def f_():
    g = Fig(300, 270, "Domaine entre la droite y = x et la parabole y = x²"); x0, y0, u = 45, 230, 175
    pts = [(x0 + u * k / 60, y0 - u * (k / 60) ** 2) for k in range(61)]
    g.poly(pts + [(x0 + u * k / 60, y0 - u * k / 60) for k in range(60, -1, -1)], "#dce9fb")
    g.fleche(x0 - 12, y0, 285, y0, N, 1.4).fleche(x0, y0 + 12, x0, 14, N, 1.4).texte(285, y0 + 17, "x", "end", 13).texte(x0 + 9, 20, "y", "start", 13)
    g.courbe([(x0 + u * k / 60, y0 - u * (k / 60) ** 2) for k in range(0, 66)]).ligne(x0, y0, x0 + u * 1.12, y0 - u * 1.12, V, 2)
    g.ligne(x0 + u, y0, x0 + u, y0 - u, G, 1.1, "4 4").ligne(x0, y0 - u, x0 + u, y0 - u, G, 1.1, "4 4").texte(x0 + u, y0 + 16, "1", n=12.5).texte(x0 - 7, y0 - u + 4, "1", "end", 12.5).texte(x0 - 6, y0 + 15, "0", "end", 12.5)
    g.texte(x0 + u * .42, y0 - u * .56, "y = x", "end", 13, V, True).texte(x0 + u * .72, y0 - u * .34, "y = x²", "start", 13, B, True)
    return g.svg()


@figure("affine-morceaux")
def f_():
    p = Plan("Courbe d'une fonction f formée de segments", -1, 6, -3, 3, 38); p.num((1, 2, 3, 4, 5), (-2, -1, 1, 2))
    p.g.courbe([(p.X(x), p.Y(y)) for x, y in ((0, 2), (2, 2), (4, -2), (5, -2))], B, 2.6)
    for x, y in ((0, 2), (2, 2), (4, -2), (5, -2)): p.g.cercle(p.X(x), p.Y(y), 3.2, B, B)
    return p.g.svg()


@figure("points-complexes")
def f_():
    p = Plan("Points du plan complexe", -1, 5, -1, 5, 40, "x", "y"); p.num((1, 2, 3, 4), (1, 2, 3, 4))
    P = ((1, 1), (4, 2), (0, 4)); p.g.poly([(p.X(x), p.Y(y)) for x, y in P], "#eaf2fd", B, 1.7)
    p.pt(1, 1, "A", R, -9, 16, "end").pt(4, 2, "B", R).pt(0, 4, "C", R, 9, -6)
    return p.g.svg()


@figure("arbre-probas")
def f_():
    g = Fig(420, 235, "Arbre de probabilités")
    def br(x1, y1, x2, y2, t, dy): g.ligne(x1, y1, x2, y2, N, 1.6).texte((x1 + x2) / 2 - 4, (y1 + y2) / 2 + dy, t, "middle", 13.5, B, True)
    br(40, 118, 142, 64, "0,1", -9); br(40, 118, 142, 172, "0,9", 19)
    br(203, 56, 318, 28, "0,9", -7); br(203, 64, 318, 92, "0,1", 18); br(203, 170, 318, 142, "0,1", -7); br(203, 178, 318, 206, "0,9", 18)
    g.texte(172, 66, "malade", n=13.5, g=True).texte(172, 171, "non", n=13.5, g=True).texte(172, 186, "malade", n=13.5, g=True)
    for y, t in ((32, "test positif"), (96, "test négatif"), (146, "test positif"), (210, "test négatif")): g.texte(326, y, t, "start", 13.5)
    return g.svg()


if __name__ == "__main__":
    print("<!DOCTYPE html><meta charset=utf-8><style>body{font:14px system-ui;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}div{border:1px solid #ccc;padding:8px}svg{width:100%}</style>"
          + "".join(f"<div><b>{n}</b>{f()}</div>" for n, f in FIGURES.items()))
