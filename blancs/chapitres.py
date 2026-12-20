"""Chapitres du programme (2e bac PC / SVT) et rattachement d'un thème de question à son chapitre.

Utilisé par construire.py (chaque question reçoit un champ « chapitre ») et par bilan.py.
Un thème peut forcer son chapitre dans le fichier blanc : « T: thème | P: 1 | CH: Dipôle RC ».
L'ordre compte : la première règle qui correspond gagne.
"""
import re

CHAPITRES = {
    "SVT": [
        ("Muscle strié et régénération de l'ATP", r"muscle|musculaire|contraction|sarcomère|tétanos|régénération|réserves|phosphocréatine"),
        ("Énergie : respiration et fermentation", r"atp|respirat|fermentation|glycolyse|krebs|mitochondri|énergétique|rendement|anaérobi"),
        ("Génie génétique", r"génie|restriction|pcr|plasmide|transgen|recombinant|insuline"),
        ("Génétique des populations", r"hardy|population|dérive|fréquence allélique|sélection naturelle"),
        ("Immunologie", r"immun|anticorps|cmh|lympho|interleukine|vih|sida|vaccin|sérum|sérothérapie|greffe|allergie|phagocyt|soi|coopération|mémoire|réponse primaire"),
        ("Génétique humaine", r"lié à|liée à|lié au|liée au|arbre|hémophilie|chromosomique|caryotype|diagnostic|génétique humaine|autosomique|probabilit|groupes sanguins|thalass|mucovisc|favisme|daltonisme|myopathie"),
        ("Méiose et génétique mendélienne", r"méiose|brassage|hybrid|test-cross|carte|liaison|liés|létal|codominance|recombinaison|puissance de 2|polyallélie"),
        ("ADN, réplication et mitose", r"adn|réplication|mitose|cycle cellulaire|chromatine|histone"),
        ("Expression génétique : transcription, traduction, mutations", r"transcription|traduction|codon|code génétique|expression|maturation|mutation|drépanocytose|gène"),
    ],
    "Physique": [
        ("Ondes mécaniques", r"ondes mécaniques|^onde$|surface de l'eau|sonore|échographie|célérité|retard"),
        ("Ondes lumineuses : diffraction, dispersion", r"diffraction|lumineuse|lumière|dispersion|indice|photon|unités|changement de milieu"),
        ("Radioactivité et réactions nucléaires", r"radioacti|activité|datation|décroissance|désintégr|période effective|fission|fusion|nucléaire|noyau|liaison|scintigraphie|filiation|^énergie$"),
        ("Circuits LC et RLC", r"\blc\b|rlc|racine carrée|oscillations électriques"),
        ("Dipôle RL", r"\brl\b|bobine|énergie magnétique"),
        ("Dipôle RC", r"\brc\b|condensateur|décharge|charge à courant|préfixes|énergie et carré"),
        ("Satellites et gravitation", r"satellite|gravitation|kepler|circulaire"),
        ("Oscillateurs mécaniques", r"oscillateur|ressort|pendule|période et amplitude"),
        ("Mécanique : lois de Newton, chute, plan incliné", r"newton|chute|plan incliné|projectile|tir|mouvement|cinétique|travail|énergie|sommet|frottement"),
    ],
    "Chimie": [
        ("Thermochimie : ΔH, ΔS, ΔG", r"thermo|enthalp|entrop|gibbs|δg"),
        ("Esters et dérivés d'acides", r"ester|estérif|anhydride|nomenclature|alcool|saponification|hydrolyse|rendement|chlorure|amide"),
        ("Oxydoréduction et dosages rédox", r"oxydo|rédox|redox"),
        ("Piles", r"pile|pont salin|capacité"),
        ("Électrolyse", r"électrolyse|quantité d'électricité"),
        ("Acide-base : pH, Ka, dosages", r"acide|acidit|équivalence|base|\bph\b|dosage|conducti|autoprotolyse|produit ionique|indicateur|tampon|prédominance|rapport des formes|hydroxyde|dilution|neutralité|données de l'énoncé|concentration"),
        ("Équilibre : Qr, K, taux d'avancement", r"quotient|taux d'avancement|équilibre|sens d'évolution|spontanée|réaction inverse|déplacement|chatelier"),
        ("Cinétique chimique", r"cinétique|vitesse|demi-réaction|catalys|suivi temporel|spectrophoto|avancement"),
        ("Calculs de base : quantité de matière", r"masse molaire|pourcentage|volume molaire|quantité de matière|mmol"),
    ],
    "Maths": [
        ("Équations différentielles", r"différentielle"),
        ("Probabilités et dénombrement", r"probab|dénombrement|binomiale|espérance|combinaison|indépendance|tirage"),
        ("Suites", r"suite|somme"),
        ("Intégrales et primitives", r"intégr|primitive|valeur moyenne|aire"),
        ("Nombres complexes", r"complex|argument|module|conjugué|forme algébrique|forme exponentielle|racines de l'unité|rotation|ensemble de points|ℂ"),
        ("Géométrie dans l'espace", r"espace|plan|droite|sphère|distance|vecteur normal|rayon"),
        ("Logarithme et exponentielle", r"logarithm|exponentielle|domaine|inéquation|\bln\b|\bexp\b"),
        ("Limites et continuité", r"limite|continuité|asymptote"),
        ("Dérivation et étude de fonctions", r"dériv|tangente|variation|étude|fonction|minimum|maximum|inégalité|réciproque|symétrie"),
    ],
}


def chapitre(matiere, theme):
    t = re.sub(r"^(piège|calcul mental)\s*—\s*", "", theme.lower()).strip()
    t = re.sub(r"\s*\((contexte|document)\)$", "", t)
    for nom, motif in CHAPITRES[matiere]:
        if re.search(motif, t):
            return nom
    return None


def noms(matiere):
    return [n for n, _ in CHAPITRES[matiere]]
