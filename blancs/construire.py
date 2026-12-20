#!/usr/bin/env python3
"""Construit ../donnees-blancs.js à partir des fichiers blanc-XX.txt.

Format d'un fichier :
  TITRE: Concours blanc n°1
  ## SVT            (puis Physique, Chimie, Maths : 14 questions chacune)
  C: texte de contexte (optionnel, s'applique à la question suivante)
  T: thème | P: 1.5   (ou « T: thème | P: 1.5 | CH: chapitre » pour forcer le chapitre)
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
for f in sorted(glob.glob(os.path.join(ICI, "blanc-*.txt"))):
    num = re.search(r"blanc-(\d+)", f).group(1)
    titre, mats, qs, cur, ctx = f"Concours blanc n°{int(num)}", [], [], None, None
    for brut in open(f, encoding="utf-8"):
        l = brut.rstrip("\n")
        if not l.strip() or l.startswith("//"): continue
        if l.startswith("TITRE:"): titre = l[6:].strip(); continue
        if l.startswith("## "):
            mats.append({"nom": l[3:].strip(), "de": len(qs) + 1}); continue
        if l.startswith("C:"): ctx = l[2:].strip(); continue
        if l.startswith("T:"):
            m = re.match(r"T:\s*(.*?)\s*\|\s*P:\s*([\d.]+)\s*(?:\|\s*CH:\s*(.+?))?\s*$", l)
            ch = m.group(3) or chapitre(mats[-1]["nom"], m.group(1))
            if ch not in noms(mats[-1]["nom"]): sys.exit(f"{f}: chapitre inconnu pour « {l} » → ajouter une règle dans chapitres.py ou « | CH: … »")
            cur = {"theme": m.group(1), "chapitre": ch, "p": float(m.group(2)), "bon": None, "faux": [], "contexte": ctx}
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
        rnd = random.Random(f"{num}-{k}")
        pos = rnd.randrange(5); choix = q["faux"][:]; rnd.shuffle(choix); choix.insert(pos, q["bon"])
        assert len(set(choix)) == 5, (f, k, "choix en double")
        reponses += L[pos]
        questions.append({"texte": q["texte"], "choix": choix, "e": q["e"], "theme": q["theme"], "chapitre": q["chapitre"], **({"contexte": q["contexte"]} if q["contexte"] else {})})
    for m in mats:
        s = sum(qs[k - 1]["p"] for k in range(m["de"], m["a"] + 1))
        for k in range(m["de"], m["a"] + 1):
            points.append(round(qs[k - 1]["p"] * 20 / s, 2))
    tous.append({"id": f"blanc-{num}", "blanc": True, "titre": titre, "date": "préparé par Claude", "langue": "Français",
                 "dureeMin": 120, "eliminatoire": 3, "bareme": "1 à 3 points par question selon la difficulté, chaque matière ramenée sur 20",
                 "pages": len(qs), "matieres": mats, "reponses": reponses, "points": points, "questions": questions})
    print(f"{titre}: {len(qs)} questions, " + ", ".join(f"{m['nom']} {m['a']-m['de']+1}" for m in mats),
          "| lettres :", {x: reponses.count(x) for x in L})
open(os.path.join(os.path.dirname(ICI), "donnees-blancs.js"), "w", encoding="utf-8").write(
    "// Généré par blancs/construire.py — ne pas modifier à la main\nwindow.CONCOURS = (window.CONCOURS || []).concat(" + json.dumps(tous, ensure_ascii=False) + ");\n"
    + "window.CHAPITRES = " + json.dumps({m: noms(m) for m in CHAPITRES}, ensure_ascii=False) + ";\n")
