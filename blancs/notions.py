"""Carte des notions du programme du concours (cadre de référence 2022-2023 du concours + cadres du bac PC/SVT).

Chaque question des fichiers blanc-XX.txt / diag-XX.txt / serie-XX.txt peut porter « | N: S13 » (une ou plusieurs
notions séparées par des virgules, la principale en premier). La page admin s'en sert pour dire, notion par notion,
ce qui est acquis, fragile ou en lacune.

  code : (matière, chapitre, notion, vu en Sciences Maths ?, hors cadre ?)
  « vu » : 2 = au programme de terminale Sciences Maths ; 1 = vu plus tôt ou en partie ; 0 = jamais vu
  « hors » : "" = dans le cadre du concours ; sinon l'explication (gardé parce que c'est tombé)
"""
E_ = "Énergie : respiration et fermentation"; MU = "Muscle strié et régénération de l'ATP"
AD = "ADN, réplication et mitose"; EX = "Expression génétique : transcription, traduction, mutations"
GG = "Génie génétique"; ME = "Méiose et génétique mendélienne"; GH = "Génétique humaine"
GP = "Génétique des populations"; IM = "Immunologie"
OM = "Ondes mécaniques"; OL = "Ondes lumineuses : diffraction, dispersion"; RA = "Radioactivité et réactions nucléaires"
RC = "Dipôle RC"; RL = "Dipôle RL"; LC = "Circuits LC et RLC"; MC = "Mécanique : lois de Newton, chute, plan incliné"
OS = "Oscillateurs mécaniques"
CI = "Cinétique chimique"; AB = "Acide-base : pH, Ka, dosages"; EQ = "Équilibre : Qr, K, taux d'avancement"
ES = "Esters et dérivés d'acides"; PI = "Piles"; EL = "Électrolyse"; TH = "Thermochimie : ΔH, ΔS, ΔG"
RX = "Oxydoréduction et dosages rédox"; QM = "Calculs de base : quantité de matière"
SU = "Suites"; LI = "Limites et continuité"; DE = "Dérivation et étude de fonctions"; LN = "Logarithme et exponentielle"
IN = "Intégrales et primitives"; ED = "Équations différentielles"; CX = "Nombres complexes"
GE = "Géométrie dans l'espace"; PR = "Probabilités et dénombrement"
S, P, C, M = "SVT", "Physique", "Chimie", "Maths"

NOTIONS = {
    # ---------- SVT : énergie ----------
    "S01": (S, E_, "Glycolyse : lieu, étapes, bilan", 0, ""),
    "S02": (S, E_, "Mitochondrie : structure et ultrastructure", 0, ""),
    "S03": (S, E_, "Acétyl-CoA et cycle de Krebs : étapes, CO₂, bilan", 0, ""),
    "S04": (S, E_, "Chaîne respiratoire, gradient de protons, ATP synthase", 0, ""),
    "S05": (S, E_, "Fermentations lactique et alcoolique : étapes, bilan, NAD⁺", 0, ""),
    "S06": (S, E_, "Bilans d'ATP et rendement énergétique", 0, ""),
    # ---------- SVT : muscle ----------
    "S07": (S, MU, "Myogramme : secousse, tétanos parfait et imparfait", 0, ""),
    "S08": (S, MU, "Phénomènes thermiques et chimiques de la contraction", 0, ""),
    "S09": (S, MU, "Structure du muscle : sarcomère, bandes, myofilaments", 0, ""),
    "S10": (S, MU, "Mécanisme de la contraction : Ca²⁺, troponine, ATP", 0, ""),
    "S11": (S, MU, "Voies de régénération de l'ATP selon l'effort", 0, ""),
    # ---------- SVT : information génétique ----------
    "S12": (S, AD, "Localisation de l'information génétique : rôle du noyau", 0, ""),
    "S13": (S, AD, "Mitose : phases, cellule animale et végétale, rôle", 0, ""),
    "S14": (S, AD, "Cycle cellulaire et quantité d'ADN", 0, ""),
    "S15": (S, AD, "ADN : composition, structure, brin complémentaire", 0, ""),
    "S16": (S, AD, "Chromosome, chromatine, histones, nucléosome", 0, ""),
    "S17": (S, AD, "Réplication semi-conservative de l'ADN", 0, ""),
    # ---------- SVT : expression ----------
    "S18": (S, EX, "Caractère, gène, allèle, protéine", 0, ""),
    "S19": (S, EX, "Mutations : types et conséquences", 0, ""),
    "S20": (S, EX, "ARN et transcription", 0, ""),
    "S21": (S, EX, "Code génétique : codons, stop, redondance", 0, ""),
    "S22": (S, EX, "Traduction : ribosome, ARNt, étapes", 0, ""),
    # ---------- SVT : génie génétique ----------
    "S23": (S, GG, "Agrobacterium, galle du collet, plantes transgéniques", 0, ""),
    "S24": (S, GG, "Outils et étapes : enzymes de restriction, ligase, plasmide", 0, ""),
    "S25": (S, GG, "Applications : insuline, protéines insecticides", 0, ""),
    # ---------- SVT : méiose et lois ----------
    "S26": (S, ME, "Phases de la méiose", 2, ""),
    "S27": (S, ME, "Brassages intra- et interchromosomique", 2, ""),
    "S28": (S, ME, "Caryotypes, ploïdie, méiose et fécondation, ADN", 2, ""),
    "S29": (S, ME, "Monohybridisme : dominance, codominance, létal, test-cross", 2, ""),
    "S30": (S, ME, "Dihybridisme : gènes indépendants", 2, ""),
    "S31": (S, ME, "Gènes liés, crossing-over, carte factorielle", 2, ""),
    "S32": (S, ME, "Hérédité liée au sexe (croisements)", 2, ""),
    # ---------- SVT : génétique humaine ----------
    "S33": (S, GH, "Arbre généalogique : hérédité autosomique", 2, ""),
    "S34": (S, GH, "Arbre généalogique : hérédité liée à X ou Y", 2, ""),
    "S35": (S, GH, "Calcul du risque d'avoir un enfant malade", 2, ""),
    "S36": (S, GH, "Maladies à connaître : mucoviscidose, drépanocytose, thalassémie, hémophilie…", 1, ""),
    "S37": (S, GH, "Anomalies chromosomiques : trisomie, Turner, Klinefelter, translocation", 2, ""),
    "S38": (S, GH, "Caryotype et diagnostic prénatal : intérêt et limites", 2, ""),
    "S39": (S, GH, "Difficultés de l'étude de l'hérédité humaine", 1, ""),
    # ---------- SVT : populations ----------
    "S40": (S, GP, "Hardy-Weinberg : calcul des fréquences", 2, ""),
    "S41": (S, GP, "Conditions d'équilibre d'une population", 2, ""),
    "S42": (S, GP, "Facteurs de variation : mutation, sélection, dérive, migration", 2, ""),
    "S43": (S, GP, "Définition et critères de l'espèce", 2, ""),
    # ---------- SVT : immunologie ----------
    "S44": (S, IM, "CMH : classes I et II, rôle, génétique", 0, ""),
    "S45": (S, IM, "Groupes sanguins ABO (marqueurs mineurs du soi)", 0, ""),
    "S46": (S, IM, "Soi, non-soi, soi modifié, antigène", 0, ""),
    "S47": (S, IM, "Immunité naturelle : inflammation, phagocytose, complément", 0, ""),
    "S48": (S, IM, "Organes lymphoïdes, origine et maturation des lymphocytes", 0, ""),
    "S49": (S, IM, "Réponse humorale : LB, plasmocytes, anticorps", 0, ""),
    "S50": (S, IM, "Réponse cellulaire : LT8, LTc, perforine", 0, ""),
    "S51": (S, IM, "Coopération : LT4, interleukines, phases de la réponse", 0, ""),
    "S52": (S, IM, "Mémoire immunitaire et spécificité", 0, ""),
    "S53": (S, IM, "Allergie : IgE, mastocytes, histamine", 0, ""),
    "S54": (S, IM, "VIH et SIDA : structure, cycle, évolution", 0, ""),
    "S55": (S, IM, "Vaccination", 0, ""),
    "S56": (S, IM, "Sérothérapie", 0, ""),
    "S57": (S, IM, "Greffes, rejet, greffe de moelle osseuse", 0, ""),
    # ---------- Physique : ondes ----------
    "P01": (P, OM, "Onde mécanique : définition, célérité, transversale ou longitudinale", 2, ""),
    "P02": (P, OM, "Retard temporel : yM(t) = yS(t − τ), distances", 2, ""),
    "P03": (P, OM, "Onde périodique : λ = v·T", 2, ""),
    "P04": (P, OM, "Diffraction des ondes mécaniques, milieu dispersif", 2, ""),
    "P05": (P, OL, "Lumière : λ = c/ν, spectre visible, couleurs", 2, ""),
    "P06": (P, OL, "Indice de réfraction, changement de milieu, dispersion", 2, ""),
    "P07": (P, OL, "Diffraction de la lumière : θ = λ/a, L = 2λD/a", 2, ""),
    # ---------- Physique : nucléaire ----------
    "P08": (P, RA, "Noyau, isotopes, diagramme (N, Z)", 2, ""),
    "P09": (P, RA, "Radioactivités α, β, γ et lois de conservation", 2, ""),
    "P10": (P, RA, "Loi de décroissance, λ, τ, demi-vie", 2, ""),
    "P11": (P, RA, "Activité (Bq, Ci) et nombre de noyaux", 2, ""),
    "P12": (P, RA, "Datation", 2, ""),
    "P13": (P, RA, "Médecine nucléaire : période effective, élimination", 0, "tombé en 2026 et 2024, absent des cadres"),
    "P14": (P, RA, "Défaut de masse, énergie de liaison, courbe d'Aston", 2, ""),
    "P15": (P, RA, "Bilan d'énergie, fission et fusion", 2, ""),
    "P16": (P, RA, "Applications et dangers de la radioactivité", 1, ""),
    # ---------- Physique : électricité ----------
    "P17": (P, RC, "Condensateur : q = C·u, i = dq/dt, courant constant", 2, ""),
    "P18": (P, RC, "Association de condensateurs", 2, ""),
    "P19": (P, RC, "Charge : équation, solution, τ, i(0)", 2, ""),
    "P20": (P, RC, "Décharge : équation, solution, tension à τ", 2, ""),
    "P21": (P, RC, "Énergie d'un condensateur", 2, ""),
    "P22": (P, RL, "Bobine : u = r·i + L·di/dt", 2, ""),
    "P23": (P, RL, "Établissement du courant : équation, τ, Ip", 2, ""),
    "P24": (P, RL, "Rupture du courant, énergie d'une bobine", 2, ""),
    "P25": (P, LC, "Régimes d'un circuit RLC, pseudo-période", 2, ""),
    "P26": (P, LC, "Circuit LC : équation, T₀, énergie", 2, ""),
    "P27": (P, LC, "Entretien des oscillations", 2, ""),
    "P37": (P, RC, "Montages, oscilloscope, choix des voies", 2, ""),
    "P39": (P, RC, "Bases d'électricité : loi d'Ohm, unités", 2, ""),
    # ---------- Physique : mécanique ----------
    "P28": (P, MC, "Vitesse, accélération, base de Frenet, produit a·v", 2, ""),
    "P29": (P, MC, "Lois de Newton", 2, ""),
    "P30": (P, MC, "Mouvement uniformément varié, courbe v(t), freinage", 2, ""),
    "P31": (P, MC, "Chute libre et lancer vertical", 2, ""),
    "P32": (P, MC, "Plan horizontal ou incliné, frottements", 2, ""),
    "P33": (P, MC, "Projectile : portée, flèche, trajectoire", 2, ""),
    "P34": (P, OS, "Solide-ressort horizontal : équation, x(t), T₀, vitesse", 2, ""),
    "P35": (P, OS, "Énergies du solide-ressort, travail du ressort", 2, ""),
    "P36": (P, OS, "Amortissement et résonance mécanique", 2, ""),
    "P38": (P, MC, "Analyse dimensionnelle et unités", 2, ""),
    # ---------- Chimie ----------
    "C01": (C, RX, "Oxydoréduction : couples, demi-équations, équation", 2, ""),
    "C07": (C, RX, "Dosage d'oxydoréduction (diiode, permanganate)", 2, ""),
    "C02": (C, CI, "Transformations lentes et rapides, facteurs cinétiques", 2, ""),
    "C03": (C, CI, "Tableau d'avancement, réactif limitant", 2, ""),
    "C04": (C, CI, "Vitesse volumique : définition, calcul, évolution", 2, ""),
    "C05": (C, CI, "Temps de demi-réaction", 2, ""),
    "C06": (C, CI, "Suivi d'une transformation : gaz, dosage, conductimétrie", 2, ""),
    "C08": (C, CI, "Catalyse", 2, ""),
    "C09": (C, AB, "Acide et base de Brønsted, couples", 2, ""),
    "C10": (C, AB, "pH, produit ionique de l'eau, acide fort, base forte", 2, ""),
    "C14": (C, AB, "KA, pKA et relation avec le pH", 2, ""),
    "C15": (C, AB, "Espèce prédominante, diagramme de distribution", 2, ""),
    "C16": (C, AB, "Constante K d'une réaction acido-basique", 2, ""),
    "C17": (C, AB, "Dosage acido-basique : équivalence, demi-équivalence, indicateur", 2, ""),
    "C12": (C, AB, "Conductivité et conductance", 2, ""),
    "C11": (C, EQ, "Taux d'avancement final, effet de la dilution", 2, ""),
    "C13": (C, EQ, "Quotient de réaction, constante K, état d'équilibre", 2, ""),
    "C18": (C, EQ, "Sens d'évolution spontanée : Qr et K", 2, ""),
    "C19": (C, EQ, "Déplacement d'équilibre, principe de Le Chatelier", 1, "l'effet de la température est tombé de 2024 à 2026, absent des cadres"),
    "C20": (C, PI, "Pile : schéma, polarité, porteurs de charge", 2, ""),
    "C21": (C, PI, "Pile : quantité d'électricité, masses", 2, ""),
    "C22": (C, EL, "Électrolyse : anode, cathode, quantités", 2, "tombé en 2026, dans le cadre PC, absent du cadre du concours"),
    "C23": (C, ES, "Groupes caractéristiques et nomenclature", 2, ""),
    "C24": (C, ES, "Estérification et hydrolyse : K, composition, rendement", 2, ""),
    "C25": (C, ES, "Améliorer le rendement : excès, élimination d'un produit", 2, ""),
    "C26": (C, ES, "Anhydride et chlorure d'acyle", 1, "le chlorure d'acyle est tombé en 2026, absent des cadres"),
    "C27": (C, ES, "Hydrolyse basique et savons", 2, ""),
    "C28": (C, ES, "Montages, techniques et sécurité", 2, ""),
    "C29": (C, TH, "ΔH, ΔS, ΔG et spontanéité", 0, "tombé en 2024, 2025 et 2026, absent des cadres"),
    "C30": (C, QM, "Quantité de matière, concentration, dilution", 2, ""),
    # ---------- Maths ----------
    "M01": (M, SU, "Suites arithmétiques et géométriques, sommes, produits", 2, ""),
    "M02": (M, SU, "Suites récurrentes, suite auxiliaire", 2, ""),
    "M03": (M, SU, "Limite d'une suite", 2, ""),
    "M04": (M, LI, "Limites de fonctions : formes indéterminées", 2, ""),
    "M05": (M, LI, "Continuité, valeurs intermédiaires, bijection", 2, ""),
    "M15": (M, LI, "Limites avec ln et exp", 2, ""),
    "M06": (M, DE, "Dérivabilité et calcul de dérivées", 2, ""),
    "M07": (M, DE, "Tangente", 2, ""),
    "M08": (M, DE, "Variations, extremums, inégalités, convexité", 2, ""),
    "M09": (M, DE, "Asymptotes, centre et axe de symétrie", 2, ""),
    "M10": (M, DE, "Fonction réciproque", 2, ""),
    "M11": (M, LN, "Ensemble de définition", 2, ""),
    "M12": (M, LN, "ln : calculs, équations, inéquations", 2, ""),
    "M13": (M, LN, "exp et puissances : calculs, équations", 2, ""),
    "M14": (M, LN, "Logarithme décimal", 2, ""),
    "M37": (M, LN, "Équations et calculs algébriques de base", 2, ""),
    "M16": (M, IN, "Primitives", 2, ""),
    "M17": (M, IN, "Calcul d'une intégrale", 2, ""),
    "M18": (M, IN, "Intégration par parties", 2, ""),
    "M19": (M, IN, "Propriétés de l'intégrale, aire, valeur moyenne", 2, ""),
    "M20": (M, ED, "y' = a·y + b", 2, ""),
    "M21": (M, ED, "y'' + a·y' + b·y = 0", 2, ""),
    "M22": (M, CX, "Forme algébrique, conjugué, module", 2, ""),
    "M23": (M, CX, "Forme exponentielle, argument, puissances", 2, ""),
    "M24": (M, CX, "Équations dans ℂ", 2, ""),
    "M25": (M, CX, "Ensembles de points et géométrie avec les complexes", 2, ""),
    "M26": (M, CX, "Translation, homothétie, rotation", 2, ""),
    "M27": (M, CX, "Linéarisation", 2, ""),
    "M28": (M, CX, "Racines de l'unité et sommes", 2, ""),
    "M29": (M, GE, "Droites et plans de l'espace, orthogonalité", 1, ""),
    "M30": (M, GE, "Sphère", 1, ""),
    "M31": (M, GE, "Distance d'un point à un plan, à une droite", 1, ""),
    "M32": (M, GE, "Produit vectoriel, aire, coplanarité", 1, ""),
    "M33": (M, PR, "Dénombrement", 2, ""),
    "M34": (M, PR, "Probabilités : tirages, réunion, contraire", 2, ""),
    "M35": (M, PR, "Probabilités conditionnelles, indépendance", 2, ""),
    "M36": (M, PR, "Variable aléatoire, loi binomiale", 2, ""),
}

# Notion principale (puis secondaires) de chaque question des concours nationaux.
# 2022 : Q67 à Q69 absentes du scan.
NATIONAL = {
    2020: "S20 S13 S29 S22 S31 S19 S42 S21 S38 S43 S29 S37 S28 S22 S33 S40 S24 S26 S30 S26 "
          "P03 P02 P02 P05,P06 P06 P38 P02 P02 P02 P02 P07 P07 P09 P10,P11 P09 P11 P11 P10 P09 P08 "
          "C03 C05 C04 C01 C05 C06 C03 C12 C10 C11 C17 C17 C17 C11 C14 C14 C11 C14 C17 C17 "
          "M23 M27 M03 M11 M06 M25 M23 M03 M01 M06 M16 M17 M25 M02 M15 M08 M10 M18 M08 M04",
    2021: "S01 S10 S17 S20 S22 S29 S29 S31 S34 S41 S11 S20 S30 S30 S04 S24 S32 S31 S33 S40 "
          "P03 P02 P02 P02 P02 P07 P07 P09 P10 P10 P10 P11 P13,P11 P17 P20 P20 P21 P19 P19 P19 "
          "C03 C05 C04 C03,C05 C03 C06 C12 C10 C17 C16 C11 C15 C16 C16 C16 C09 C11 C11 C13 C14 "
          "M04 M06 M23 M01 M05 M22 M04 M02 M17 M16 M23 M17 M01 M17 M25 M02 M06 M19 M24 M05",
    2022: "S10 S11 S27 S24 S17 S31 S34 S42 S44 S53 S11 S04 S30 S31 S15 S35 S29 S40 S49 S54 "
          "P03 P02 P07 P07 P09 P10 P12 P19 P21 P20 P20 P23 P23 P24 P33 P33 P33 P35 P34 P34 "
          "C03 C05 C06 C04 C12 C11 C14,C15 C14 C16 C16 C18 C18,C14 C21 C18 C21 C28 C23 C24 C24 C26 "
          "M24 M20 M23 M03 M29 M23 - - - M22 M25 M03 M34 M16 M17 M01 M06 M18 M07 M02",
    2023: "S03 S04 S11,S08,S10 S01 S13 S28,S17 S15,S16 S34 S26 S15,S17,S27 S21 S38,S37 S53 S47 "
          "P05 P07 P07 P09 P11 P11 P10 P09 P31 P31 P31 P22 P22 P22 "
          "C04 C05 C17 C10 C01 C07 C07 C20 C20,C21 C23 C23 C23 C23 C24 "
          "M23 M23 M25 M01 M01 M04 M15 M07 M11 M17 M17 M29 M06 M36",
    2024: "S04,S03,S05 S03 S11,S05 S25 S17 S23 S38 S36 S33 S36 S34,S36 S48 S57 S50,S51 "
          "P07 P07 P07 P09 P10 P11 P13,P10 P11 P32 P32 P32 P39 P19 P19 "
          "C02 C02 C02 C02 C08 C13 C13 C19 C19 C19 C29 C29 C29 C13,C18 "
          "M06 M09 M07 M23 M28 M30 M33 M34 M03 M02 M13 M16 M11 M05",
    2025: "S01 S04 S10 S44 S47 S48 S20 S37 S38 S39 S34 S19 S19 S36 "
          "P34 P34 P34 P34,P35 P23 P23 P23 P24 P10 P11 P11 P10 P05 P06 "
          "C04 C02 C08 C13 C13 C19 C29 C19 C09 C14 C09,C03 C01 C03 C04 "
          "M17 M17 M02 M22 M28 M05 M08 M13 M35 M34 M32 M32 M07 M23",
    2026: "S05,S04 S04,S05 S11 S07 S49,S51 S50 S12 S13 S16 S15 S36,S19 S19,S21 S24 S38 "
          "P07 P05 P06 P30 P30 P29 P10 P10 P13 P13 P13 P20 P20 P20 "
          "C13 C13 C08 C19 C04 C02 C29 C23 C26 C19 C14 C22 C22 C22 "
          "M04 M06 M09 M31 M12 M37 M12 M16 M13 M23 M02 M35 M19 M33",
}


def national():
    """{notion: {année: [numéros]}} (notion principale seulement)."""
    r = {k: {} for k in NOTIONS}
    for an, t in NATIONAL.items():
        for i, x in enumerate(t.split(), 1):
            if x != "-":
                r[x.split(",")[0]].setdefault(an, []).append(i)
    return r


if __name__ == "__main__":
    for an, t in NATIONAL.items():
        n = t.split(); assert len(n) == (80 if an < 2023 else 56), (an, len(n))
        for x in n:
            for c in x.split(","):
                assert c == "-" or c in NOTIONS, (an, c)
    N = national()
    for code, (mat, ch, lib, vu, hors) in NOTIONS.items():
        a = sum(len(v) for k, v in N[code].items() if k < 2023); b = sum(len(v) for k, v in N[code].items() if k >= 2023)
        print(f"{code} vu={vu} 2020-22:{a:2} 2023-26:{b:2}  {lib}" + (f"   [{hors}]" if hors else ""))
