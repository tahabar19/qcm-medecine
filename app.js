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
// Site ouvert dans plusieurs onglets : chacun reprend les copies faites dans l'autre.
window.addEventListener("storage", e => {
  if (e.key !== CLE || !e.newValue) return;
  const autre = JSON.parse(e.newValue);
  for (const t of autre.tentatives || []) {
    if (t.debut < CFG.depuis) continue;
    const i = etat.tentatives.findIndex(x => x.id === t.id);
    if (i < 0) etat.tentatives.push(t);
    else if (etat.tentatives[i] !== tCourante && (t.maj || 0) > (etat.tentatives[i].maj || 0)) etat.tentatives[i] = t;
  }
  for (const id in autre.envoye || {}) etat.envoye[id] = Math.max(etat.envoye[id] || 0, autre.envoye[id]);
  if (!tCourante && !location.hash.startsWith("#/score")) pageAccueil();
});
function sauver() { ecrireLocal(); planifierEnvoi(); }
// Tests rendus : ceux de cet appareil et ceux que la base connaît (passés sur un autre appareil).
function bilanTest(id) {
  const ici = etat.tentatives.filter(t => t.concours === id && t.termine).sort((a, b) => b.debut - a.debut)[0], base = (acces.faits || {})[id];
  const n = Math.max(passages(etat.tentatives, id), base ? base.n : 0); if (!n) return null;
  return ici && !(base && base.debut > ici.debut) ? { n, note: (ici.resultat || noter(ici)).sur20, tempsS: ici.actifS, reponses: ici.reponses, ...compteJustes(ici.resultat || noter(ici)) } : { ...base, n };
}
const estOuvert = id => etatAcces(acces, id, (bilanTest(id) || {}).n) === "ouvert";

// ---------- envoi vers la base (Supabase) ----------
const SB = CFG.supabase && CFG.supabase.url ? CFG.supabase : null;
let attenteEnvoi = null, envoiEnCours = false, echecEnvoi = false;
const aEnvoyer = t => !!SB && (etat.envoye[t.id] || 0) < (t.maj || 0);
function rpc(nom, corps, garder = false) {
  const body = JSON.stringify(corps);
  return fetch(`${SB.url}/rest/v1/rpc/${nom}`, { method: "POST", body, keepalive: garder && body.length < 60000,
    signal: AbortSignal.timeout ? AbortSignal.timeout(20000) : undefined,
    headers: { apikey: SB.cle, Authorization: "Bearer " + SB.cle, "Content-Type": "application/json" } })
    .then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); });
}
function planifierEnvoi(ms = 1500) { if (!SB) return; clearTimeout(attenteEnvoi); attenteEnvoi = setTimeout(envoyer, ms); }
// Un envoi à la fois. On retient la version envoyée : si la copie change pendant l'envoi, elle repart juste après.
async function envoyer() {
  if (!SB) return;
  if (envoiEnCours) return planifierEnvoi();
  clearTimeout(attenteEnvoi); envoiEnCours = true; echecEnvoi = false;
  for (const t of [...etat.tentatives]) {
    const version = t.maj;
    if (!aEnvoyer(t)) continue;
    try { await rpc("qcm_enregistrer", { t }); etat.envoye[t.id] = version; }
    catch (e) { echecEnvoi = true; console.warn("Envoi impossible pour l'instant, nouvel essai plus tard :", e); }
  }
  envoiEnCours = false; ecrireLocal(); afficherEnvoi();
  if (echecEnvoi) planifierEnvoi(5000); else if (etat.tentatives.some(aEnvoyer)) planifierEnvoi();
}
// Page fermée ou téléphone verrouillé : la copie part tout de suite.
function envoyerVite() { for (const t of etat.tentatives) if (aEnvoyer(t)) rpc("qcm_enregistrer", { t }, true).catch(() => {}); }
function afficherEnvoi() {
  const p = $("#envoi"), t = p && etat.tentatives.find(x => x.id === p.dataset.t); if (!t) return;
  p.textContent = !aEnvoyer(t) ? "Ta copie est enregistrée." : echecEnvoi
    ? "Pas de connexion : ta copie est gardée sur cet appareil. Elle partira toute seule quand tu rouvriras le site avec Internet."
    : "Envoi de ta copie… garde cette page ouverte un instant.";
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
  if (tCourante && !tCourante.termine) { journal(tCourante, "page-quittee"); sauver(); envoyer(); }  // retour à l'accueil sans rendre
  tCourante = null;
  const h = location.hash.replace(/^#\/?/, "").split("/");
  $("#nomEleve").textContent = ELEVE.nom;
  window.scrollTo(0, 0);
  if (h[0] === "passer") return pagePasser(h[1], decodeURIComponent(h[2] || "complet"));
  if (h[0] === "score") return pageScore(h[1]);
  if (h[0] === "correction") return pageCorrection(h[1]);
  return pageAccueil(h[0]);
}
window.addEventListener("hashchange", route);

// ---------- accueil (élève) ----------
// Ordre conseillé : le test complet d'abord, puis les matières en alternance, la SVT plus souvent que les autres.
const ORDRE = `blanc-00 svt-01 phy-01 svt-02 chi-01 svt-03 mat-01 diag-01 svt-04 phy-02 svt-05 chi-02 mat-02 diag-02 svt-06 phy-03 svt-07 chi-03 mat-03 diag-03
  svt-08 phy-04 mat-04 diag-04 svt-09 chi-04 phy-05 diag-05 svt-10 mat-05 phy-06 diag-06 svt-11 chi-05 mat-06 diag-07 svt-12 phy-07 chi-06 mat-07 diag-08
  svt-13 phy-08 chi-07 mat-08 diag-09 diag-10 diag-11 diag-12`.split(/\s+/);
function boutonTest(c) {
  const ts = etat.tentatives.filter(t => t.concours === c.id), encours = ts.some(t => !t.termine), fini = !!bilanTest(c.id);
  return `<a class="btn${fini && !encours ? "" : " principal"}" href="#/passer/${c.id}/complet">${encours ? "Reprendre" : fini ? "Refaire" : "Commencer"}</a>`;
}
function pageAccueil(choix) {
  const mesT = etat.tentatives;
  const fait = c => !!bilanTest(c.id), commence = c => mesT.some(t => t.concours === c.id && !t.termine);
  const ouverts = window.CONCOURS.filter(c => estOuvert(c.id)), ordre = ORDRE.map(concoursParId).filter(c => c && estOuvert(c.id));
  const prochain = ouverts.find(commence) || ordre.find(c => !fait(c)) || ordre[0];
  const actif = CHOIX.some(x => x[0] === choix) ? choix : "";
  const visible = c => etatAcces(acces, c.id, 0) !== "retire";
  const groupes = rubriques().filter(r => r[0] === actif).map(([, titre, l]) => [titre, l.filter(visible)]);
  const carte = c => {
    const ouvert = estOuvert(c.id), encours = commence(c);
    const dernierT = bilanTest(c.id);
    const etatC = !ouvert && !dernierT ? `<span class="pastille">${encours ? "commencé, fermé pour l'instant" : "pas encore ouvert"}</span>` : ouvert && encours ? `<span class="pastille att">en cours</span>`
      : dernierT ? `<span class="pastille ok">note : ${fr(dernierT.note)}/20</span>${dernierT.total ? ` <span class="meta">${dernierT.justes}/${dernierT.total} justes</span>` : ""}` : `<span class="pastille att">à faire</span>`;
    return `<div class="carte${ouvert ? "" : dernierT ? " passe" : " verrouille"}" data-test="${c.id}"${ouvert || dernierT ? "" : ' aria-disabled="true"'}>
      <h3>${echap(nomTest(c))}</h3>
      ${dernierT ? `<div class="meta">passé ${dernierT.n} fois · temps passé : ${fmtDuree(dernierT.tempsS)}</div>` : ""}
      <div class="pied">${etatC}${ouvert ? boutonTest(c) : correctionVisible(c.id) ? `<a class="btn" href="#/correction/${c.id}">${correctionVisible(c.id) === "corrige" ? "Voir la correction" : "Voir mes erreurs"}</a>` : ""}</div>
    </div>`;
  };
  vue.className = "";
  vue.innerHTML = `<h1>Bonjour ${echap(ELEVE.nom.split(" ")[0])}</h1>
  <p class="sous">Choisis un test complet ou une matière. Le temps est limité comme le jour J. À la fin, tu vois ta note et le temps passé.</p>
  <nav class="choix-matiere" aria-label="Choisir une matière">${CHOIX.filter(([id]) => rubriques().some(r => r[0] === id && r[2].some(visible))).map(([id, lib]) => { const l = testsDe(id).filter(c => visible(c) && (estOuvert(c.id) || fait(c)));
    return `<a class="carte" href="#/${id}"${id === actif ? ' aria-current="page"' : ""}><b>${lib}</b><span class="meta">${l.filter(fait).length}/${l.length} faits</span></a>`; }).join("")}</nav>
  ${groupes.filter(g => g[1].length).map(([titreG, liste]) => `<h2>${titreG}</h2><div class="grille">${liste.map(carte).join("")}</div>`).join("")}
  ${prochain && !actif ? `<div class="carte conseil"><div><div class="meta">${commence(prochain) ? "Test commencé, à terminer" : "Prochain test conseillé"} · ${window.CONCOURS.filter(fait).length}/${window.CONCOURS.filter(c => estOuvert(c.id) || fait(c)).length} faits</div>
    <h3>${echap(titreEleve(prochain))}</h3></div>${boutonTest(prochain)}</div>` : ""}
  ${actif ? "" : `<div class="note-info"><b>Comment ça marche.</b> Clique ta réponse sous chaque question. Clique une 2e fois dessus pour l'effacer. Pas de points négatifs : ne laisse aucune case vide.
  <b>Si tu réponds sans savoir, clique « J'ai répondu au hasard »</b> : ta note ne change pas, et on saura quoi te faire réviser.
  Le drapeau ⚑ de la feuille réponse marque une question à revoir. Tu peux fermer la page : le test reprend où tu l'as laissé.</div>`}`;
}

// ---------- passage ----------
let tCourante = null;
// Temps de travail réel : page visible, fenêtre active, et une action (clic, défilement, touche…) dans les 3 dernières minutes.
const INACTIF_MS = 3 * 60 * 1000;
let derniereAction = Date.now();
["click", "keydown", "scroll", "wheel", "touchstart", "mousemove"].forEach(ev =>
  document.addEventListener(ev, () => { derniereAction = Date.now(); }, { passive: true, capture: true }));
let enDialogue = false;  // la question « Rendre la copie ? » n'est pas une sortie
window.addEventListener("blur", () => { if (tCourante && !enDialogue && !document.hidden) { journal(tCourante, "fenetre-quittee"); sauver(); } });
window.addEventListener("focus", () => { derniereAction = Date.now(); if (tCourante && !enDialogue) { journal(tCourante, "fenetre-revenue"); sauver(); } });
function journal(t, type, extra = {}) { t.journal.push({ t: Date.now(), actif: Math.round(t.actifS), type, ...extra }); t.maj = Date.now(); }
document.addEventListener("visibilitychange", () => {
  if (tCourante) { journal(tCourante, document.hidden ? "page-quittee" : "page-revenue"); sauver(); }
  if (document.hidden) envoyerVite();
});
function pagePasser(id, mode) {
  const c = concoursParId(id); if (!c || !estOuvert(id)) { location.hash = "#/"; return; }
  if (!questionsDuMode(c, mode).length) { location.hash = "#/"; return; }
  let t = etat.tentatives.find(x => x.concours === id && x.mode === mode && !x.termine);
  if (!t) {
    t = { id: uid(), profil: ELEVE.id, concours: id, mode, debut: Date.now(), actifS: 0, reponses: {}, drapeaux: [], journal: [], termine: false,
          dureeS: dureeMode(c, mode) * 60 };
    etat.tentatives.push(t); journal(t, "debut", { concours: id, mode });
  } else journal(t, "reprise");
  t.appareil = appareilDe(navigator.userAgent, navigator.maxTouchPoints);
  if (!(t.appareils = t.appareils || []).includes(t.appareil)) t.appareils.push(t.appareil);
  sauver(); tCourante = t;

  const mats = questionsDuMode(c, mode);
  const pagesDe = m => { const i = c.matieres.indexOf(m), fin = c.matieres[i + 1] ? c.matieres[i + 1].page - 1 : c.pages; const r = []; for (let k = m.page; k <= fin; k++) r.push(k); return r; };
  const pages = mode === "complet" ? Array.from({ length: c.pages }, (_, i) => i + 1) : mats.flatMap(pagesDe);

  vue.className = "epreuve-main";
  vue.innerHTML = `
  <div class="titre-mobile">${echap(titreEleve(c))}</div>
  <div class="haut-epreuve">
    <b>${echap(titreEleve(c))}</b>${mode === "complet" ? "" : ` <span class="pastille">${nomMode(mode)}</span>`}
    ${mats.length > 1 ? `<div class="sauts">${mats.map(m => `<button class="btn" data-saut="${m.page}">${m.nom}</button>`).join("")}</div>` : ""}
    <div class="onglets-mobile"><button class="btn on" id="voirSujet">Sujet</button><button class="btn" id="voirFeuille">Feuille réponse</button></div>
    <button class="btn principal" id="rendre">Rendre<span class="long"> la copie</span></button>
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
    const b = e.target.closest("button[data-q], button[data-d], button[data-h]"); if (!b) return;
    if (b.dataset.h) {
      const q = +b.dataset.h, h = t.hasard = t.hasard || [], i = h.indexOf(q);
      if (i >= 0) h.splice(i, 1); else h.push(q);
      b.classList.toggle("on", i < 0); b.setAttribute("aria-pressed", i < 0); journal(t, "hasard", { q, on: i < 0 }); sauver(); return;
    }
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
    montrerFeuille(false);
    $("#page-" + b.dataset.saut).scrollIntoView({ behavior: "smooth" }); journal(t, "saut", { vers: b.textContent }); sauver();
  });
  const montrerFeuille = oui => { $("#zone").classList.toggle("voir-feuille", oui); $("#voirFeuille").classList.toggle("on", oui); $("#voirSujet").classList.toggle("on", !oui); };
  let hauteur = 0;  // sur téléphone : retrouver sa place dans le sujet après la feuille réponse
  $("#voirSujet").onclick = () => { if (!$("#zone").classList.contains("voir-feuille")) return; montrerFeuille(false); window.scrollTo(0, hauteur); };
  $("#voirFeuille").onclick = () => { if ($("#zone").classList.contains("voir-feuille")) return; hauteur = window.scrollY; montrerFeuille(true); window.scrollTo(0, 0); };
  $("#rendre").onclick = () => {
    const n = mats.reduce((s, m) => s + (m.a - m.de + 1), 0), rep = Object.keys(t.reponses).length;
    enDialogue = true; const oui = confirm(`Rendre la copie ? (${rep}/${n} questions répondues)`); setTimeout(() => { enDialogue = false; }, 500);
    if (oui) terminer(t, "rendue");
  };

  // Le chrono tourne (sans être affiché) quand la page est ouverte ; le travail réel exclut aussi l'inactivité.
  let dernier = Date.now(), dernierSignal = Date.now(), inactif = false;
  derniereAction = Date.now();
  const tic = () => {
    const now = Date.now(), dt = Math.min((now - dernier) / 1000, 5);  // appareil en veille : le temps d'absence ne compte pas
    dernier = now;
    if (!document.hidden) t.actifS += dt;
    const focus = typeof document.hasFocus === "function" ? document.hasFocus() : true;
    const calme = now - derniereAction >= INACTIF_MS;
    if (!document.hidden && focus && !calme) {
      t.travailS = (t.travailS || 0) + dt;
      if (inactif) { inactif = false; journal(t, "reprise-activite"); }
    } else if (!document.hidden && calme && !inactif) { inactif = true; journal(t, "inactif"); sauver(); }
    const reste = t.dureeS - t.actifS;
    // Signal toutes les 15 s tant que la page est à l'écran : l'admin voit que le test est en cours.
    if (!document.hidden && now - dernierSignal >= 15000) { dernierSignal = now; t.maj = now; sauver(); }
    if (reste <= 0) { alert("Temps écoulé ! La copie est ramassée."); terminer(t, "temps-ecoule"); }
  };
  tic(); minuterie = setInterval(tic, 1000);
}
function carteQuestion(c, k, t) {
  const q = c.questions[k - 1], m = c.matieres.find(x => k >= x.de && k <= x.a);
  return `${exoQ(q, k)}<div class="qcarte" id="page-${k}"><div class="qtete"><b>Q${k}</b> <span class="meta">${m ? m.nom : ""} · ${fr(pts(c, k))} pt</span></div>
    ${q.contexte ? `<div class="qcontexte">${texteQ(q.contexte)}</div>` : ""}${figureQ(q.fig)}<div class="qtexte">${texteQ(q.texte)}</div>
    ${q.choix.map((x, i) => `<button class="choix-t${t.reponses[k] === LETTRES[i] ? " pris" : ""}" data-q="${k}" data-l="${LETTRES[i]}"><b>${LETTRES[i]}</b> <span>${ligneQ(x)}</span></button>`).join("")}
    <button class="hasard${auHasard(t, k) ? " on" : ""}" data-h="${k}" aria-pressed="${auHasard(t, k)}">J'ai répondu au hasard</button></div>`;
}
function terminer(t, raison) {
  clearInterval(minuterie); minuterie = null;
  journal(t, "fin", { raison });
  t.termine = true; t.fin = Date.now(); t.resultat = noter(t); t.maj = Date.now();
  sauver(); envoyer(); tCourante = null;
  location.hash = "#/score/" + t.id;
}

// ---------- score (élève : la note seulement) ----------
// ---------- correction (seulement si l'admin l'a affichée, et jamais quand le test est rouvert) ----------
function correctionVisible(id) {
  const b = bilanTest(id); return b && b.reponses && !estOuvert(id) && etatAcces(acces, id, 0) !== "retire" ? correctionDe(acces, id) : "";
}
function pageCorrection(id) {
  const c = concoursParId(id), mode = c && correctionVisible(id); if (!mode) { location.hash = "#/"; return; }
  const b = bilanTest(id), rep = b.reponses, corrige = mode === "corrige";
  const questions = c.reponses.split ? c.reponses.split("") : c.reponses;
  const lignes = [...questions].map((bonne, i) => { const k = i + 1, r = rep[k] || ""; return { k, bonne, r, etatQ: !r ? "vide" : r === bonne ? "juste" : "faux" }; });
  const rates = lignes.filter(l => l.etatQ !== "juste").length, lib = { juste: ["juste", "ok"], faux: ["faux", "ko"], vide: ["pas répondu", "att"] };
  const carte = ({ k, bonne, r, etatQ }) => {
    const m = c.matieres.find(x => k >= x.de && k <= x.a), q = c.questions && c.questions[k - 1];
    const tete = `<div class="qtete"><b>Q${k}</b> <span class="meta">${m ? m.nom : ""}</span> <span class="pastille ${lib[etatQ][1]}">${lib[etatQ][0]}</span></div>`;
    if (!q) return `<div class="qcarte" data-etat="${etatQ}">${tete}<div>Ta réponse : <b>${r || "—"}</b>${corrige && etatQ !== "juste" ? ` · bonne réponse : <b>${bonne}</b>` : ""}</div></div>`;
    return `<div class="qcarte" data-etat="${etatQ}">${tete}${exoQ(q, k)}${q.contexte ? `<div class="qcontexte">${texteQ(q.contexte)}</div>` : ""}${figureQ(q.fig)}<div class="qtexte">${texteQ(q.texte)}</div>
      ${q.choix.map((x, i) => { const L = LETTRES[i], sien = r === L, bon = L === bonne && (corrige || sien);
        return `<div class="choix-c${bon ? " bon" : sien ? " mauvais" : ""}"><b>${L}</b> <span>${ligneQ(x)}</span>${sien || bon ? `<small>${[sien ? "ta réponse" : "", bon ? "bonne réponse" : "faux"].filter(Boolean).join(" · ")}</small>` : ""}</div>`; }).join("")}
      ${corrige && q.e ? `<div class="pourquoi"><b>Pourquoi :</b> ${texteQ(q.e)}</div>` : ""}</div>`;
  };
  vue.className = "";
  vue.innerHTML = `<p><a href="#/${choixDe(c)}">← Retour aux tests</a></p>
  <h1>${corrige ? "Correction" : "Tes erreurs"} — ${echap(titreEleve(c))}</h1>
  <p class="sous">${fr(b.note)}/20 · ${b.justes}/${b.total} questions justes</p>
  <div class="filtres" id="filtres"><button class="btn on" data-f="rates">À revoir (${rates})</button><button class="btn" data-f="tout">Toutes (${lignes.length})</button></div>
  <div id="corr" class="rates">${rates ? "" : `<div class="carte vide-etat tout-juste">Tout est juste, bravo !</div>`}${lignes.map(carte).join("")}</div>`;
  $("#filtres").onclick = e => { const x = e.target.closest("button"); if (!x) return;
    $("#filtres").querySelectorAll("button").forEach(y => y.classList.toggle("on", y === x)); $("#corr").classList.toggle("rates", x.dataset.f === "rates"); };
}

function pageScore(id) {
  const t = etat.tentatives.find(x => x.id === id); if (!t || !t.termine) { location.hash = "#/"; return; }
  const c = concoursParId(t.concours), r = t.resultat || noter(t);
  vue.className = "";
  vue.innerHTML = `<h1>Ta note — ${echap(titreEleve(c))}</h1>
  <p class="sous">${fmtDate(t.debut)}${t.mode === "complet" ? "" : " · " + nomMode(t.mode)}</p>
  <div class="carte"><div class="score-grand">${fr(r.sur20)} / 20</div>
    <div class="meta">${r.matieres.length > 1 ? `soit ${fr(r.total)} / ${r.totalSur} points · ` : ""}temps passé : ${fmtDuree(t.actifS)}</div>
    <p class="justes"><b>${compteJustes(r).justes}/${compteJustes(r).total}</b> questions justes</p>
    ${t.mode === "complet" && r.elimine ? `<p><span class="pastille ko">Note éliminatoire</span> une matière est sous ${c.eliminatoire}/20</p>` : ""}
    ${r.matieres.length > 1 ? `<div class="matieres">${r.matieres.map(m => `<div class="carte matiere"><div class="meta">${m.nom}</div><div class="note">${fr(m.sur20)}/20</div><div class="meta">${m.justes}/${m.justes + m.faux + m.vides} justes</div>
      <div class="barre-prog"><span style="width:${m.sur20 * 5}%;background:${m.elimine ? "var(--rouge)" : "var(--vert)"}"></span></div></div>`).join("")}</div>` : ""}
    <div class="actions"><a class="btn principal" href="#/">Retour aux épreuves</a></div>
  </div>
  <p class="meta" id="envoi" data-t="${t.id}" role="status" style="margin-top:14px"></p>`;
  afficherEnvoi();
}


// ---------- démarrage ----------
route();
planifierEnvoi();
const surAccueil = () => !/^#\/(passer|score)/.test(location.hash);
lireAcces().then(() => { if (!location.hash.startsWith("#/passer")) route(); });
// De retour sur l'accueil ou sur la page : relire ce que l'admin a ouvert, grisé ou retiré.
// Nouvelle version du site publiée : on la charge, mais seulement hors d'un test (jamais pendant une épreuve).
const MA_VERSION = (document.querySelector('script[src*="app.js"]')?.getAttribute("src") || "").split("v=")[1];
let derniereVerif = 0;
async function verifierVersion() {
  if (!MA_VERSION || Date.now() - derniereVerif < 30000) return false; derniereVerif = Date.now();
  try {
    const h = await (await fetch("index.html?t=" + Date.now(), { cache: "no-store" })).text(), v = (/app\.js\?v=([\w]+)/.exec(h) || [])[1];
    if (v && v !== MA_VERSION && surAccueil() && !tCourante) { location.reload(); return true; }
  } catch { /* hors ligne : on garde la version actuelle */ }
  return false;
}
async function relireAcces() {
  if (document.hidden || !surAccueil()) return;
  if (await verifierVersion()) return;
  const etatA = () => JSON.stringify([acces.ouverts, acces.faits]), avant = etatA(); await lireAcces();
  if (etatA() !== avant && surAccueil()) route();
}
document.addEventListener("visibilitychange", relireAcces);
window.addEventListener("hashchange", relireAcces);
