#!/usr/bin/env python3
"""Serveur du site QCM Médecine : sert les pages et garde les résultats sur ce PC.

Données : donnees/etat.json (profils + épreuves), donnees/journal.jsonl (chaque envoi),
          donnees/sauvegardes/etat-AAAA-MM-JJ.json (une copie par jour).
"""
import json, os, threading, time
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ICI = os.path.dirname(os.path.abspath(__file__))
DONNEES = os.path.join(ICI, "donnees")
ETAT = os.path.join(DONNEES, "etat.json")
JOURNAL = os.path.join(DONNEES, "journal.jsonl")
SAUV = os.path.join(DONNEES, "sauvegardes")
PORT = int(os.environ.get("QCM_PORT", "8790"))
verrou = threading.Lock()


def lire():
    try:
        with open(ETAT, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"profils": [], "tentatives": []}


def ecrire(etat):
    os.makedirs(SAUV, exist_ok=True)
    tmp = ETAT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(etat, f, ensure_ascii=False)
    os.replace(tmp, ETAT)
    jour = os.path.join(SAUV, time.strftime("etat-%Y-%m-%d.json"))
    with open(jour, "w", encoding="utf-8") as f:
        json.dump(etat, f, ensure_ascii=False)


def fusionner(serveur, client):
    """Garde tout : profils par id, épreuves par id (la plus récente gagne)."""
    profils = {p["id"]: p for p in serveur.get("profils", [])}
    for p in client.get("profils", []):
        if p.get("id") and (p["id"] not in profils or p.get("maj", 0) >= profils[p["id"]].get("maj", 0)):
            profils[p["id"]] = p
    tent = {t["id"]: t for t in serveur.get("tentatives", [])}
    for t in client.get("tentatives", []):
        if not t.get("id"):
            continue
        a = tent.get(t["id"])
        if a is None or (t.get("maj", 0), len(t.get("journal", []))) >= (a.get("maj", 0), len(a.get("journal", []))):
            tent[t["id"]] = t
    supprimees = set(serveur.get("supprimees", [])) | set(client.get("supprimees", []))
    for i in supprimees:
        tent.pop(i, None)
    acces = max([a for a in (serveur.get("acces"), client.get("acces")) if a], key=lambda a: a.get("maj", 0), default=None)
    return {"profils": list(profils.values()), "tentatives": list(tent.values()), "supprimees": sorted(supprimees),
            **({"acces": acces} if acces else {})}


class Gestion(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ICI, **k)

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def json(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/api/etat"):
            with verrou:
                return self.json(200, lire())
        if self.path.startswith("/donnees/") or self.path.split("?")[0].endswith((".py", ".service")):
            return self.json(404, {"erreur": "introuvable"})
        return super().do_GET()

    def do_POST(self):
        if not self.path.startswith("/api/etat"):
            return self.json(404, {"erreur": "introuvable"})
        try:
            n = min(int(self.headers.get("Content-Length", "0")), 20_000_000)
            client = json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return self.json(400, {"erreur": "json"})
        with verrou:
            etat = fusionner(lire(), client)
            ecrire(etat)
            with open(JOURNAL, "a", encoding="utf-8") as f:
                f.write(json.dumps({"t": time.time(), "ip": self.client_address[0],
                                    "tentatives": len(client.get("tentatives", []))}) + "\n")
        return self.json(200, etat)


if __name__ == "__main__":
    os.makedirs(DONNEES, exist_ok=True)
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Gestion)
    print(f"QCM Médecine : http://127.0.0.1:{PORT}/")
    srv.serve_forever()
