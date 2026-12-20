// Réglages du site.
window.CONFIG = {
  eleve: "Mohamed Ismaili",
  // Épreuves ouvertes par défaut (ensuite, c'est la page admin qui décide).
  // Remise à zéro : les copies commencées avant cette date (ms) sont oubliées dans les navigateurs (20/12/2026 : effacement des essais).
  depuis: 1797802413484,
  ouverts: ["blanc-00", "diag-01", "diag-02", "diag-03", "diag-04", "diag-05", "diag-06", "diag-07", "diag-08", "diag-09", "diag-10"],
  // Base où partent les copies. Clé publique : elle permet seulement d'envoyer une copie et de lire
  // la liste des épreuves ouvertes (fonctions qcm_enregistrer et qcm_acces), pas de lire les résultats.
  supabase: { url: "https://bieaivnzrxeskwnhpvxp.supabase.co", cle: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImJpZWFpdm56cnhlc2t3bmhwdnhwIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTUwMTg4NjYsImV4cCI6MjExMDU5NDg2Nn0.Hrf3_9BbaTtRyrLS8xkLB_v3Vzywn5s-jZldvvWlNIQ" },
};
