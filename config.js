// Réglages du site.
window.CONFIG = {
  eleve: "Mohamed Ismaili",
  // Remise à zéro : les copies commencées avant cette date (ms) sont oubliées dans les navigateurs (21/12/2026 : nouvelle version des tests).
  depuis: 1797860366845,
  // Épreuves ouvertes si la base ne répond pas (sinon, c'est la page admin qui décide). Lue aussi par serveur.py.
  ouverts: ["blanc-00", "diag-01", "diag-02", "diag-03", "diag-04", "diag-05", "diag-06", "diag-07", "diag-08", "diag-09", "diag-10", "svt-01", "svt-02", "svt-03", "svt-04", "svt-05", "svt-06", "svt-07", "svt-08", "svt-09", "svt-10", "svt-11", "svt-12", "svt-13", "phy-01", "phy-02", "phy-03", "phy-04", "phy-05", "phy-06", "phy-07", "phy-08", "chi-01", "chi-02", "chi-03", "chi-04", "chi-05", "chi-06", "chi-07", "mat-01", "mat-02", "mat-03", "mat-04", "mat-05", "mat-06", "mat-07", "mat-08"],
  // Base où partent les copies. Clé publique : elle permet seulement d'envoyer une copie et de lire
  // la liste des épreuves ouvertes (fonctions qcm_enregistrer et qcm_acces), pas de lire les résultats.
  supabase: { url: "https://bieaivnzrxeskwnhpvxp.supabase.co", cle: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImJpZWFpdm56cnhlc2t3bmhwdnhwIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTUwMTg4NjYsImV4cCI6MjExMDU5NDg2Nn0.Hrf3_9BbaTtRyrLS8xkLB_v3Vzywn5s-jZldvvWlNIQ" },
};
