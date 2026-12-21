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
const estOuvert = id => (acces.ouverts || []).includes(id);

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
  clearInterval(minuterie); minuterie = null; tCourante = null;
  const h = location.hash.replace(/^#\/?/, "").split("/");
  $("#nomEleve").textContent = ELEVE.nom;
  window.scrollTo(0, 0);
  if (h[0] === "passer") return pagePasser(h[1], decodeURIComponent(h[2] || "complet"));
  if (h[0] === "score") return pageScore(h[1]);
  return pageAccueil();
}
window.addEventListener("hashchange", route);

// ---------- accueil (élève) ----------
// Ordre conseillé : le test complet d'abord, puis les matières en alternance, la SVT plus souvent que les autres.
const ORDRE = `blanc-00 svt-01 phy-01 svt-02 chi-01 svt-03 mat-01 diag-01 svt-04 phy-02 svt-05 chi-02 mat-02 diag-02 svt-06 phy-03 svt-07 chi-03 mat-03 diag-03
  svt-08 phy-04 mat-04 diag-04 svt-09 chi-04 phy-05 diag-05 svt-10 mat-05 phy-06 diag-06 svt-11 chi-05 mat-06 diag-07 svt-12 phy-07 chi-06 mat-07 diag-08
  svt-13 phy-08 chi-07 mat-08 diag-09 diag-10`.split(/\s+/);
const dureeTxt = min => min < 60 ? min + " min" : Math.floor(min / 60) + " h" + (min % 60 ? " " + min % 60 : "");
// Boutons d'un test : un seul s'il a une matière, sinon « Tout » ou une partie au choix.
function boutonsTest(c) {
  const ts = etat.tentatives.filter(t => t.concours === c.id), lien = m => `#/passer/${c.id}/${m}`;
  const encours = m => ts.some(t => t.mode === m && !t.termine);
  if (c.matieres.length < 2) { const fini = ts.some(t => t.termine) && !encours("complet");
    return `<a class="btn${fini ? "" : " principal"}" href="${lien("complet")}">${encours("complet") ? "Reprendre" : fini ? "Refaire" : "Commencer"}</a>`; }
  const note = m => {
    const noms = questionsDuMode(c, m).map(x => x.nom);
    const t = ts.filter(t => t.termine && noms.every(n => questionsDuMode(c, t.mode).some(x => x.nom === n))).sort((a, b) => b.debut - a.debut)[0]; if (!t) return "";
    const l = (t.resultat || noter(t)).matieres.filter(x => noms.includes(x.nom)); return fr(Math.round(l.reduce((s, x) => s + x.sur20, 0) / l.length * 100) / 100) + "/20";
  };
  return `<div class="parties" role="group" aria-label="Choisir la matière">${[["complet", "Tout"], ["SVT", "SVT"], ["PC", "Physique-Chimie"], ["Maths", "Maths"]].filter(([m]) => questionsDuMode(c, m).length).map(([m, lib]) => {
    const n = note(m), e = encours(m);
    return `<a class="btn${n && !e ? "" : " principal"}" href="${lien(m)}">${lib}<small>${e ? "reprendre" : n ? "note : " + n : dureeTxt(dureeMode(c, m))}</small></a>`; }).join("")}</div>`;
}
const infosC = c => `${c.reponses.length} QCM · ${c.dureeMin < 60 ? c.dureeMin + " min" : c.dureeMin / 60 + " h"}${c.langue === "Français" ? "" : " · " + c.langue}`;
function pageAccueil() {
  const mesT = etat.tentatives;
  const groupes = [...MATIERES.map(m => [`Tests de ${m === "Maths" ? "maths" : m === "SVT" ? "SVT" : m.toLowerCase()}`, window.CONCOURS.filter(c => c.serie === m)]),
    ["Tests mélangés (les 4 matières)", window.CONCOURS.filter(c => c.id === "blanc-00" || c.diag)],
    ["Vrais concours (sujets officiels)", window.CONCOURS.filter(c => !c.blanc)],
    ["Concours blancs", window.CONCOURS.filter(c => c.blanc && !c.diag && !c.serie && c.id !== "blanc-00")]];
  const fait = c => testFait(c, mesT), commence = c => mesT.some(t => t.concours === c.id && !t.termine);
  const ouverts = window.CONCOURS.filter(c => estOuvert(c.id)), ordre = ORDRE.map(concoursParId).filter(c => c && estOuvert(c.id));
  const prochain = ouverts.find(commence) || ordre.find(c => !fait(c));
  vue.className = "";
  vue.innerHTML = `<h1>Bonjour ${echap(ELEVE.nom.split(" ")[0])}</h1>
  <p class="sous">Concours d'accès Médecine · Pharmacie · Dentaire. Le temps est limité comme le jour J. À la fin, tu vois ta note et le temps passé.</p>
  ${prochain ? `<div class="carte conseil"><div><div class="meta">${commence(prochain) ? "Test commencé, à terminer" : "Prochain test conseillé"} · ${ouverts.filter(fait).length}/${ouverts.length} faits</div>
    <h3>${echap(prochain.titre)}</h3><div class="meta">${infosC(prochain)}</div></div>${boutonsTest(prochain)}</div>` : ""}
  <div class="note-info"><b>Comment ça marche.</b> Clique ta réponse sous chaque question. Clique une 2e fois dessus pour l'effacer. Pas de points négatifs : ne laisse aucune case vide.
  <b>Si tu réponds sans savoir, clique « J'ai répondu au hasard »</b> : ta note ne change pas, et on saura quoi te faire réviser.
  Le drapeau ⚑ de la feuille réponse marque une question à revoir. Tu peux fermer la page : le test reprend où tu l'as laissé.
  <b>Tests mélangés et concours : tu choisis</b> de tout passer, ou seulement la SVT, la physique-chimie ou les maths.</div>
  ${groupes.filter(g => g[1].length).map(([titreG, liste]) => `<h2>${titreG}${liste.some(c => estOuvert(c.id)) ? ` <span class="meta">${liste.filter(fait).length}/${liste.length} faits</span>` : ""}</h2>
  <div class="grille">${liste.map(c => {
    const ouvert = estOuvert(c.id), encours = commence(c);
    const dernierT = mesT.filter(t => t.concours === c.id && t.termine).sort((a, b) => b.debut - a.debut)[0];
    const etatC = !ouvert ? `<span class="pastille">pas encore ouvert</span>` : encours ? `<span class="pastille att">en cours</span>`
      : dernierT && c.matieres.length > 1 ? `<span class="pastille ${fait(c) ? "ok\">fait" : "att\">commencé, reste des matières"}</span>`
      : dernierT ? `<span class="pastille ok">note : ${fr((dernierT.resultat || noter(dernierT)).sur20)}/20</span>` : `<span class="pastille att">à faire</span>`;
    return `<div class="carte${ouvert ? "" : " verrouille"}"${ouvert ? "" : ' aria-disabled="true"'}>
      <h3>${echap(c.titre)}</h3>
      <div class="meta">${infosC(c)}</div>
      <div class="pied">${etatC}${ouvert ? boutonsTest(c) : ""}</div>
    </div>`;
  }).join("")}</div>`).join("")}`;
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
  sauver(); tCourante = t;

  const mats = questionsDuMode(c, mode);
  const pagesDe = m => { const i = c.matieres.indexOf(m), fin = c.matieres[i + 1] ? c.matieres[i + 1].page - 1 : c.pages; const r = []; for (let k = m.page; k <= fin; k++) r.push(k); return r; };
  const pages = mode === "complet" ? Array.from({ length: c.pages }, (_, i) => i + 1) : mats.flatMap(pagesDe);

  vue.className = "epreuve-main";
  vue.innerHTML = `
  <div class="titre-mobile">${echap(c.titre)}</div>
  <div class="haut-epreuve">
    <b>${echap(c.titre)}</b>${mode === "complet" ? "" : ` <span class="pastille">${nomMode(mode)}</span>`}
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
    if (confirm(`Rendre la copie ? (${rep}/${n} questions répondues)`)) terminer(t, "rendue");
  };

  // Le chrono tourne (sans être affiché) quand la page est ouverte ; le travail réel exclut aussi l'inactivité.
  let dernier = Date.now(), inactif = false;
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
    if (Math.round(t.actifS) % 15 === 0) { t.maj = Date.now(); sauver(); }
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
function pageScore(id) {
  const t = etat.tentatives.find(x => x.id === id); if (!t || !t.termine) { location.hash = "#/"; return; }
  const c = concoursParId(t.concours), r = t.resultat || noter(t);
  vue.className = "";
  vue.innerHTML = `<h1>Ta note — ${echap(c.titre)}</h1>
  <p class="sous">${fmtDate(t.debut)}${t.mode === "complet" ? "" : " · " + nomMode(t.mode)}</p>
  <div class="carte"><div class="score-grand">${fr(r.sur20)} / 20</div>
    <div class="meta">${r.matieres.length > 1 ? `soit ${fr(r.total)} / ${r.totalSur} points · ` : ""}temps passé : ${fmtDuree(t.actifS)}</div>
    ${t.mode === "complet" && r.elimine ? `<p><span class="pastille ko">Note éliminatoire</span> une matière est sous ${c.eliminatoire}/20</p>` : ""}
    ${r.matieres.length > 1 ? `<div class="matieres">${r.matieres.map(m => `<div class="carte matiere"><div class="meta">${m.nom}</div><div class="note">${fr(m.sur20)}/20</div>
      <div class="barre-prog"><span style="width:${m.sur20 * 5}%;background:${m.elimine ? "var(--rouge)" : "var(--vert)"}"></span></div></div>`).join("")}</div>` : ""}
    <div class="actions"><a class="btn principal" href="#/">Retour aux épreuves</a></div>
  </div>
  <p class="meta" id="envoi" data-t="${t.id}" role="status" style="margin-top:14px"></p>`;
  afficherEnvoi();
}


// ---------- démarrage ----------
route();
planifierEnvoi();
lireAcces().then(() => { if (!location.hash.startsWith("#/passer")) route(); });
