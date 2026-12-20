#!/usr/bin/env python3
"""Bilan par chapitre de chaque profil, à partir des résultats enregistrés sur le PC.

Lit les résultats (par défaut ../donnees/etat.json, rempli par serveur.py ; ou le fichier exporté
depuis la page admin du site en ligne) et ../donnees-blancs.js (chapitre de chaque question).
Sert à préparer des concours blancs ciblés sur les lacunes.

  python3 blancs/bilan.py                          → résultats enregistrés sur le PC
  python3 blancs/bilan.py ~/Téléchargements/qcm-medecine-resultats-….json  → résultats du site en ligne
"""
import json, os, sys
from collections import defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
js = open(os.path.join(RACINE, "donnees-blancs.js"), encoding="utf-8").read()
concours = {c["id"]: c for c in json.loads(js[js.index("concat(") + 7: js.index(");\n")])}
chapitres = json.loads(js[js.index("window.CHAPITRES = ") + 19: js.rindex(";")])
source = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RACINE, "donnees", "etat.json")
etat = json.load(open(source, encoding="utf-8"))
etat.setdefault("profils", [{"id": "frere", "nom": "Mohamed Ismaili"}])
for t in etat["tentatives"]: t.setdefault("profil", "frere")


def niveau(j, n):
    if n == 0: return "pas encore testé"
    if n < 2: return "à confirmer"
    p = j / n
    return "acquis" if p >= 0.75 else "fragile" if p >= 0.5 else "LACUNE"


for prof in etat["profils"]:
    stats = defaultdict(lambda: [0, 0, 0, []])  # justes, vues, vides, questions ratées
    faits = []
    for t in etat["tentatives"]:
        c = concours.get(t["concours"])
        if t["profil"] != prof["id"] or not t.get("termine") or not c: continue
        faits.append(f'{c["id"]} ({t["mode"]})')
        for m in c["matieres"]:
            if t["mode"] not in ("complet", m["nom"]): continue
            for q in range(m["de"], m["a"] + 1):
                s = stats[(m["nom"], c["questions"][q - 1]["chapitre"])]
                r = t["reponses"].get(str(q))
                s[1] += 1
                if not r: s[2] += 1; s[3].append(f'{c["id"]} Q{q}')
                elif r == c["reponses"][q - 1]: s[0] += 1
                else: s[3].append(f'{c["id"]} Q{q} ({c["questions"][q - 1]["theme"]})')
    print(f'=== {prof["nom"]} — {len(faits)} épreuve(s) blanche(s) terminée(s) : {", ".join(faits) or "aucune"}')
    for mat, noms in chapitres.items():
        print(f"  {mat}")
        lignes = sorted(((stats[(mat, ch)][0] / stats[(mat, ch)][1] if stats[(mat, ch)][1] else 2, ch) for ch in noms))
        for _, ch in lignes:
            j, n, v, rates = stats[(mat, ch)]
            print(f"    {niveau(j, n):16} {j:>2}/{n:<2} {ch}" + (f"  — ratées : {', '.join(rates[:4])}" if rates else ""))
