"""Comptes du jeu de données réaliste (noms et adresses fictifs).

Apprenant : (prénom, nom, e-mail, niveau d'études, filière, domaines suivis, aisance 0-1, assiduité 0-1,
             inscrit il y a N jours, dernière connexion il y a N jours, statut)
- domaines suivis : le premier est le domaine principal (tous ses cours sont tentés si l'assiduité est élevée) ;
- aisance : probabilité de base de bien répondre ; assiduité : part des cours tentés et des pages lues ;
- statut : "active", "inactive" (désactivé) ou "invited" (invitation en attente, aucune activité).
"""

ADMINS = [
    ("mehdi", "Mehdi", "Kaci", "mehdi.kaci@exemple.fr", 160),
    ("sophie", "Sophie", "Roux", "s.roux@exemple.fr", 150),
]

LEARNERS = [
    ("Amina", "Benali", "amina.benali@exemple.fr", "Master 1", "Data", ["Données", "Développement web"], 0.86, 0.95, 92, 0, "active"),
    ("Brice", "Mballa", "brice.mballa@exemple.fr", "Licence 3", "Informatique", ["Développement web", "Données"], 0.74, 0.85, 75, 1, "active"),
    ("Nadine", "Tchoumi", "nadine.t@exemple.fr", "Licence 2", "Gestion", ["Comptabilité", "Management"], 0.66, 0.70, 70, 1, "active"),
    ("Kevin", "Tchakounté", "kevin.tchakounte@exemple.fr", "Licence 1", "Informatique", ["Développement web"], 0.55, 0.60, 64, 3, "active"),
    ("Marie-Claire", "Ebanda", "mc.ebanda@exemple.fr", "Master 2", "Finance", ["Comptabilité", "Mathématiques"], 0.90, 1.00, 88, 0, "active"),
    ("Ibrahim", "Moussa", "ibrahim.moussa@exemple.fr", "Licence 2", "Physique", ["Physique", "Mathématiques"], 0.81, 0.95, 80, 2, "active"),
    ("Grâce", "Mbarga", "grace.mbarga@exemple.fr", "Licence 3", "Langues étrangères appliquées", ["Anglais", "Communication"], 0.84, 1.00, 77, 0, "active"),
    ("Yannick", "Nana", "yannick.nana@exemple.fr", "BTS", "Commerce", ["Management", "Anglais"], 0.62, 0.65, 59, 6, "active"),
    ("Fatou", "Diallo", "fatou.diallo@exemple.fr", "Master 1", "Statistiques", ["Données", "Mathématiques"], 0.88, 0.90, 85, 1, "active"),
    ("Hervé", "Kamga", "herve.kamga@exemple.fr", "Licence 3", "Génie électrique", ["Physique"], 0.70, 0.80, 68, 4, "active"),
    ("Sandrine", "Atangana", "sandrine.atangana@exemple.fr", "Professionnel", "Ressources humaines", ["Communication", "Management"], 0.78, 0.90, 73, 2, "active"),
    ("Rodrigue", "Essomba", "rodrigue.essomba@exemple.fr", "Licence 1", "Informatique", ["Données", "Développement web"], 0.45, 0.55, 55, 9, "active"),
    ("Laetitia", "Ndongo", "laetitia.ndongo@exemple.fr", "Licence 2", "Communication", ["Communication", "Anglais"], 0.80, 0.95, 66, 1, "active"),
    ("Arnaud", "Takam", "arnaud.takam@exemple.fr", "Master 1", "Management de projet", ["Management", "Comptabilité"], 0.83, 1.00, 62, 0, "active"),
    ("Mireille", "Ewane", "mireille.ewane@exemple.fr", "Licence 3", "Marketing", ["Management", "Communication"], 0.60, 0.65, 50, 5, "active"),
    ("Boris", "Ngando", "boris.ngando@exemple.fr", "Licence 2", "Mathématiques", ["Mathématiques", "Physique"], 0.72, 0.85, 47, 2, "active"),
    ("Estelle", "Fouda", "estelle.fouda@exemple.fr", "BTS", "Comptabilité", ["Comptabilité"], 0.52, 0.60, 40, 12, "active"),
    ("Cédric", "Owona", "cedric.owona@exemple.fr", "Licence 3", "Informatique", ["Développement web", "Anglais"], 0.79, 0.90, 35, 1, "active"),
    ("Paul", "Ndzana", "p.ndzana@exemple.fr", "Licence 1", "Gestion", ["Comptabilité"], 0.40, 0.30, 120, 50, "inactive"),
    ("Linda", "Abena", "linda.abena@exemple.fr", "Licence 1", "Biologie", [], 0.0, 0.0, 3, None, "invited"),
]

REVIEW_COMMENTS = {
    5: ["Très clair, les exemples aident vraiment.", "Excellent cours, le résumé PDF est parfait pour réviser.",
        "Enfin compris ! Les quiz difficiles sont un bon défi.", "Bien structuré, on progresse vite."],
    4: ["Bon cours, j'aurais aimé quelques exercices de plus.", "Clair dans l'ensemble, la dernière partie va un peu vite.",
        "Utile et concret.", ""],
    3: ["Correct, mais certains passages mériteraient plus d'exemples.", "Le niveau difficile du quiz est vraiment dur.", ""],
    2: ["Trop rapide pour un débutant.", ""],
}
