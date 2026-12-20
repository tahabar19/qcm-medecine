"use strict";
/* Outils communs au site de l'élève (app.js) et à la page admin locale (admin.js) :
   notes, formats, bilan par chapitre, journal, graphique. */

const CFG = window.CONFIG || {};
const LETTRES = ["A", "B", "C", "D", "E"];
const MATIERES = ["SVT", "Physique", "Chimie", "Maths"];
const ELEVE = { id: "frere", nom: CFG.eleve || "Élève" };
const $ = (s, r = document) => r.querySelector(s);
const vue = $("#vue");

const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const concoursParId = id => window.CONCOURS.find(c => c.id === id);
const echap = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
function questionsDuMode(c, mode) {
  if (mode === "complet") return c.matieres;
  return c.matieres.filter(m => m.nom === mode);
}
function pts(c, q) { return c.points ? c.points[q - 1] : 1; }
function noter(t) {
  const c = concoursParId(t.concours);
  const mats = questionsDuMode(c, t.mode).map(m => {
    let obtenu = 0, total = 0, justes = 0, faux = 0, vides = 0;
    for (let q = m.de; q <= m.a; q++) {
      const p = pts(c, q); total += p;
      const r = t.reponses[q];
      if (!r) vides++;
      else if (r === c.reponses[q - 1]) { justes++; obtenu += p; }
      else faux++;
    }
    const sur20 = Math.round((obtenu / total) * 20 * 100) / 100;
    return { nom: m.nom, obtenu, total, sur20, justes, faux, vides, elimine: sur20 < c.eliminatoire };
  });
  const totalSur = mats.length * 20;
  const total = Math.round(mats.reduce((s, m) => s + m.sur20, 0) * 100) / 100;
  return { matieres: mats, total, totalSur, sur20: Math.round((total / totalSur) * 20 * 100) / 100,
           elimine: t.mode === "complet" && mats.some(m => m.elimine) };
}
const fmtDuree = s => { s = Math.max(0, Math.round(s)); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
  return (h ? h + "h" + String(m).padStart(2, "0") : m) + "min" + (h ? "" : " " + String(x).padStart(2, "0") + "s"); };
const fmtChrono = s => { s = Math.max(0, Math.ceil(s)); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
  return (h ? h + ":" : "") + String(m).padStart(2, "0") + ":" + String(x).padStart(2, "0"); };
const fmtDate = ms => new Date(ms).toLocaleString("fr-FR", { day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" });
const nomMode = m => m === "complet" ? "Épreuve complète" : "Entraînement " + m;
const tempsReel = t => t.travailS !== undefined ? t.travailS : (t.actifS || 0);  // travail réel (anciennes copies : chrono)
const jourDe = ms => { const d = new Date(ms); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

// ---------- bilan par chapitre (concours blancs : chaque question porte son chapitre) ----------
function niveauChap(x) {
  if (!x.n) return ["pas encore testé", ""];
  if (x.n < 2) return [x.pct ? "à confirmer (1/1)" : "à confirmer (0/1)", ""];
  if (x.pct >= 75) return ["acquis", "ok"];
  if (x.pct >= 50) return ["fragile", "att"];
  return ["lacune", "ko"];
}
function bilanChapitres(tentatives) {
  const b = {};
  for (const t of tentatives) {
    if (!t.termine) continue;
    const c = concoursParId(t.concours); if (!c || !c.questions) continue;
    for (const m of questionsDuMode(c, t.mode)) for (let q = m.de; q <= m.a; q++) {
      const ch = c.questions[q - 1].chapitre; if (!ch) continue;
      const x = b[m.nom + "|" + ch] = b[m.nom + "|" + ch] || { matiere: m.nom, chapitre: ch, n: 0, justes: 0, vides: 0 };
      const r = t.reponses[q];
      x.n++;
      if (!r) x.vides++; else if (r === c.reponses[q - 1]) x.justes++;
    }
  }
  return Object.values(b).map(x => ({ ...x, pct: Math.round(x.justes / x.n * 100) }));
}
function tableauChapitres(bilan, avecNonTestes) {
  const couleur = { ok: "vert", att: "orange", ko: "rouge", "": "doux" };
  return `<div class="chapitres">${MATIERES.map(mn => {
    let lignes = bilan.filter(x => x.matiere === mn).sort((a, b) => a.pct - b.pct || b.n - a.n);
    if (avecNonTestes && window.CHAPITRES) lignes = lignes.concat((window.CHAPITRES[mn] || [])
      .filter(ch => !lignes.some(x => x.chapitre === ch)).map(ch => ({ matiere: mn, chapitre: ch, n: 0 })));
    if (!lignes.length) return "";
    return `<div class="carte"><h3>${mn}</h3><table class="tab-chap">${lignes.map(x => { const [lib, cl] = niveauChap(x);
      return `<tr><td>${echap(x.chapitre)}</td><td class="num">${x.n ? `${x.justes}/${x.n}` : "—"}</td>
        <td class="jauge">${x.n ? `<div class="barre-prog"><span style="width:${Math.max(x.pct, 3)}%;background:var(--${couleur[cl]})"></span></div>` : ""}</td>
        <td><span class="pastille ${cl}">${lib}</span></td></tr>`; }).join("")}</table></div>`;
  }).join("")}</div>`;
}

// ---------- bilan par type de question (tests de niveau) ----------
const TYPES_Q = { cours: "Connaissance du cours", application: "Application directe (calcul, formule)", document: "Exploitation d'un document (tableau, courbe, expérience)",
  "piège": "Pièges et erreurs classiques", raisonnement: "Raisonnement en plusieurs étapes" };
function bilanTypes(tentatives) {
  const b = {};
  for (const t of tentatives) {
    if (!t.termine) continue;
    const c = concoursParId(t.concours); if (!c || !c.questions) continue;
    for (const m of questionsDuMode(c, t.mode)) for (let q = m.de; q <= m.a; q++) {
      const ty = c.questions[q - 1].type; if (!ty) continue;
      const x = b[ty] = b[ty] || { type: ty, n: 0, justes: 0, parMat: {} };
      const pm = x.parMat[m.nom] = x.parMat[m.nom] || { n: 0, justes: 0 };
      const ok = t.reponses[q] === c.reponses[q - 1];
      x.n++; pm.n++; if (ok) { x.justes++; pm.justes++; }
    }
  }
  return Object.keys(TYPES_Q).filter(k => b[k]).map(k => ({ ...b[k], pct: Math.round(b[k].justes / b[k].n * 100) }));
}
function tableauTypes(bil) {
  const coul = p => p >= 75 ? "vert" : p >= 50 ? "orange" : "rouge";
  return `<div class="scroll"><table class="tab-chap"><thead><tr><th>Type de question</th><th>Total</th><th></th>${MATIERES.map(m => `<th>${m}</th>`).join("")}</tr></thead><tbody>
  ${bil.map(x => `<tr><td>${TYPES_Q[x.type]}</td><td class="num">${x.justes}/${x.n} · <b>${x.pct} %</b></td>
    <td class="jauge"><div class="barre-prog"><span style="width:${Math.max(x.pct, 3)}%;background:var(--${coul(x.pct)})"></span></div></td>
    ${MATIERES.map(m => { const pm = x.parMat[m]; return `<td class="num">${pm ? `<span style="color:var(--${coul(pm.justes / pm.n * 100)})">${pm.justes}/${pm.n}</span>` : "—"}</td>`; }).join("")}</tr>`).join("")}
  </tbody></table></div>`;
}

// ---------- journal d'une épreuve ----------
function analyseJournal(t) {
  const par = {};
  for (const e of t.journal) if (e.q && (e.type === "choix" || e.type === "efface")) {
    const x = par[e.q] || (par[e.q] = { premier: null, changements: 0 });
    if (e.type === "choix" && x.premier === null) x.premier = e.actif; else x.changements++;
  }
  return par;
}
function texteJournal(t) {
  return t.journal.map(e => {
    const h = new Date(e.t).toLocaleTimeString("fr-FR"), ch = "[" + fmtChrono(e.actif) + "]";
    const txt = { debut: "Début de l'épreuve", reprise: "Reprise de l'épreuve", "page-quittee": "A quitté la page", "page-revenue": "Est revenu sur la page",
      choix: `Q${e.q} : ${e.de ? e.de + " → " : ""}${e.a}`, efface: `Q${e.q} : réponse ${e.de} effacée`, drapeau: `Q${e.q} : ${e.on ? "marquée à revoir" : "plus à revoir"}`,
      saut: `Aller à ${e.vers}`, inactif: "Plus aucune action depuis 3 min (inactif)", "reprise-activite": "Reprise de l'activité",
      "fenetre-quittee": "A changé de fenêtre ou d'application", "fenetre-revenue": "Est revenu sur la fenêtre", fin: e.raison === "temps-ecoule" ? "Fin : temps écoulé" : "Fin : copie rendue" }[e.type] || e.type;
    return `${h} ${ch} ${txt}`;
  }).join("\n");
}

// ---------- graphique des notes ----------
function graphique(points, max) {
  if (points.length < 1) return `<div class="vide-etat">Le graphique apparaîtra après la première épreuve complète.</div>`;
  const W = 700, H = 220, g = 36, n = points.length;
  const x = i => g + (n === 1 ? (W - 2 * g) / 2 : i * (W - 2 * g) / (n - 1)), y = v => H - 28 - v / max * (H - 50);
  const couleurs = { total: "#157a4f", SVT: "#1f5fbf", Physique: "#b7791f", Chimie: "#8e44ad", Maths: "#c0392b" };
  const series = [{ cle: "total", val: p => p.total / p.totalSur * 20 }].concat(MATIERES.map(m => ({ cle: m, val: p => (p.matieres.find(z => z.nom === m) || {}).sur20 })));
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Évolution des notes">`;
  for (let v = 0; v <= 20; v += 5) s += `<line x1="${g}" x2="${W - g}" y1="${y(v)}" y2="${y(v)}" stroke="#e3e6ec"/><text x="4" y="${y(v) + 4}" font-size="11" fill="#667085">${v}</text>`;
  for (const se of series) {
    const pts2 = points.map((p, i) => [x(i), y(se.val(p) || 0)]);
    const w = se.cle === "total" ? 3 : 1.5;
    s += `<polyline fill="none" stroke="${couleurs[se.cle]}" stroke-width="${w}" points="${pts2.map(q => q.join(",")).join(" ")}"/>`;
    s += pts2.map(q => `<circle cx="${q[0]}" cy="${q[1]}" r="${w + 1}" fill="${couleurs[se.cle]}"/>`).join("");
  }
  points.forEach((p, i) => s += `<text x="${x(i)}" y="${H - 8}" font-size="10.5" fill="#667085" text-anchor="middle">${new Date(p.date).toLocaleDateString("fr-FR", { day: "2-digit", month: "2-digit" })}</text>`);
  s += `</svg><div class="meta" style="display:flex;gap:12px;flex-wrap:wrap">${Object.entries(couleurs).map(([k, c]) => `<span><span style="display:inline-block;width:10px;height:10px;background:${c};border-radius:2px"></span> ${k === "total" ? "Moyenne /20" : k}</span>`).join("")}</div>`;
  return s;
}
