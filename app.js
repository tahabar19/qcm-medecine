"use strict";
/* QCM Médecine.
   Côté élève (#/…) : il passe les épreuves ouvertes pour lui et ne voit que son score.
   Côté admin (#/admin) : résultats détaillés, temps passé, progression, erreurs, lacunes par chapitre, ouverture des épreuves.
   Stockage : navigateur (localStorage) + Firebase si config.js le renseigne, sinon le serveur du PC (serveur.py). */

const CFG = window.CONFIG || {};
const CLE = "qcm-medecine-v1";
const LETTRES = ["A", "B", "C", "D", "E"];
const $ = (s, r = document) => r.querySelector(s);
const vue = $("#vue");
const ELEVE = { id: "frere", nom: CFG.eleve || "Élève" };
const OUVERTS_DEFAUT = CFG.ouverts || ["blanc-00"];

// ---------- stockage local (navigateur de l'élève) ----------
function charger() {
  try { return JSON.parse(localStorage.getItem(CLE)) || {}; } catch { return {}; }
}
let etat = charger();
etat.tentatives = etat.tentatives || [];
etat.supprimees = etat.supprimees || [];
etat.envoye = etat.envoye || {};
let acces = etat.acces || { ouverts: OUVERTS_DEFAUT, maj: 0 };
function ecrireLocal() { try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch {} }
function sauver() { ecrireLocal(); planifierSynchro(); }
function fusionnerLocal(d) {
  for (const t of d.tentatives || []) {
    const l = etat.tentatives.find(x => x.id === t.id);
    if (!l) etat.tentatives.push(t);
    else if ((t.maj || 0) > (l.maj || 0)) Object.assign(l, t); // garde la même référence (épreuve en cours)
  }
  etat.supprimees = Array.from(new Set([...(etat.supprimees || []), ...(d.supprimees || [])]));
  etat.tentatives = etat.tentatives.filter(t => !etat.supprimees.includes(t.id));
  if (d.acces && (d.acces.maj || 0) >= (acces.maj || 0)) acces = d.acces;
  etat.acces = acces;
  ecrireLocal();
}

// ---------- serveurs : Firebase (en ligne) ou serveur.py (PC) ----------
const FB = CFG.firebase && CFG.firebase.apiKey ? CFG.firebase : null;
const PC = !FB && location.protocol.startsWith("http") && /^(localhost|127\.|192\.168\.|10\.)/.test(location.hostname);
const LOCAL_ADMIN = !FB && (location.protocol === "file:" || PC);
let fb = null, attenteSynchro = null, premierTirage = false;
const script = src => new Promise((ok, ko) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = ko; document.head.appendChild(s); });
async function chargerFirebase() {
  if (fb) return fb;
  const b = "https://www.gstatic.com/firebasejs/10.12.2/";
  await script(b + "firebase-app-compat.js");
  await Promise.all([script(b + "firebase-auth-compat.js"), script(b + "firebase-firestore-compat.js")]);
  firebase.initializeApp(FB);
  fb = { auth: firebase.auth(), db: firebase.firestore() };
  await new Promise(r => { const stop = fb.auth.onAuthStateChanged(() => { stop(); r(); }); });
  return fb;
}
const propre = o => JSON.parse(JSON.stringify(o));
function planifierSynchro() { if (!FB && !PC) return; clearTimeout(attenteSynchro); attenteSynchro = setTimeout(synchro, 1200); }
async function synchro() {
  try {
    if (FB) {
      await chargerFirebase();
      if (!fb.auth.currentUser) await fb.auth.signInAnonymously();
      const uid = fb.auth.currentUser.uid;
      if (!premierTirage) {
        const [mes, a] = await Promise.all([fb.db.collection("tentatives").where("uid", "==", uid).get(), fb.db.doc("config/acces").get()]);
        fusionnerLocal({ tentatives: mes.docs.map(d => d.data()), acces: a.exists ? a.data() : null });
        premierTirage = true;
      }
      for (const t of etat.tentatives) {
        if (!t.uid) t.uid = uid;
        if (t.uid !== uid || (etat.envoye[t.id] || 0) >= (t.maj || 0)) continue;
        await fb.db.collection("tentatives").doc(t.id).set(propre(t));
        etat.envoye[t.id] = t.maj;
      }
      ecrireLocal();
    } else if (PC) {
      const r = await fetch("api/etat", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ profils: [{ id: ELEVE.id, nom: ELEVE.nom, maj: 1 }], tentatives: etat.tentatives, supprimees: etat.supprimees, acces }) });
      if (!r.ok) throw new Error(r.status);
      fusionnerLocal(await r.json());
    }
  } catch (e) { console.warn("Synchronisation impossible pour l'instant :", e); }
}

// ---------- outils ----------
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const concoursParId = id => window.CONCOURS.find(c => c.id === id);
const echap = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const estOuvert = id => (acces.ouverts || []).includes(id);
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
const jourDe = ms => { const d = new Date(ms); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

// ---------- bilan par chapitre (concours blancs : chaque question porte son chapitre) ----------
const MATIERES = ["SVT", "Physique", "Chimie", "Maths"];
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

// ---------- routeur ----------
let minuterie = null;
function route() {
  clearInterval(minuterie); minuterie = null;
  document.removeEventListener("visibilitychange", surVisibilite);
  const h = location.hash.replace(/^#\/?/, "").split("/");
  document.body.classList.toggle("admin", h[0] === "admin");
  $("#nomEleve").textContent = h[0] === "admin" ? "Administration" : ELEVE.nom;
  window.scrollTo(0, 0);
  if (h[0] === "admin") return pageAdmin(h[1], h[2]);
  if (h[0] === "passer") return pagePasser(h[1], decodeURIComponent(h[2] || "complet"));
  if (h[0] === "score") return pageScore(h[1]);
  return pageAccueil();
}
window.addEventListener("hashchange", route);

// ---------- accueil (élève) ----------
function pageAccueil() {
  const mesT = etat.tentatives;
  const groupes = [["Test de niveau", window.CONCOURS.filter(c => c.id === "blanc-00")],
    ["Vrais concours (sujets officiels)", window.CONCOURS.filter(c => !c.blanc)],
    ["Concours blancs", window.CONCOURS.filter(c => c.blanc && c.id !== "blanc-00")]];
  vue.className = "";
  vue.innerHTML = `<h1>Bonjour ${echap(ELEVE.nom.split(" ")[0])}</h1>
  <p class="sous">Concours d'accès Médecine · Pharmacie · Dentaire. Le chrono tourne comme le jour J. À la fin, tu vois ta note.</p>
  ${groupes.filter(g => g[1].length).map(([titreG, liste]) => `<h2>${titreG}</h2>
  <div class="grille">${liste.map(c => {
    const ouvert = estOuvert(c.id);
    const faits = mesT.filter(t => t.concours === c.id && t.termine).sort((a, b) => b.debut - a.debut);
    const enCours = mesT.find(t => t.concours === c.id && !t.termine);
    const dernier = faits[0] ? (faits[0].resultat || noter(faits[0])) : null;
    return `<div class="carte${ouvert ? "" : " verrouille"}"${ouvert ? "" : ' aria-disabled="true"'}>
      <h3>${echap(c.titre)}</h3>
      <div class="meta">${c.reponses.length} QCM · ${c.dureeMin / 60}h · ${c.langue}</div>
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
    <span class="chrono" id="chrono">--:--</span>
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

  const chrono = $("#chrono");
  let dernier = Date.now();
  const tic = () => {
    const now = Date.now();
    if (!document.hidden) t.actifS += (now - dernier) / 1000; // le chrono ne compte que quand la page est ouverte
    dernier = now;
    const reste = t.dureeS - t.actifS;
    chrono.textContent = fmtChrono(reste);
    chrono.className = "chrono" + (reste <= 0 ? " fini" : reste < 600 ? " bientot" : "");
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
    <div class="meta">soit ${r.total} / ${r.totalSur} points</div>
    ${t.mode === "complet" && r.elimine ? `<p><span class="pastille ko">Note éliminatoire</span> une matière est sous ${c.eliminatoire}/20</p>` : ""}
    <div class="matieres">${r.matieres.map(m => `<div class="carte matiere"><div class="meta">${m.nom}</div><div class="note">${m.sur20}/20</div>
      <div class="barre-prog"><span style="width:${m.sur20 * 5}%;background:${m.elimine ? "var(--rouge)" : "var(--vert)"}"></span></div></div>`).join("")}</div>
    <div class="actions"><a class="btn principal" href="#/">Retour aux épreuves</a></div>
  </div>
  <p class="meta" style="margin-top:14px">Ta copie est enregistrée.</p>`;
}

// ---------- administration ----------
let admin = { pret: false, tentatives: [], erreur: "" };
const toutesT = () => admin.tentatives;
async function chargerAdmin() {
  admin.erreur = "";
  if (FB) {
    await chargerFirebase();
    const u = fb.auth.currentUser;
    if (!u || u.isAnonymous) { admin.pret = false; return; }
    try {
      const [ts, a] = await Promise.all([fb.db.collection("tentatives").get(), fb.db.doc("config/acces").get()]);
      admin.tentatives = ts.docs.map(d => d.data());
      if (a.exists) acces = a.data();
      admin.pret = true;
    } catch (e) { admin.pret = false; admin.erreur = "Ce compte Google n'a pas accès aux résultats (" + (u.email || "?") + ")."; }
  } else if (LOCAL_ADMIN) {
    if (PC) await synchro();
    admin.tentatives = etat.tentatives; admin.pret = true;
  } else { admin.pret = false; admin.erreur = "Le stockage en ligne (Firebase) n'est pas encore configuré dans config.js."; }
}
async function pageAdmin(sous, id) {
  vue.className = "";
  if (!admin.pret) {
    vue.innerHTML = `<div class="carte vide-etat">Chargement…</div>`;
    try { await chargerAdmin(); } catch (e) { admin.erreur = "Connexion impossible : " + e.message; }
    if (!admin.pret) {
      vue.innerHTML = `<div class="carte vide-etat"><h2>Espace administrateur</h2>
        ${admin.erreur ? `<p>${echap(admin.erreur)}</p>` : `<p>Connecte-toi avec ton compte Google pour voir les résultats.</p>`}
        ${FB ? `<button class="btn principal" id="connexion">Se connecter avec Google</button>` : ""}</div>`;
      if (FB) $("#connexion").onclick = async () => {
        try { await fb.auth.signInWithPopup(new firebase.auth.GoogleAuthProvider()); route(); }
        catch (e) { admin.erreur = "Connexion refusée : " + e.message; route(); }
      };
      return;
    }
  }
  if (sous === "resultat") return pageResultat(id);
  return pageTableau();
}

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
      saut: `Aller à ${e.vers}`, fin: e.raison === "temps-ecoule" ? "Fin : temps écoulé" : "Fin : copie rendue" }[e.type] || e.type;
    return `${h} ${ch} ${txt}`;
  }).join("\n");
}
function pageResultat(id) {
  const t = toutesT().find(x => x.id === id); if (!t) { location.hash = "#/admin"; return; }
  const c = concoursParId(t.concours), r = t.resultat || noter(t), a = analyseJournal(t);
  const sorties = t.journal.filter(e => e.type === "page-quittee").length;
  const lignes = questionsDuMode(c, t.mode).flatMap(m => Array.from({ length: m.a - m.de + 1 }, (_, i) => {
    const q = m.de + i, bonne = c.reponses[q - 1], rep = t.reponses[q] || "", etatQ = !rep ? "vide" : rep === bonne ? "juste" : "faux";
    return { q, m: m.nom, bonne, rep, etatQ, p: pts(c, q), premier: a[q] ? a[q].premier : null, ch: a[q] ? a[q].changements : 0, drap: t.drapeaux.includes(q) };
  }));
  vue.innerHTML = `<p><a href="#/admin">← Tableau de bord</a></p>
  <h1>${echap(ELEVE.nom)} — ${echap(c.titre)}</h1>
  <p class="sous">${nomMode(t.mode)} · ${fmtDate(t.debut)} · durée ${fmtDuree(t.actifS)} sur ${fmtDuree(t.dureeS)}${sorties ? ` · a quitté la page ${sorties} fois` : ""}${t.termine ? "" : " · <b>pas encore terminée</b>"}</p>
  <div class="carte"><div class="score-grand">${r.total} / ${r.totalSur}</div>
    <div class="meta">soit ${r.sur20}/20 · barème ${echap(c.bareme)}</div>
    ${t.mode === "complet" ? (r.elimine ? `<p><span class="pastille ko">Éliminé</span> une matière est sous ${c.eliminatoire}/20</p>` : `<p><span class="pastille ok">Pas d'élimination</span></p>`) : ""}
    <div class="matieres">${r.matieres.map(m => `<div class="carte matiere"><div class="meta">${m.nom}</div><div class="note">${m.sur20}/20</div>
      <div class="meta">${m.justes} justes · ${m.faux} fausses · ${m.vides} vides</div>
      <div class="barre-prog"><span style="width:${m.sur20 * 5}%;background:${m.elimine ? "var(--rouge)" : "var(--vert)"}"></span></div></div>`).join("")}</div>
  </div>
  ${c.questions ? `<h2>Bilan par chapitre (cette épreuve)</h2>
  <p class="sous">Les chapitres les plus faibles sont en haut.</p>
  ${tableauChapitres(bilanChapitres([t]), false)}` : ""}
  <h2>Correction question par question</h2>
  <div class="filtres" id="filtres">${["toutes", "fausses", "vides", "changées", "à revoir"].map((f, i) => `<button class="btn${i ? "" : " on"}" data-f="${f}">${f}</button>`).join("")}</div>
  <div class="scroll"><table><thead><tr><th>Q</th><th>Matière</th><th>Sa réponse</th><th>Bonne</th><th>Points</th><th>1re réponse à</th><th>Changements</th></tr></thead>
  <tbody id="corps">${lignes.map(l => `<tr class="${l.etatQ}" data-etat="${l.etatQ}" data-ch="${l.ch}" data-dr="${l.drap ? 1 : 0}">
    <td>Q${l.q}${l.drap ? " ⚑" : ""}</td><td>${l.m}</td><td class="r">${l.rep || "—"}</td><td><b>${l.bonne}</b></td><td>${l.etatQ === "juste" ? l.p : 0}/${l.p}</td>
    <td>${l.premier === null ? "—" : fmtChrono(l.premier)}</td><td>${l.ch || ""}</td></tr>${c.questions ? `<tr class="explic" data-etat="${l.etatQ}" data-ch="${l.ch}" data-dr="${l.drap ? 1 : 0}"><td></td><td colspan="6"><div class="meta">${echap(c.questions[l.q - 1].chapitre || "")} · ${echap(c.questions[l.q - 1].theme || "")}</div><div class="qtexte">${echap(c.questions[l.q - 1].texte)}</div>
    ${l.rep && l.rep !== l.bonne ? `<div>Sa réponse : <b>${l.rep}</b> — ${echap(c.questions[l.q - 1].choix[LETTRES.indexOf(l.rep)])}</div>` : ""}
    <div>Bonne réponse : <b>${l.bonne}</b> — ${echap(c.questions[l.q - 1].choix[LETTRES.indexOf(l.bonne)])}</div><div class="meta">${echap(c.questions[l.q - 1].e || "")}</div></td></tr>` : ""}`).join("")}</tbody></table></div>
  <h2>Journal de l'épreuve</h2>
  <div class="journal">${echap(texteJournal(t))}</div>`;
  $("#filtres").onclick = e => {
    const b = e.target.closest("button"); if (!b) return;
    $("#filtres").querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b));
    const f = b.dataset.f;
    $("#corps").querySelectorAll("tr").forEach(tr => {
      const ok = f === "toutes" || (f === "fausses" && tr.dataset.etat === "faux") || (f === "vides" && tr.dataset.etat === "vide")
        || (f === "changées" && +tr.dataset.ch > 0) || (f === "à revoir" && tr.dataset.dr === "1");
      tr.style.display = ok ? "" : "none";
    });
  };
}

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

function indicateurs(ts) {
  const finies = ts.filter(t => t.termine);
  const completes = finies.filter(t => t.mode === "complet").sort((a, b) => a.debut - b.debut);
  const notes = completes.map(t => (t.resultat || noter(t)).sur20);
  let justes = 0, vues = 0, vides = 0, versFaux = 0, versJuste = 0, sorties = 0;
  for (const t of finies) {
    const c = concoursParId(t.concours); if (!c) continue;
    for (const m of questionsDuMode(c, t.mode)) for (let q = m.de; q <= m.a; q++) {
      vues++; const r = t.reponses[q];
      if (!r) vides++; else if (r === c.reponses[q - 1]) justes++;
    }
    for (const e of t.journal) {
      if (e.type === "page-quittee") sorties++;
      if (e.type === "choix" && e.de) {
        const bonne = c.reponses[e.q - 1];
        if (e.de === bonne && e.a !== bonne) versFaux++;
        if (e.de !== bonne && e.a === bonne) versJuste++;
      }
    }
  }
  const temps = ts.reduce((s, t) => s + (t.actifS || 0), 0);
  const parJour = {};
  for (const t of ts) parJour[jourDe(t.debut)] = (parJour[jourDe(t.debut)] || 0) + (t.actifS || 0);
  const jours = Array.from({ length: 14 }, (_, i) => { const d = new Date(); d.setDate(d.getDate() - 13 + i); return jourDe(d.getTime()); });
  const dernierT = ts.length ? Math.max(...ts.map(t => t.maj || t.debut)) : null;
  return { finies, completes, notes, justes, vues, vides, versFaux, versJuste, sorties, temps, parJour, jours, dernierT,
    moyenne: notes.length ? Math.round(notes.reduce((a, b) => a + b, 0) / notes.length * 10) / 10 : null,
    derniere: notes.length ? notes[notes.length - 1] : null, precedente: notes.length > 1 ? notes[notes.length - 2] : null,
    meilleure: notes.length ? Math.max(...notes) : null, joursActifs: jours.filter(j => parJour[j] > 60).length };
}

function pageTableau() {
  const ts = toutesT().slice().sort((a, b) => b.debut - a.debut);
  const k = indicateurs(ts);
  const bil = bilanChapitres(k.finies);
  const prio = bil.filter(x => x.n >= 2 && x.pct < 75).sort((a, b) => a.pct - b.pct || b.n - a.n).slice(0, 6);
  const etats = bil.reduce((o, x) => { const l = niveauChap(x)[1]; o[l] = (o[l] || 0) + 1; return o; }, {});
  const moy = {};
  for (const t of k.finies) for (const m of (t.resultat || noter(t)).matieres) (moy[m.nom] = moy[m.nom] || []).push(m.sur20);
  const moyennes = MATIERES.filter(m => moy[m]).map(m => [m, Math.round(moy[m].reduce((a, b) => a + b, 0) / moy[m].length * 10) / 10]);
  const delta = k.derniere !== null && k.precedente !== null ? Math.round((k.derniere - k.precedente) * 10) / 10 : null;
  const maxJour = Math.max(1, ...k.jours.map(j => k.parJour[j] || 0));
  const erreurs = [];
  for (const t of k.finies) { const c = concoursParId(t.concours); if (!c || !c.questions) continue;
    for (const m of questionsDuMode(c, t.mode)) for (let q = m.de; q <= m.a; q++) {
      const r = t.reponses[q], bonne = c.reponses[q - 1];
      if (r !== bonne) erreurs.push({ t, c, q, r, bonne, m: m.nom });
    } }
  const kpi = (lib, val, sous = "") => `<div class="carte kpi"><div class="meta">${lib}</div><div class="note">${val}</div>${sous ? `<div class="meta">${sous}</div>` : ""}</div>`;

  vue.innerHTML = `<h1>Suivi de ${echap(ELEVE.nom)}</h1>
  <p class="sous">${k.dernierT ? "Dernière activité : " + fmtDate(k.dernierT) : "Aucune activité pour l'instant."} · <a href="#/admin" id="rafraichir">actualiser</a> · <a href="#/admin" id="exporter">exporter les résultats (fichier)</a></p>
  <div class="kpis">
    ${kpi("Dernière note", k.derniere !== null ? k.derniere + "/20" : "—", delta !== null ? (delta >= 0 ? "+" : "") + delta + " vs la précédente" : "")}
    ${kpi("Moyenne", k.moyenne !== null ? k.moyenne + "/20" : "—", k.meilleure !== null ? "meilleure : " + k.meilleure + "/20" : "")}
    ${kpi("Temps d'entraînement", fmtDuree(k.temps), k.joursActifs + " jour(s) actif(s) sur 14")}
    ${kpi("Épreuves terminées", k.finies.length, ts.filter(t => !t.termine).length + " en cours")}
    ${kpi("Réponses justes", k.vues ? Math.round(k.justes / k.vues * 100) + " %" : "—", k.vues ? `${k.justes}/${k.vues} · ${k.vides} vides` : "")}
    ${kpi("Chapitres", `${etats.ok || 0} acquis`, `${etats.att || 0} fragiles · ${etats.ko || 0} lacunes`)}
    ${kpi("Hésitations", k.versFaux + " juste → faux", k.versJuste + " faux → juste (réponses changées)")}
    ${kpi("Sorties de page", k.sorties, "pendant les épreuves")}
  </div>
  <h2>Progression des notes (épreuves complètes)</h2>
  <div class="graph">${graphique(k.completes.map(t => ({ date: t.debut, ...(t.resultat || noter(t)) })), 20)}</div>
  <h2>Temps passé par jour (14 derniers jours)</h2>
  <div class="carte jours">${k.jours.map(j => { const s = k.parJour[j] || 0; return `<div class="jour" title="${j} : ${fmtDuree(s)}">
    <div class="col"><span style="height:${Math.round(s / maxJour * 100)}%"></span></div><div class="meta">${j.slice(8)}/${j.slice(5, 7)}</div><div class="meta">${s ? Math.round(s / 60) + " min" : ""}</div></div>`; }).join("")}</div>
  ${moyennes.length ? `<h2>Moyenne par matière</h2><div class="matieres">${moyennes.map(([m, v]) => `<div class="carte matiere"><div class="meta">${m}</div><div class="note">${v}/20</div>
    <div class="barre-prog"><span style="width:${v * 5}%"></span></div></div>`).join("")}</div>` : ""}
  <h2>Niveau par chapitre (tous les concours blancs)</h2>
  ${bil.length ? `<p class="sous">Acquis : 75 % de réponses justes ou plus · fragile : 50 à 75 % · lacune : moins de 50 % · « à confirmer » : une seule question vue.</p>
  ${prio.length ? `<div class="note-info"><b>À travailler en priorité :</b> ${prio.map(x => `${echap(x.chapitre)} <span class="meta">(${x.matiere}, ${x.justes}/${x.n})</span>`).join(" · ")}</div>` : ""}
  ${tableauChapitres(bil, true)}` : `<div class="note-info">Le bilan par chapitre apparaîtra quand ${echap(ELEVE.nom.split(" ")[0])} aura terminé le test de niveau.</div>`}
  <h2>Ses erreurs récentes</h2>
  ${erreurs.length ? `<div class="scroll"><table class="stack"><thead><tr><th>Date</th><th>Épreuve</th><th>Question</th><th>Chapitre</th><th>Sa réponse</th><th>Bonne réponse</th></tr></thead><tbody>
  ${erreurs.slice(0, 40).map(x => { const qq = x.c.questions[x.q - 1];
    return `<tr><td>${fmtDate(x.t.debut).slice(0, 10)}</td><td><a href="#/admin/resultat/${x.t.id}">${echap(x.c.titre.split(" — ")[0])}</a></td><td>Q${x.q} · ${echap(qq.texte.length > 110 ? qq.texte.slice(0, 110) + "…" : qq.texte)}</td>
    <td>${echap(qq.chapitre || "")}</td><td>${x.r ? `<b>${x.r}</b> ${echap(qq.choix[LETTRES.indexOf(x.r)])}` : "<i>vide</i>"}</td><td><b>${x.bonne}</b> ${echap(qq.choix[LETTRES.indexOf(x.bonne)])}</td></tr>`; }).join("")}</tbody></table></div>
  ${erreurs.length > 40 ? `<p class="meta">${erreurs.length - 40} autres : voir le détail de chaque épreuve.</p>` : ""}` : `<div class="carte vide-etat">Aucune erreur enregistrée pour l'instant.</div>`}
  <h2>Toutes les épreuves</h2>
  ${ts.length ? `<div class="scroll"><table><thead><tr><th>Date</th><th>Épreuve</th><th>Mode</th><th>Durée</th><th>Note</th><th></th></tr></thead><tbody>
  ${ts.map(t => { const c = concoursParId(t.concours), r = t.termine ? (t.resultat || noter(t)) : null;
    return `<tr><td>${fmtDate(t.debut)}</td><td>${echap(c ? c.titre.split(" — ")[0] : t.concours)}</td><td>${nomMode(t.mode)}</td><td>${fmtDuree(t.actifS)}</td>
    <td>${r ? `<b>${r.sur20}/20</b>${r.elimine ? ' <span class="pastille ko">éliminé</span>' : ""}` : `<span class="pastille att">en cours (${Object.keys(t.reponses).length} rép.)</span>`}</td>
    <td>${c ? `<a href="#/admin/resultat/${t.id}">détails</a> · ` : ""}<button class="lien" data-suppr="${t.id}">supprimer</button></td></tr>`; }).join("")}</tbody></table></div>`
  : `<div class="carte vide-etat">Aucune épreuve pour l'instant.</div>`}
  <h2>Épreuves ouvertes pour ${echap(ELEVE.nom.split(" ")[0])}</h2>
  <p class="sous">Coche une épreuve pour la rendre accessible. Les autres restent grisées sur son site.</p>
  <div class="carte acces">${window.CONCOURS.map(c => `<label><input type="checkbox" data-ouvre="${c.id}"${estOuvert(c.id) ? " checked" : ""}> ${echap(c.titre)}</label>`).join("")}
    <div class="meta" id="statutAcces"></div></div>`;

  $("#rafraichir").onclick = e => { e.preventDefault(); admin.pret = false; route(); };
  $("#exporter").onclick = e => {
    e.preventDefault();
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify({ eleve: ELEVE.nom, acces, tentatives: toutesT() }, null, 1)], { type: "application/json" }));
    a.download = `qcm-medecine-resultats-${jourDe(Date.now())}.json`; a.click();
  };
  vue.querySelectorAll("[data-suppr]").forEach(b => b.onclick = async () => {
    if (!confirm("Supprimer définitivement cette épreuve ?")) return;
    const id = b.dataset.suppr;
    try {
      if (FB) await fb.db.collection("tentatives").doc(id).delete();
      else { etat.supprimees.push(id); etat.tentatives = etat.tentatives.filter(t => t.id !== id); sauver(); }
      admin.tentatives = admin.tentatives.filter(t => t.id !== id); route();
    } catch (e) { alert("Suppression impossible : " + e.message); }
  });
  vue.querySelectorAll("[data-ouvre]").forEach(cb => cb.onchange = async () => {
    const ouverts = Array.from(vue.querySelectorAll("[data-ouvre]:checked")).map(x => x.dataset.ouvre);
    acces = { ouverts, maj: Date.now() };
    $("#statutAcces").textContent = "Enregistrement…";
    try {
      if (FB) await fb.db.doc("config/acces").set(acces);
      else { etat.acces = acces; sauver(); }
      $("#statutAcces").textContent = "✓ Enregistré : " + ouverts.length + " épreuve(s) ouverte(s).";
    } catch (e) { $("#statutAcces").textContent = "Erreur : " + e.message; }
  });
}

// ---------- démarrage ----------
route();
// l'élève est synchronisé dès l'ouverture ; sur la page admin, rien n'est créé avant la connexion Google
if ((FB || PC) && !location.hash.startsWith("#/admin")) synchro().then(() => { if (!/^#\/(passer|admin)/.test(location.hash)) route(); });
