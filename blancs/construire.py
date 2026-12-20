#!/usr/bin/env python3
"""Construit ../donnees-blancs.js à partir des fichiers blanc-XX.txt (concours blancs) et diag-XX.txt (tests de niveau).

Format d'un fichier :
  TITRE: Concours blanc n°1
  ## SVT            (puis Physique, Chimie, Maths : 14 questions chacune)
  C: texte de contexte (optionnel, s'applique à la question suivante)
  T: thème | P: 1.5   (options : « | CH: début du nom du chapitre » pour forcer le chapitre,
                       « | TY: cours|application|document|piège|raisonnement » pour le type de question)
  DUREE: 40           (optionnel, en minutes ; 120 par défaut)
  Q: énoncé
  + bonne réponse
  - mauvaise réponse (x4)
  E: explication
"""
import glob, json, os, random, re, sys
from chapitres import chapitre, noms, CHAPITRES
ICI = os.path.dirname(os.path.abspath(__file__))
L = "ABCDE"
tous = []
TYPES = ("cours", "application", "document", "piège", "raisonnement")


def nom_chapitre(matiere, debut):
    trouves = [c for c in noms(matiere) if c.lower().startswith(debut.lower())]
    return trouves[0] if len(trouves) == 1 else None


for f in sorted(glob.glob(os.path.join(ICI, "blanc-*.txt"))) + sorted(glob.glob(os.path.join(ICI, "diag-*.txt"))):
    genre, num = re.search(r"(blanc|diag)-(\d+)", f).groups()
    diag = genre == "diag"
    titre, mats, qs, cur, ctx = (f"Test de niveau n°{int(num)}" if diag else f"Concours blanc n°{int(num)}"), [], [], None, None
    duree = 120
    for brut in open(f, encoding="utf-8"):
        l = brut.rstrip("\n")
        if not l.strip() or l.startswith("//"): continue
        if l.startswith("TITRE:"): titre = l[6:].strip(); continue
        if l.startswith("DUREE:"): duree = int(l[6:]); continue
        if l.startswith("## "):
            mats.append({"nom": l[3:].strip(), "de": len(qs) + 1}); continue
        if l.startswith("C:"): ctx = l[2:].strip(); continue
        if l.startswith("T:"):
            parts = [x.strip() for x in l[2:].split("|")]
            opt = dict(x.split(":", 1) for x in parts[1:])
            opt = {k.strip(): v.strip() for k, v in opt.items()}
            ch = nom_chapitre(mats[-1]["nom"], opt["CH"]) if "CH" in opt else chapitre(mats[-1]["nom"], parts[0])
            if ch not in noms(mats[-1]["nom"]): sys.exit(f"{f}: chapitre inconnu pour « {l} » → ajouter une règle dans chapitres.py ou « | CH: … »")
            ty = opt.get("TY")
            if ty is not None and ty not in TYPES: sys.exit(f"{f}: type inconnu « {ty} »")
            cur = {"theme": parts[0], "chapitre": ch, "p": float(opt["P"]), "type": ty, "bon": None, "faux": [], "contexte": ctx}
            ctx = None; qs.append(cur); continue
        if l.startswith("Q:"): cur["texte"] = l[2:].strip()
        elif l.startswith("+ "): cur["bon"] = l[2:].strip()
        elif l.startswith("- "): cur["faux"].append(l[2:].strip())
        elif l.startswith("E:"): cur["e"] = l[2:].strip()
        elif cur and "e" in cur: cur["e"] += " " + l.strip()
        elif cur and "texte" in cur and not cur["bon"]: cur["texte"] += "\n" + l.strip()
        else: sys.exit(f"{f}: ligne incomprise : {l}")
    for i, m in enumerate(mats):
        m["a"] = mats[i + 1]["de"] - 1 if i + 1 < len(mats) else len(qs); m["page"] = m["de"]
    reponses, points, questions = "", [], []
    for k, q in enumerate(qs, 1):
        assert q["bon"] and len(q["faux"]) == 4 and q.get("texte") and q.get("e"), (f, k, q)
        rnd = random.Random(f"diag{num}-{k}" if diag else f"{num}-{k}")
        pos = rnd.randrange(5); choix = q["faux"][:]; rnd.shuffle(choix); choix.insert(pos, q["bon"])
        assert len(set(choix)) == 5, (f, k, "choix en double")
        reponses += L[pos]
        questions.append({"texte": q["texte"], "choix": choix, "e": q["e"], "theme": q["theme"], "chapitre": q["chapitre"], **({"type": q["type"]} if q["type"] else {}), **({"contexte": q["contexte"]} if q["contexte"] else {})})
    for m in mats:
        s = sum(qs[k - 1]["p"] for k in range(m["de"], m["a"] + 1))
        for k in range(m["de"], m["a"] + 1):
            points.append(round(qs[k - 1]["p"] * 20 / s, 2))
    tous.append({"id": f"{genre}-{num}", "blanc": True, **({"diag": True} if diag else {}), "titre": titre, "date": "préparé par Claude", "langue": "Français",
                 "dureeMin": duree, "eliminatoire": 3, "bareme": "1 à 3 points par question selon la difficulté, chaque matière ramenée sur 20",
                 "pages": len(qs), "matieres": mats, "reponses": reponses, "points": points, "questions": questions})
    print(f"{titre}: {len(qs)} questions, " + ", ".join(f"{m['nom']} {m['a']-m['de']+1}" for m in mats),
          "| lettres :", {x: reponses.count(x) for x in L})
open(os.path.join(os.path.dirname(ICI), "donnees-blancs.js"), "w", encoding="utf-8").write(
    "// Généré par blancs/construire.py — ne pas modifier à la main\nwindow.CONCOURS = (window.CONCOURS || []).concat(" + json.dumps(tous, ensure_ascii=False) + ");\n"
    + "window.CHAPITRES = " + json.dumps({m: noms(m) for m in CHAPITRES}, ensure_ascii=False) + ";\n")
