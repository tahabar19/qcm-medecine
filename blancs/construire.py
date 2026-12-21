#!/usr/bin/env python3
"""Construit ../donnees-blancs.js (questions du site) et ../notions.js (carte des notions, pour l'admin seulement),
et met à jour les versions des fichiers dans ../index.html. À lancer avant chaque publication.

Fichiers lus : blanc-XX.txt (concours blancs), diag-XX.txt (tests de niveau mélangés),
               svt-XX.txt, phy-XX.txt, chi-XX.txt, mat-XX.txt (tests par matière).

Format d'un fichier :
  TITRE: Concours blanc n°1
  DUREE: 40           (optionnel, en minutes ; 120 par défaut)
  NOTIONS: S01 S04 …  (optionnel : la notion de chaque question, dans l'ordre ; plusieurs = S01,S04)
  ## SVT              (puis Physique, Chimie, Maths)
  X: Exercice 1 | énoncé commun à plusieurs questions (jusqu'à « X: fin » ou au X suivant)
  C: texte de contexte (optionnel, pour une seule question ; juste avant ou juste après sa ligne T:)
  F: nom              (optionnel : figure de figures.py ; pour l'exercice si elle suit X, sinon pour la question)
  T: thème | P: 1.5   (options : « | N: S13,S14 » notions, la principale d'abord ; « | NV: 1|2|3 » bases, application, concours ;
                       « | CH: début du nom du chapitre » ; « | TY: cours|application|document|piège|raisonnement »)
  Q: énoncé           ($…$ : formule, voir formule() dans commun.js ; saut de ligne permis)
  + bonne réponse
  - mauvaise réponse (x4)      « Aucune… » est toujours placée en E
  E: explication
  V: calcul de contrôle « expression ~ valeur » (2 %) ou « expression = valeur », refait par verifier.py (jamais affiché)
"""
import glob, hashlib, json, os, random, re, sys
from chapitres import chapitre, noms, CHAPITRES
from notions import NOTIONS, national
import figures
ICI = os.path.dirname(os.path.abspath(__file__))
L = "ABCDE"
TYPES = ("cours", "application", "document", "piège", "raisonnement")
EST_AUCUNE = re.compile(r"^aucune (de|des) (ces |cette |propositions|réponses|affirmations)", re.I)
SERIES = {"svt": "SVT", "phy": "Physique", "chi": "Chimie", "mat": "Maths"}


def nom_chapitre(matiere, debut):
    trouves = [c for c in noms(matiere) if c.lower().startswith(debut.lower())]
    return trouves[0] if len(trouves) == 1 else None


def lire(f):
    genre, num = re.search(r"([a-z]+)-(\d+)\.txt$", f).groups()
    d = {"genre": genre, "num": num, "duree": 120, "notions": None, "mats": [], "qs": [],
         "titre": {"diag": f"Test de niveau n°{int(num)}", "blanc": f"Concours blanc n°{int(num)}"}.get(genre, f"{SERIES.get(genre)} {int(num)}")}
    cur = ctx = fig = exo = None; dernier = None   # dernier : champ texte en cours (pour les lignes de suite)
    for no, brut in enumerate(open(f, encoding="utf-8"), 1):
        l = brut.rstrip("\n")
        if not l.strip() or l.startswith("//"): continue
        def stop(msg): sys.exit(f"{f}:{no}: {msg} : {l}")
        if l.startswith("TITRE:"): d["titre"] = l[6:].strip(); continue
        if l.startswith("DUREE:"): d["duree"] = int(l[6:]); continue
        if l.startswith("NOTIONS:"): d["notions"] = l[8:].split(); continue
        if l.startswith("## "): d["mats"].append({"nom": l[3:].strip(), "de": len(d["qs"]) + 1}); exo = None; continue
        if l.startswith("X:"):
            x = l[2:].strip()
            if x == "fin": exo = None; dernier = None; continue
            t, _, corps = x.partition("|")
            exo = {"titre": t.strip(), "texte": corps.strip()}; dernier = (exo, "texte"); cur = None; continue
        if l.startswith("C:"):
            if cur and not cur.get("texte"):   # « C: » placé entre T: et Q: : c'est le contexte de cette question
                if cur["contexte"]: stop("deux contextes pour la même question")
                cur["contexte"] = l[2:].strip(); dernier = (cur, "contexte")
            else: ctx = {"t": l[2:].strip()}; dernier = (ctx, "t")
            continue
        if l.startswith("F:"):
            nom = l[2:].strip()
            if nom not in figures.FIGURES: stop("figure inconnue")
            if cur and not cur.get("texte"): stop("placer « F: » avant « T: »")
            if exo and "de" not in exo and not ctx: exo["fig"] = nom
            else: fig = nom
            continue
        if l.startswith("T:"):
            if not d["mats"]: stop("matière manquante")
            m = d["mats"][-1]["nom"]; parts = [x.strip() for x in l[2:].split("|")]
            opt = {k.strip(): v.strip() for k, v in (x.split(":", 1) for x in parts[1:])}
            n = [x.strip() for x in opt["N"].split(",")] if "N" in opt else []
            for x in n:
                if x not in NOTIONS or NOTIONS[x][0] != m: stop(f"notion inconnue « {x} »")
            ch = nom_chapitre(m, opt["CH"]) if "CH" in opt else NOTIONS[n[0]][1] if n else chapitre(m, parts[0])
            if ch not in noms(m) and not d["notions"]: stop("chapitre inconnu → ajouter une règle dans chapitres.py ou « | CH: … »")
            ty = opt.get("TY")
            if ty is not None and ty not in TYPES: stop(f"type inconnu « {ty} »")
            cur = {"theme": parts[0], "chapitre": ch, "ch_force": "CH" in opt, "p": float(opt["P"]), "type": ty, "notions": n, "niveau": int(opt["NV"]) if "NV" in opt else None,
                   "bon": None, "faux": [], "contexte": ctx["t"] if ctx else None, "fig": fig, "exo": None}
            if exo:
                if "de" not in exo: exo["de"] = len(d["qs"]) + 1
                cur["exo"] = exo
            ctx = fig = None; dernier = None; d["qs"].append(cur); continue
        if cur is None and dernier is None: stop("ligne incomprise")
        if l.startswith("V:"): continue   # calcul de contrôle, lu par verifier.py
        if l.startswith("Q:"): cur["texte"] = l[2:].strip(); dernier = (cur, "texte")
        elif l.startswith("+ "):
            if cur["bon"]: stop("deux bonnes réponses")
            cur["bon"] = l[2:].strip(); dernier = None
        elif l.startswith("- "): cur["faux"].append(l[2:].strip()); dernier = None
        elif l.startswith("E:"): cur["e"] = l[2:].strip(); dernier = (cur, "e")
        elif dernier:
            o, c = dernier; o[c] = (o[c] + (" " if c == "e" else "\n") + l.strip()).strip()
        else: stop("ligne incomprise")
    return d


def placer(d):
    """Place les réponses : lettres équilibrées dans chaque test, jamais trois fois de suite la même, « Aucune… » en E.
    L'ordre dépend du numéro des questions, pas de leur texte : corriger un énoncé ne déplace aucune lettre.
    Ne pas ajouter, retirer ni déplacer de question dans un test que l'élève a déjà passé."""
    genre, num, qs = d["genre"], d["num"], d["qs"]
    compte, avant, sortie = [0] * 5, [], []
    for k, q in enumerate(qs, 1):
        ou = f"{genre}-{num} Q{k}"
        if not (q["bon"] and len(q["faux"]) == 4 and q.get("texte") and q.get("e")): sys.exit(f"{ou} : question incomplète ({len(q['faux'])} fausses)")
        rnd = random.Random(f"{genre}{num}-{k}")
        aucune = [x for x in [q["bon"]] + q["faux"] if EST_AUCUNE.match(x)]
        if len(aucune) > 1: sys.exit(f"{ou} : deux fois « Aucune »")
        faux = q["faux"][:]; rnd.shuffle(faux)
        if aucune and aucune[0] == q["bon"]: pos = 4
        else:
            if aucune: faux.remove(aucune[0])
            libres = list(range(4 if aucune else 5))
            if len(avant) > 1 and avant[-1] == avant[-2]: libres = [p for p in libres if p != avant[-1]]
            mini = min(compte[p] for p in libres); pos = rnd.choice([p for p in libres if compte[p] == mini])
        choix = faux[:]; choix.insert(pos, q["bon"])
        if aucune and aucune[0] != q["bon"]: choix.append(aucune[0])
        compte[pos] += 1; avant.append(pos)
        if len(set(choix)) != 5: sys.exit(f"{ou} : choix en double")
        sortie.append((L[pos], choix))
    return sortie


def indices(d):
    """Part des questions où la bonne réponse est la plus longue (20 % attendu) : un indice à éviter."""
    r = {}
    for k, q in enumerate(d["qs"], 1):
        m = next(x["nom"] for x in d["mats"] if x["de"] <= k <= x["a"])
        t = r.setdefault(m, [0, 0]); t[0] += 1
        t[1] += len(q["bon"]) > max(len(x) for x in q["faux"])
    return r


def construire(ecrire=True):
    tous, bilan, total = [], [], {}
    chemins = [f for g in ["blanc", "diag", *SERIES] for f in sorted(glob.glob(os.path.join(ICI, g + "-*.txt")))]
    for f in chemins:
        d = lire(f); genre, num, qs, mats = d["genre"], d["num"], d["qs"], d["mats"]
        if d["notions"]:
            if len(d["notions"]) != len(qs): sys.exit(f"{f} : {len(d['notions'])} notions pour {len(qs)} questions")
            for q, n in zip(qs, d["notions"]):
                if not q["notions"]:
                    q["notions"] = n.split(",")
                    if not q["ch_force"]: q["chapitre"] = NOTIONS[q["notions"][0]][1]
        for i, m in enumerate(mats):
            m["a"] = mats[i + 1]["de"] - 1 if i + 1 < len(mats) else len(qs); m["page"] = m["de"]
        for m in mats:
            for q in qs[m["de"] - 1:m["a"]]:
                for x in q["notions"]:
                    if NOTIONS[x][0] != m["nom"]: sys.exit(f"{f} : {x} rangée en {m['nom']} ({q['theme']})")
        places = placer(d)
        points = []
        for m in mats:
            s = sum(qs[k - 1]["p"] for k in range(m["de"], m["a"] + 1))
            points += [round(qs[k - 1]["p"] * 20 / s, 2) for k in range(m["de"], m["a"] + 1)]
        questions = []
        for k, (q, (_, choix)) in enumerate(zip(qs, places), 1):
            o = {"texte": q["texte"], "choix": choix, "e": q["e"], "theme": q["theme"], "chapitre": q["chapitre"]}
            if q["type"]: o["type"] = q["type"]
            if q["contexte"]: o["contexte"] = q["contexte"]
            if q["fig"]: o["fig"] = q["fig"]
            if q["notions"]: o["notions"] = q["notions"]
            if q["niveau"]: o["niveau"] = q["niveau"]
            if q["exo"]: o["exo"] = {x: v for x, v in q["exo"].items() if v}
            questions.append(o)
        serie = SERIES.get(genre)
        tous.append({"id": f"{genre}-{num}", "blanc": True, **({"diag": True} if genre == "diag" else {}), **({"serie": serie} if serie else {}),
                     "titre": d["titre"], "date": "préparé par Claude", "langue": "Français", "dureeMin": d["duree"], "eliminatoire": 0 if serie else 3,
                     "bareme": "1 à 3 points par question selon la difficulté, chaque matière ramenée sur 20",
                     "pages": len(qs), "matieres": mats, "reponses": "".join(p for p, _ in places), "points": points, "questions": questions})
        ind = indices(d)
        for m, (n, b) in ind.items(): t = total.setdefault(m, [0, 0]); t[0] += n; t[1] += b
        rep = "".join(p for p, _ in places)
        bilan.append(f"{d['titre'][:52]:52} {len(qs):3} q | " + " ".join(f"{x}{rep.count(x)}" for x in L)
                     + " | bonne = la plus longue : " + ", ".join(f"{m} {b}/{n}" for m, (n, b) in ind.items()))
    if ecrire:
        utiles = sorted({q[k] if k == "fig" else q["exo"].get("fig") for c in tous for q in c["questions"] for k in ("fig", "exo") if q.get(k)} - {None})
        racine = os.path.dirname(ICI)
        with open(os.path.join(racine, "donnees-blancs.js"), "w", encoding="utf-8") as s:
            s.write("// Généré par blancs/construire.py — ne pas modifier à la main\nwindow.CONCOURS = (window.CONCOURS || []).concat(" + json.dumps(tous, ensure_ascii=False) + ");\n"
                    + "window.CHAPITRES = " + json.dumps({m: noms(m) for m in CHAPITRES}, ensure_ascii=False) + ";\n"
                    + "window.FIGURES = " + json.dumps({n: figures.FIGURES[n]() for n in utiles}, ensure_ascii=False) + ";\n")
        N = national()
        carte = {c: {"matiere": m, "chapitre": ch, "nom": lib, "vu": vu, "hors": hors,
                     "avant": sum(len(v) for a, v in N[c].items() if a < 2023), "recent": sum(len(v) for a, v in N[c].items() if a >= 2023),
                     "annees": {str(a): len(v) for a, v in sorted(N[c].items())}} for c, (m, ch, lib, vu, hors) in NOTIONS.items()}
        with open(os.path.join(racine, "notions.js"), "w", encoding="utf-8") as s:
            s.write("// Généré par blancs/construire.py — carte des notions, chargée par la page admin seulement\nwindow.NOTIONS = " + json.dumps(carte, ensure_ascii=False) + ";\n")
        versions(racine)
    return tous, bilan, total


def versions(racine):
    """Met dans index.html une empreinte derrière chaque fichier chargé (?v=…) : après une publication, le navigateur
    de l'élève prend tous les nouveaux fichiers d'un coup, jamais un mélange d'ancien et de nouveau."""
    page = os.path.join(racine, "index.html"); html = open(page, encoding="utf-8").read()
    def marque(m): return f'{m[1]}="{m[2]}?v={hashlib.md5(open(os.path.join(racine, m[2]), "rb").read()).hexdigest()[:8]}"'
    neuf = re.sub(r'(src|href)="([\w-]+\.(?:js|css))(?:\?v=\w+)?"', marque, html)
    if neuf != html: open(page, "w", encoding="utf-8").write(neuf)


if __name__ == "__main__":
    tous, bilan, total = construire()
    print("\n".join(bilan))
    print("Total :", sum(len(c["questions"]) for c in tous), "questions |", ", ".join(f"{m} : bonne la plus longue {round(100 * b / n)} %" for m, (n, b) in total.items()))
