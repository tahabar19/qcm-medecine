#!/usr/bin/env python3
"""Bilan des copies de l'élève, notion par notion. Sert à préparer des concours blancs ciblés sur ses lacunes.

  python3 blancs/bilan.py               lit les copies en direct (le serveur local va les chercher dans Supabase)
  python3 blancs/bilan.py export.json   lit un fichier exporté depuis la page admin

Mêmes règles que la page admin : chaque question compte une seule fois (la première copie), une bonne réponse donnée
« au hasard » compte comme pas sue, et le niveau d'une notion se lit sur ses 6 dernières questions.
"""
import json, os, sys, time, urllib.request
from collections import defaultdict
from notions import NOTIONS, national

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DERNIERES, VU = 6, {0: "JAMAIS VU en Sciences Maths", 1: "vu en partie", 2: "déjà vu"}
MATIERES = ("SVT", "Physique", "Chimie", "Maths")
js = open(os.path.join(RACINE, "donnees-blancs.js"), encoding="utf-8").read()
tests = {c["id"]: c for c in json.JSONDecoder().raw_decode(js[js.index(".concat(") + 8:])[0]}
if len(sys.argv) > 1: source = open(sys.argv[1], encoding="utf-8")
else: source = urllib.request.urlopen("http://127.0.0.1:8790/api/admin", timeout=40)
with source: etat = json.load(source)
if etat.get("avertissement"): print("ATTENTION :", etat["avertissement"])

copies = sorted((t for t in etat["tentatives"] if t.get("termine") and t["concours"] in tests), key=lambda t: t["debut"])
print(f"{len(copies)} copie(s) rendue(s)")
par_notion, par_niveau, par_type, vues = defaultdict(list), defaultdict(list), defaultdict(list), set()
for t in copies:
    c, hasard, notes = tests[t["concours"]], set(t.get("hasard", [])), []
    for m in c["matieres"]:
        if t["mode"] not in ("complet", m["nom"]) and not (t["mode"] == "PC" and m["nom"] in ("Physique", "Chimie")): continue
        points = 0
        for q in range(m["de"], m["a"] + 1):
            x, r, bon = c["questions"][q - 1], t["reponses"].get(str(q)), c["reponses"][q - 1]
            points += c["points"][q - 1] * (r == bon)
            if (c["id"], q) in vues: continue
            vues.add((c["id"], q))
            su = r == bon and q not in hasard
            for n in x.get("notions", []): par_notion[n].append((su, c["id"], q, x, r, bon, q in hasard))
            if x.get("niveau"): par_niveau[m["nom"], x["niveau"]].append(su)
            if x.get("type"): par_type[m["nom"], x["type"]].append(su)
        notes.append(f"{m['nom']} {points:.1f}")
    print(f"  {time.strftime('%d/%m %H:%M', time.localtime(t['debut'] / 1000))}  {c['titre'][:60]:60} {' · '.join(notes)}  ({t.get('travailS', t.get('actifS', 0)) / 60:.0f} min, {len(hasard)} au hasard)")

part = lambda l: f"{sum(l)}/{len(l)}"
for titre, d, cles in (("Par niveau (1 bases, 2 application, 3 concours)", par_niveau, (1, 2, 3)),
                       ("Par type", par_type, ("cours", "application", "document", "piège", "raisonnement"))):
    print(f"\n{titre}")
    for m in MATIERES: print(f"  {m:9}", "  ".join(f"{k} : {part(d[m, k])}" for k in cles if d.get((m, k))))

freq = national()
def poids(n): return 1 + sum(len(v) * (2 if a >= 2023 else 1) for a, v in freq[n].items())
lignes = []
for n, l in par_notion.items():
    d = [x[0] for x in l[-DERNIERES:]]; lignes.append((n, sum(d) / len(d), len(d), l))
for titre, garde in (("LACUNES ET NOTIONS FRAGILES, les plus lourdes au concours d'abord", lambda p, k: k > 1 and p < .75),
                     ("À CONFIRMER : une seule question, ratée", lambda p, k: k == 1 and p < 1)):
    print(f"\n{titre}")
    for n, p, k, l in sorted((x for x in lignes if garde(x[1], x[2])), key=lambda x: -poids(x[0]) * (1 - x[1])):
        m, ch, lib, vu, _ = NOTIONS[n]
        ans = ", ".join(f"{a}×{len(v)}" for a, v in sorted(freq[n].items())) or "pas tombée 2020-2026"
        print(f"  {n} {m} — {lib} : {round(p * k)}/{k} ({VU[vu]} ; {ans})")
        for su, c, q, x, r, bon, h in l:
            if su: continue
            choix = lambda L: x["choix"]["ABCDE".index(L)]
            print(f"       {c} Q{q} « {x['theme']} » : " + ("vide" if not r else "juste, mais au hasard" if r == bon else f"a mis « {choix(r)} »" + (" au hasard" if h else "")) + ("" if r == bon else f", au lieu de « {choix(bon)} »"))
acquises = [n for n, p, k, _ in lignes if k > 1 and p >= .75]
print(f"\nACQUISES ({len(acquises)}) : " + ", ".join(NOTIONS[n][2] for n in sorted(acquises)))
print(f"PAS ENCORE TESTÉES ({len(NOTIONS) - len(par_notion)}) : " + ", ".join(n for n in NOTIONS if n not in par_notion))
