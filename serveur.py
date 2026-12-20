#!/usr/bin/env python3
"""Serveur local du site QCM Médecine (sur le PC) : sert le site et la page admin.

  http://127.0.0.1:8790/            site de l'élève (même code que la version en ligne sur GitHub)
  http://127.0.0.1:8790/admin.html  page admin : résultats détaillés, lus dans Supabase avec la clé service

La clé service reste sur le PC (~/.config/achat-revente/). La page admin et /api/admin ne répondent qu'à ce PC.
donnees/etat.json : anciennes épreuves faites sur le PC avant la mise en ligne (affichées aussi dans l'admin).
"""
import json, os, pathlib, threading, time, urllib.error, urllib.parse, urllib.request
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

ICI = os.path.dirname(os.path.abspath(__file__))
DONNEES = os.path.join(ICI, "donnees")
ETAT = os.path.join(DONNEES, "etat.json")
PORT = int(os.environ.get("QCM_PORT", "8790"))
CONF = pathlib.Path.home() / ".config/achat-revente"
ACCES_DEFAUT = {"ouverts": ["blanc-00", "diag-01", "diag-02", "diag-03", "diag-04", "diag-05", "diag-06", "diag-07", "diag-08", "diag-09", "diag-10"], "maj": 0}
verrou = threading.Lock()


def supabase(method, chemin, corps=None, prefer=None):
    url = json.loads((CONF / "project.json").read_text())["url"] + "/rest/v1" + chemin
    cle = (CONF / "service-key").read_text().strip()
    h = {"apikey": cle, "Authorization": "Bearer " + cle, "Content-Type": "application/json"}
    if prefer:
        h["Prefer"] = prefer
    r = urllib.request.Request(url, method=method, headers=h, data=None if corps is None else json.dumps(corps).encode())
    with urllib.request.urlopen(r, timeout=30) as x:
        t = x.read()
        return json.loads(t) if t else None


def lire_local():
    try:
        with open(ETAT, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"tentatives": []}


def ecrire_local(etat):
    os.makedirs(DONNEES, exist_ok=True)
    tmp = ETAT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(etat, f, ensure_ascii=False)
    os.replace(tmp, ETAT)


class Gestion(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ICI, **k)

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def local(self):
        return self.client_address[0] in ("127.0.0.1", "::1", "::ffff:127.0.0.1")

    def json(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        chemin = urllib.parse.urlparse(self.path).path
        if chemin.startswith(("/donnees/", "/.git")) or chemin.endswith((".py", ".sql", ".rules")):
            return self.json(404, {"erreur": "introuvable"})
        if chemin.startswith(("/api/admin", "/admin")) and not self.local():
            return self.json(403, {"erreur": "page admin réservée à ce PC"})
        if chemin == "/api/admin":
            return self.admin()
        if chemin.startswith("/api/"):
            return self.json(404, {"erreur": "introuvable"})
        return super().do_GET()

    def admin(self):
        local = [t for t in lire_local().get("tentatives", []) if t.get("profil", "frere") == "frere"]
        try:
            lignes = supabase("GET", "/qcm_tentatives?select=data&order=created_at.desc&limit=5000")
            conf = supabase("GET", "/qcm_config?select=valeur&cle=eq.acces")
        except (urllib.error.URLError, OSError, ValueError) as e:
            return self.json(200, {"tentatives": local, "acces": ACCES_DEFAUT,
                                   "avertissement": f"Base en ligne injoignable ({e}) : seules les épreuves faites sur ce PC sont affichées."})
        en_ligne = [l["data"] for l in lignes]
        ids = {t.get("id") for t in en_ligne}
        return self.json(200, {"tentatives": en_ligne + [t for t in local if t.get("id") not in ids],
                               "acces": conf[0]["valeur"] if conf else ACCES_DEFAUT})

    def do_POST(self):
        if not self.local() or not self.path.startswith("/api/admin/"):
            return self.json(404, {"erreur": "introuvable"})
        try:
            n = min(int(self.headers.get("Content-Length", "0")), 1_000_000)
            corps = json.loads(self.rfile.read(n) or b"{}")
            if self.path == "/api/admin/acces":
                acces = {"ouverts": [str(x) for x in corps.get("ouverts", [])], "maj": int(time.time() * 1000)}
                supabase("POST", "/qcm_config", {"cle": "acces", "valeur": acces}, prefer="resolution=merge-duplicates")
                return self.json(200, {"acces": acces})
            if self.path == "/api/admin/supprimer":
                i = str(corps.get("id", ""))
                supabase("DELETE", "/qcm_tentatives?id=eq." + urllib.parse.quote(i))
                with verrou:
                    etat = lire_local()
                    if any(t.get("id") == i for t in etat.get("tentatives", [])):
                        etat["tentatives"] = [t for t in etat["tentatives"] if t.get("id") != i]
                        ecrire_local(etat)
                return self.json(200, {"ok": True})
        except urllib.error.HTTPError as e:
            return self.json(502, {"erreur": f"Supabase {e.code} : {e.read().decode()[:200]}"})
        except (urllib.error.URLError, OSError, ValueError) as e:
            return self.json(502, {"erreur": str(e)})
        return self.json(404, {"erreur": "introuvable"})


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Gestion)
    print(f"QCM Médecine : http://127.0.0.1:{PORT}/  ·  admin : http://127.0.0.1:{PORT}/admin.html")
    srv.serve_forever()
