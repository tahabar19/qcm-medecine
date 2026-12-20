"use strict";
/* QCM Médecine — site de l'élève : il passe les épreuves ouvertes pour lui et ne voit que sa note.
   Ses copies sont gardées dans le navigateur et envoyées dans la base Supabase (fonction qcm_enregistrer,
   qui ne peut qu'écrire). Le détail des résultats se lit sur la page admin, en local sur le PC (admin.html). */

const CLE = "qcm-medecine-v1";
const OUVERTS_DEFAUT = CFG.ouverts || ["blanc-00"];

// ---------- stockage local ----------
function charger() {
  try { return JSON.parse(localStorage.getItem(CLE)) || {}; } catch { return {}; }
}
let etat = charger();
etat.tentatives = etat.tentatives || [];
etat.envoye = etat.envoye || {};
if (CFG.depuis) etat.tentatives = etat.tentatives.filter(t => t.debut >= CFG.depuis);  // remise à zéro
let acces = etat.acces || { ouverts: OUVERTS_DEFAUT, maj: 0 };
function ecrireLocal() { try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch {} }
function sauver() { ecrireLocal(); planifierEnvoi(); }
const estOuvert = id => (acces.ouverts || []).includes(id);

// ---------- envoi vers la base (Supabase) ----------
const SB = CFG.supabase && CFG.supabase.url ? CFG.supabase : null;
let attenteEnvoi = null;
function rpc(nom, corps) {
  return fetch(`${SB.url}/rest/v1/rpc/${nom}`, { method: "POST", body: JSON.stringify(corps),
    headers: { apikey: SB.cle, Authorization: "Bearer " + SB.cle, "Content-Type": "application/json" } })
    .then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); });
}
function planifierEnvoi() { if (!SB) return; clearTimeout(attenteEnvoi); attenteEnvoi = setTimeout(envoyer, 1500); }
async function envoyer() {
  for (const t of etat.tentatives) {
    if ((etat.envoye[t.id] || 0) >= (t.maj || 0)) continue;
    try { await rpc("qcm_enregistrer", { t }); etat.envoye[t.id] = t.maj; }
    catch (e) { console.warn("Envoi impossible pour l'instant, nouvel essai plus tard :", e); planifierEnvoi(); break; }
  }
  ecrireLocal();
}
async function lireAcces() {
  if (!SB) return;
  try { const a = await rpc("qcm_acces", {}); if (a && Array.isArray(a.ouverts)) { acces = a; etat.acces = a; ecrireLocal(); } }
  catch (e) { console.warn("Accès non lus :", e); }
}

// ---------- routeur ----------
let minuterie = null;
function route() {
  clearInterval(minuterie); minuterie = null;
  document.removeEventListener("visibilitychange", surVisibilite);
  const h = location.hash.replace(/^#\/?/, "").split("/");
  $("#nomEleve").textContent = ELEVE.nom;
  window.scrollTo(0, 0);
  if (h[0] === "passer") return pagePasser(h[1], decodeURIComponent(h[2] || "complet"));
  if (h[0] === "score") return pageScore(h[1]);
  return pageAccueil();
}
window.addEventListener("hashchange", route);

// ---------- accueil (élève) ----------
function pageAccueil() {
  const mesT = etat.tentatives;
  const groupes = [["Tests de niveau", window.CONCOURS.filter(c => c.id === "blanc-00" || c.diag)],
    ["Vrais concours (sujets officiels)", window.CONCOURS.filter(c => !c.blanc)],
    ["Concours blancs", window.CONCOURS.filter(c => c.blanc && !c.diag && c.id !== "blanc-00")]];
  vue.className = "";
  vue.innerHTML = `<h1>Bonjour ${echap(ELEVE.nom.split(" ")[0])}</h1>
  <p class="sous">Concours d'accès Médecine · Pharmacie · Dentaire. Le temps est limité comme le jour J. À la fin, tu vois ta note et le temps passé.</p>
  ${groupes.filter(g => g[1].length).map(([titreG, liste]) => `<h2>${titreG}</h2>
  <div class="grille">${liste.map(c => {
    const ouvert = estOuvert(c.id);
    const faits = mesT.filter(t => t.concours === c.id && t.termine).sort((a, b) => b.debut - a.debut);
    const enCours = mesT.find(t => t.concours === c.id && !t.termine);
    const dernier = faits[0] ? (faits[0].resultat || noter(faits[0])) : null;
    return `<div class="carte${ouvert ? "" : " verrouille"}"${ouvert ? "" : ' aria-disabled="true"'}>
      <h3>${echap(c.titre)}</h3>
      <div class="meta">${c.reponses.length} QCM · ${c.dureeMin < 60 ? c.dureeMin + " min" : c.dureeMin / 60 + "h"} · ${c.langue}</div>
      <div style="margin-top:8px">${!ouvert ? `<span class="pastille">pas encore ouvert</span>` :
        dernier ? `<span class="pastille ok">dernière note : ${dernier.sur20}/20</span>` : `<span class="pastille att">à faire</span>`}
        ${ouvert && enCours ? ` <span class="pastille att">en cours</span>` : ""}</div>
      ${ouvert ? `<div class="actions"><a class="btn principal" href="#/passer/${c.id}/complet">${enCours && enCours.mode === "complet" ? "Reprendre" : faits.length ? "Refaire" : "Commencer"} l'épreuve</a></div>` : ""}
    </div>`;
  }).join("")}</div>`).join("")}
  <h2>Comment ça marche</h2>
  <div class="note-info">Lis chaque question et clique ta réponse (ou utilise la feuille réponse à droite ; sur téléphone : bouton « Feuille réponse »).
  Clique une 2e fois sur une lettre pour l'effacer, ⚑ pour marquer une question à revoir.
  Tu peux fermer la page : l'épreuve reprend où tu l'as laissée. Pas de points négatifs : ne laisse aucune case vide.</div>`;
}

// ---------- passage ----------
let tCourante = null;
// Temps de travail réel : page visible, fenêtre active, et une action (clic, défilement, touche…) dans les 3 dernières minutes.
const INACTIF_MS = 3 * 60 * 1000;
let derniereAction = Date.now();
["click", "keydown", "scroll", "wheel", "touchstart", "mousemove"].forEach(ev =>
  document.addEventListener(ev, () => { derniereAction = Date.now(); }, { passive: true, capture: true }));
window.addEventListener("blur", () => { if (tCourante && !document.hidden) { journal(tCourante, "fenetre-quittee"); sauver(); } });
window.addEventListener("focus", () => { derniereAction = Date.now(); if (tCourante) { journal(tCourante, "fenetre-revenue"); sauver(); } });
function journal(t, type, extra = {}) { t.journal.push({ t: Date.now(), actif: Math.round(t.actifS), type, ...extra }); t.maj = Date.now(); }
function surVisibilite() {
  if (!tCourante) return;
  journal(tCourante, document.hidden ? "page-quittee" : "page-revenue"); sauver();
}
function pagePasser(id, mode) {
  const c = concoursParId(id); if (!c || !estOuvert(id)) { location.hash = "#/"; return; }
  let t = etat.tentatives.find(x => x.concours === id && x.mode === mode && !x.termine);
  if (!t) {
    t = { id: uid(), profil: ELEVE.id, concours: id, mode, debut: Date.now(), actifS: 0, reponses: {}, drapeaux: [], journal: [], termine: false,
          dureeS: (mode === "complet" ? c.dureeMin : Math.round(c.dureeMin / 4)) * 60 };
    etat.tentatives.push(t); journal(t, "debut", { concours: id, mode });
  } else journal(t, "reprise");
  sauver(); tCourante = t;

  const mats = questionsDuMode(c, mode);
  const pagesDe = m => { const i = c.matieres.indexOf(m), fin = c.matieres[i + 1] ? c.matieres[i + 1].page - 1 : c.pages; const r = []; for (let k = m.page; k <= fin; k++) r.push(k); return r; };
  const pages = mode === "complet" ? Array.from({ length: c.pages }, (_, i) => i + 1) : pagesDe(mats[0]);

  vue.className = "epreuve-main";
  vue.innerHTML = `
  <div class="haut-epreuve">
    <b>${echap(c.titre)}</b> <span class="pastille">${nomMode(mode)}</span>
    ${mode === "complet" ? `<div class="sauts">${c.matieres.map(m => `<button class="btn" data-saut="${m.page}">${m.nom}</button>`).join("")}</div>` : ""}
    <div class="onglets-mobile"><button class="btn" id="voirSujet">Sujet</button><button class="btn" id="voirFeuille">Feuille réponse</button></div>
    <button class="btn principal" id="rendre" style="margin-left:auto">Rendre la copie</button>
  </div>
  <div class="epreuve" id="zone">
    <div class="sujet" id="sujet">${c.questions ? pages.map(k => carteQuestion(c, k, t)).join("") :
      pages.map(k => `<img id="page-${k}" loading="lazy" src="${c.dossier}/page-${String(k).padStart(2, "0")}.jpg" alt="Page ${k}"><div class="num-page">page ${k}/${c.pages}</div>`).join("")}</div>
    <div class="feuille" id="feuille"></div>
  </div>`;

  const dessinerFeuille = () => {
    const n = mats.reduce((s, m) => s + (m.a - m.de + 1), 0);
    const rep = mats.reduce((s, m) => { for (let q = m.de; q <= m.a; q++) if (t.reponses[q]) s++; return s; }, 0);
    $("#feuille").innerHTML = `<div class="resume-feuille">${rep}/${n} répondues · ${t.drapeaux.length} à revoir ⚑</div>` +
      mats.map(m => `<h4>${m.nom} · Q${m.de}–Q${m.a}</h4>` + Array.from({ length: m.a - m.de + 1 }, (_, i) => {
        const q = m.de + i;
        return `<div class="ligne-q"><span class="n">Q${q}</span>${LETTRES.map(L => `<button class="choix${t.reponses[q] === L ? " pris" : ""}" data-q="${q}" data-l="${L}">${L}</button>`).join("")}
          <button class="drapeau${t.drapeaux.includes(q) ? " on" : ""}" data-d="${q}" title="À revoir">⚑</button></div>`;
      }).join("")).join("");
  };
  dessinerFeuille();

  const surClic = e => {
    const b = e.target.closest("button[data-q], button[data-d]"); if (!b) return;
    if (b.dataset.d) {
      const q = +b.dataset.d, i = t.drapeaux.indexOf(q);
      if (i >= 0) t.drapeaux.splice(i, 1); else t.drapeaux.push(q);
      journal(t, "drapeau", { q, on: i < 0 });
    } else {
      const q = +b.dataset.q, L = b.dataset.l, avant = t.reponses[q] || null;
      if (avant === L) { delete t.reponses[q]; journal(t, "efface", { q, de: avant }); }
      else { t.reponses[q] = L; journal(t, "choix", { q, de: avant, a: L }); }
    }
    sauver(); const y = $("#feuille").scrollTop; dessinerFeuille(); $("#feuille").scrollTop = y;
    if (c.questions) vue.querySelectorAll(".qcarte .choix-t").forEach(x => x.classList.toggle("pris", t.reponses[x.dataset.q] === x.dataset.l));
  };
  $("#feuille").onclick = surClic;
  if (c.questions) $("#sujet").onclick = surClic;
  vue.querySelectorAll("[data-saut]").forEach(b => b.onclick = () => {
    $("#zone").classList.remove("voir-feuille");
    $("#page-" + b.dataset.saut).scrollIntoView({ behavior: "smooth" }); journal(t, "saut", { vers: b.textContent }); sauver();
  });
  $("#voirSujet").onclick = () => $("#zone").classList.remove("voir-feuille");
  $("#voirFeuille").onclick = () => $("#zone").classList.add("voir-feuille");
  $("#rendre").onclick = () => {
    const n = mats.reduce((s, m) => s + (m.a - m.de + 1), 0), rep = Object.keys(t.reponses).length;
    if (confirm(`Rendre la copie ? (${rep}/${n} questions répondues)`)) terminer(t, "rendue");
  };

  // Le chrono tourne (sans être affiché) quand la page est ouverte ; le travail réel exclut aussi l'inactivité.
  let dernier = Date.now(), inactif = false;
  derniereAction = Date.now();
  const tic = () => {
    const now = Date.now(), dt = (now - dernier) / 1000;
    dernier = now;
    if (!document.hidden) t.actifS += dt;
    const focus = typeof document.hasFocus === "function" ? document.hasFocus() : true;
    const calme = now - derniereAction >= INACTIF_MS;
    if (!document.hidden && focus && !calme) {
      t.travailS = (t.travailS || 0) + dt;
      if (inactif) { inactif = false; journal(t, "reprise-activite"); }
    } else if (!document.hidden && calme && !inactif) { inactif = true; journal(t, "inactif"); sauver(); }
    const reste = t.dureeS - t.actifS;
    if (Math.round(t.actifS) % 15 === 0) { t.maj = Date.now(); sauver(); }
    if (reste <= 0) { alert("Temps écoulé ! La copie est ramassée."); terminer(t, "temps-ecoule"); }
  };
  tic(); minuterie = setInterval(tic, 1000);
  document.addEventListener("visibilitychange", surVisibilite);
}
function carteQuestion(c, k, t) {
  const q = c.questions[k - 1], m = c.matieres.find(x => k >= x.de && k <= x.a);
  return `<div class="qcarte" id="page-${k}"><div class="qtete"><b>Q${k}</b> <span class="meta">${m ? m.nom : ""} · ${pts(c, k)} pt</span></div>
    ${q.contexte ? `<div class="qcontexte">${echap(q.contexte)}</div>` : ""}<div class="qtexte">${echap(q.texte)}</div>
    ${q.choix.map((x, i) => `<button class="choix-t${t.reponses[k] === LETTRES[i] ? " pris" : ""}" data-q="${k}" data-l="${LETTRES[i]}"><b>${LETTRES[i]}</b> ${echap(x)}</button>`).join("")}</div>`;
}
function terminer(t, raison) {
  clearInterval(minuterie); minuterie = null;
  journal(t, "fin", { raison });
  t.termine = true; t.fin = Date.now(); t.resultat = noter(t); t.maj = Date.now();
  sauver(); tCourante = null;
  location.hash = "#/score/" + t.id;
}

// ---------- score (élève : la note seulement) ----------
function pageScore(id) {
  const t = etat.tentatives.find(x => x.id === id); if (!t || !t.termine) { location.hash = "#/"; return; }
  const c = concoursParId(t.concours), r = t.resultat || noter(t);
  vue.className = "";
  vue.innerHTML = `<h1>Ta note — ${echap(c.titre)}</h1>
  <p class="sous">${fmtDate(t.debut)} · ${nomMode(t.mode)}</p>
  <div class="carte"><div class="score-grand">${r.sur20} / 20</div>
    <div class="meta">soit ${r.total} / ${r.totalSur} points · temps passé : ${fmtDuree(t.actifS)}</div>
    ${t.mode === "complet" && r.elimine ? `<p><span class="pastille ko">Note éliminatoire</span> une matière est sous ${c.eliminatoire}/20</p>` : ""}
    <div class="matieres">${r.matieres.map(m => `<div class="carte matiere"><div class="meta">${m.nom}</div><div class="note">${m.sur20}/20</div>
      <div class="barre-prog"><span style="width:${m.sur20 * 5}%;background:${m.elimine ? "var(--rouge)" : "var(--vert)"}"></span></div></div>`).join("")}</div>
    <div class="actions"><a class="btn principal" href="#/">Retour aux épreuves</a></div>
  </div>
  <p class="meta" style="margin-top:14px">Ta copie est enregistrée.</p>`;
}


// ---------- démarrage ----------
route();
planifierEnvoi();
lireAcces().then(() => { if (!location.hash.startsWith("#/passer")) route(); });
