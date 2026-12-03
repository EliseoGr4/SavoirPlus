"""Données de démonstration (contenus d'exemple fictifs, alignés sur les maquettes)."""

# (branche, domaine, description du domaine, [(matière, description, [cours...])])
# cours = (titre, description, statut, date de publication AAAA-MM-JJ, auteur)
CATALOG = [
    ("Informatique", "Développement web", "Langages, frameworks et bonnes pratiques côté serveur et navigateur.", [
        ("Python", "Le langage polyvalent pour débuter la programmation.", [
            ("Variables, types et opérateurs", "Premiers pas : types de base, affectation, conversions et opérateurs.", "published", "2026-11-02", "mehdi"),
            ("Structures de contrôle", "Conditions, boucles et gestion des cas limites.", "published", "2026-11-04", "mehdi"),
            ("Fonctions et modules", "Définir, documenter et réutiliser du code.", "published", "2026-11-09", "mehdi"),
            ("Programmation orientée objet", "Classes, héritage et encapsulation.", "draft", "2026-11-16", "sophie"),
        ]),
        ("JavaScript", "Le langage du navigateur.", [
            ("Les bases de JavaScript", "Variables, types, fonctions et opérateurs.", "published", "2026-11-10", "sophie"),
            ("Manipuler le DOM", "Sélectionner des éléments et réagir aux événements.", "published", "2026-11-12", "sophie"),
        ]),
        ("Django", "Le framework web Python.", [
            ("Django : modèles", "Décrire ses données avec l’ORM de Django.", "draft", "2026-11-20", "mehdi"),
        ]),
    ]),
    ("Informatique", "Données", "Stockage, interrogation et analyse des données.", [
        ("Bases de données et SQL", "Modéliser et interroger une base relationnelle.", [
            ("Modèle relationnel", "Tables, clés primaires et clés étrangères.", "published", "2026-11-08", "sophie"),
            ("Requêtes SELECT", "Sélectionner, filtrer, trier et agréger.", "published", "2026-11-10", "sophie"),
            ("Jointures", "Relier plusieurs tables.", "published", "2026-11-11", "sophie"),
            ("Normalisation", "Éviter la redondance des données.", "draft", "2026-11-19", "mehdi"),
        ]),
        ("Statistiques descriptives", "Résumer et visualiser des données.", [
            ("Moyenne, médiane et mode", "Les indicateurs de tendance centrale.", "published", "2026-11-13", "sophie"),
            ("Dispersion et écart-type", "Mesurer l’étalement des données.", "published", "2026-11-17", "sophie"),
        ]),
        ("Introduction à l’analyse", "Premières analyses de jeux de données.", [
            ("Lire un jeu de données", "Variables, observations et types de données.", "published", "2026-11-18", "mehdi"),
        ]),
    ]),
    ("Sciences", "Mathématiques", "Les outils mathématiques de base.", [
        ("Algèbre", "Équations et identités remarquables.", [
            ("Équations du premier degré", "Résoudre des équations simples.", "published", "2026-11-05", "mehdi"),
        ]),
    ]),
    ("Gestion", "Comptabilité", "Comprendre et lire les documents comptables.", [
        ("Comptabilité générale", "Les fondamentaux de la comptabilité d’entreprise.", [
            ("Comprendre le bilan comptable", "Actif, passif et équilibre du bilan.", "published", "2026-11-06", "sophie"),
        ]),
    ]),
]

E, M, H = "easy", "medium", "hard"

# titre du cours -> niveau -> [(énoncé, [choix], index de la bonne réponse (0 à 3), explication)]
QUESTIONS = {
    "Variables, types et opérateurs": {
        E: [
            ("Quel type Python représente 3.14 ?", ["int", "float", "str", "bool"], 1, "Les nombres à virgule sont de type float."),
            ("Quelle instruction affiche « Bonjour » à l’écran ?", ['echo("Bonjour")', 'print("Bonjour")', 'console.log("Bonjour")', 'display("Bonjour")'], 1, "En Python, on utilise la fonction print()."),
            ("Quelle est la valeur de x après x = 5 puis x = x + 2 ?", ["5", "2", "7", "52"], 2, "La seconde instruction ajoute 2 à la valeur actuelle de x."),
            ("Lequel de ces noms de variable est valide ?", ["2valeur", "ma-valeur", "ma_valeur", "class"], 2, "Un identifiant ne commence pas par un chiffre, ne contient pas de tiret et ne peut pas être un mot réservé."),
            ("Que renvoie 10 % 3 ?", ["3", "1", "0", "3.33"], 1, "L’opérateur % donne le reste de la division entière : 10 = 3 × 3 + 1."),
        ],
        M: [
            ("Quel est le type de la valeur True ?", ["int", "str", "bool", "float"], 2, "True et False sont de type bool."),
            ("Quelle instruction convertit “5” en entier ?", ['str(5)', 'int("5")', 'float("5")', '"5" + 0'], 1, "La fonction int() convertit une chaîne de chiffres en entier."),
            ("Que renvoie type(“12”) ?", ["int", "str", "float", "bool"], 1, "Les guillemets créent une chaîne de caractères : le type est str, même si le contenu ressemble à un nombre."),
            ("Quel est le résultat de l’expression 7 // 2 + 7 % 2 en Python ?", ["3", "4", "4.5", "5"], 1, "7 // 2 vaut 3 et 7 % 2 vaut 1 ; 3 + 1 = 4."),
            ("Quel opérateur élève à une puissance ?", ["^", "**", "//", "%"], 1, "En Python, ** est l’opérateur de puissance."),
            ("Que vaut 2 ** 3 ** 2 ?", ["64", "512", "36", "128"], 1, "** est associatif à droite : 3 ** 2 = 9, puis 2 ** 9 = 512."),
        ],
        H: [
            ("Que renvoie bool(“False”) ?", ["False", "True", "Une erreur", "None"], 1, "Toute chaîne non vide est évaluée à True, quel que soit son contenu."),
            ("Que vaut 0.1 + 0.2 == 0.3 ?", ["True", "False", "Une erreur", "None"], 1, "Les flottants sont représentés en binaire de façon approchée : 0.1 + 0.2 vaut 0.30000000000000004."),
            ("Que renvoie int(3.99) ?", ["4", "3", "3.99", "Une erreur"], 1, "int() tronque la partie décimale sans arrondir."),
        ],
    },
    "Structures de contrôle": {
        E: [
            ("Quel mot-clé démarre une condition en Python ?", ["when", "if", "check", "case"], 1, "Une condition commence par if."),
            ("Combien d’itérations réalise for i in range(3) ?", ["2", "3", "4", "0"], 1, "range(3) produit 0, 1 et 2 : trois valeurs."),
            ("Quel mot-clé interrompt immédiatement une boucle ?", ["stop", "exit", "break", "continue"], 2, "break quitte la boucle en cours."),
            ("Comment Python délimite-t-il un bloc de code ?", ["Par des accolades", "Par l’indentation", "Par des points-virgules", "Par des parenthèses"], 1, "L’indentation fait partie de la syntaxe."),
        ],
        M: [
            ("Que fait continue dans une boucle ?", ["Termine la boucle", "Passe à l’itération suivante", "Relance la boucle depuis le début", "Quitte le programme"], 1, "continue saute le reste de l’itération et passe à la suivante."),
            ("Après x = 0 puis while x < 3: x += 1, quelle est la valeur de x ?", ["2", "3", "4", "0"], 1, "La boucle s’arrête dès que x atteint 3."),
            ("Que vaut [i for i in range(5) if i % 2 == 0] ?", ["[0, 2, 4]", "[1, 3]", "[2, 4]", "[0, 1, 2, 3, 4]"], 0, "On ne garde que les valeurs paires de 0 à 4."),
            ("Quand le bloc else d’une boucle for s’exécute-t-il ?", ["Si la boucle se termine sans break", "À chaque itération", "Seulement si la boucle n’a aucune itération", "Jamais"], 0, "Le else d’une boucle s’exécute quand elle n’a pas été interrompue par un break."),
        ],
    },
    "Fonctions et modules": {
        E: [
            ("Quel mot-clé définit une fonction ?", ["function", "def", "fun", "method"], 1, "def introduit la définition d’une fonction."),
            ("Quelle instruction renvoie une valeur depuis une fonction ?", ["output", "return", "print", "exit"], 1, "return renvoie la valeur à l’appelant."),
            ("Comment importe-t-on le module math ?", ["include math", "using math", "import math", "require('math')"], 2, "On écrit import math."),
            ("Que renvoie une fonction sans instruction return ?", ["0", "None", "Une chaîne vide", "Une erreur"], 1, "Par défaut, une fonction renvoie None."),
        ],
    },
    "Programmation orientée objet": {
        M: [
            ("Quelle méthode initialise un objet à sa création ?", ["__create__", "__init__", "__start__", "__build__"], 1, "__init__ est le constructeur d’initialisation."),
            ("Quel nom désigne conventionnellement l’instance courante dans une méthode ?", ["this", "self", "me", "instance"], 1, "Par convention, le premier paramètre d’une méthode s’appelle self."),
            ("Comment une classe B hérite-t-elle d’une classe A ?", ["class B extends A:", "class B(A):", "class B inherits A:", "class B : A"], 1, "On place la classe parente entre parenthèses."),
        ],
    },
    "Les bases de JavaScript": {
        E: [
            ("Quel mot-clé déclare une variable non réassignable ?", ["var", "let", "const", "fixed"], 2, "const interdit la réassignation."),
            ("Quel opérateur compare la valeur et le type ?", ["==", "===", "=", "!="], 1, "=== est l’égalité stricte."),
            ("Que renvoie typeof 42 ?", ["\"integer\"", "\"number\"", "\"float\"", "\"numeric\""], 1, "JavaScript ne distingue pas entiers et flottants : le type est number."),
            ("Comment écrit-on un commentaire sur une ligne ?", ["# commentaire", "// commentaire", "<!-- commentaire -->", "-- commentaire"], 1, "Les commentaires de ligne commencent par //."),
        ],
    },
    "Manipuler le DOM": {
        E: [
            ("Quelle méthode sélectionne un élément par son id ?", ["document.getElementById()", "document.findId()", "document.select()", "document.byId()"], 0, "getElementById() renvoie l’élément portant cet identifiant."),
            ("Quelle méthode attache un gestionnaire d’événement ?", ["addEventListener()", "onEvent()", "attachEvent()", "listen()"], 0, "addEventListener() est la méthode standard."),
            ("Que représente le DOM ?", ["Une base de données", "La représentation en arbre du document HTML", "Un serveur web", "Un framework CSS"], 1, "Le Document Object Model expose la page sous forme d’arbre d’objets."),
        ],
    },
    "Modèle relationnel": {
        E: [
            ("Que garantit une clé primaire ?", ["Qu’une colonne est numérique", "L’unicité et l’identification d’une ligne", "Que la table est triée", "Que la colonne est chiffrée"], 1, "Elle identifie chaque ligne de façon unique."),
            ("Une clé étrangère référence…", ["une colonne de la même ligne", "la clé primaire d’une table", "un index", "un fichier"], 1, "Elle établit le lien avec la clé primaire d’une autre table."),
            ("Dans le modèle relationnel, une ligne d’une table s’appelle…", ["un attribut", "un n-uplet (tuple)", "un domaine", "une relation"], 1, "Un n-uplet représente une occurrence."),
        ],
    },
    "Requêtes SELECT": {
        E: [
            ("Quelle clause filtre les lignes ?", ["ORDER BY", "WHERE", "GROUP BY", "LIMIT"], 1, "WHERE applique une condition sur les lignes."),
            ("Quelle requête sélectionne toutes les colonnes de la table client ?", ["SELECT client FROM *", "SELECT * FROM client", "GET ALL FROM client", "SELECT ALL client"], 1, "La syntaxe est SELECT * FROM client."),
            ("Quelle clause trie le résultat ?", ["SORT", "ORDER BY", "GROUP BY", "ARRANGE"], 1, "ORDER BY définit l’ordre du résultat."),
            ("Quel mot-clé supprime les doublons ?", ["UNIQUE", "DISTINCT", "SINGLE", "DEDUP"], 1, "SELECT DISTINCT élimine les lignes identiques."),
        ],
        M: [
            ("Quelle fonction compte les lignes d’une table ?", ["SUM(*)", "COUNT(*)", "TOTAL(*)", "NUMBER(*)"], 1, "COUNT(*) renvoie le nombre de lignes."),
            ("Quelle clause filtre sur le résultat d’une agrégation ?", ["WHERE", "HAVING", "FILTER", "LIMIT"], 1, "HAVING s’applique après GROUP BY, alors que WHERE s’applique avant."),
            ("Que sélectionne LIKE 'A%' ?", ["Les valeurs égales à A", "Les valeurs commençant par A", "Les valeurs finissant par A", "Les valeurs contenant A"], 1, "Le symbole % remplace n’importe quelle suite de caractères."),
        ],
    },
    "Jointures": {
        E: [
            ("Quelle jointure ne garde que les lignes ayant une correspondance dans les deux tables ?", ["LEFT JOIN", "INNER JOIN", "FULL JOIN", "CROSS JOIN"], 1, "INNER JOIN ne retient que les correspondances."),
            ("Que conserve un LEFT JOIN ?", ["Seulement la table de droite", "Toutes les lignes de la table de gauche", "Seulement les correspondances", "Aucune ligne sans correspondance"], 1, "Les lignes de gauche sans correspondance sont conservées (valeurs NULL à droite)."),
            ("Quel mot-clé précise la condition de jointure ?", ["BY", "ON", "WITH", "AS"], 1, "La condition suit le mot-clé ON."),
        ],
    },
    "Moyenne, médiane et mode": {
        E: [
            ("Quelle est la moyenne de 2, 4 et 9 ?", ["4", "5", "6", "15"], 1, "La moyenne est la somme divisée par l’effectif : 15 / 3 = 5."),
            ("Quelle est la médiane de 3, 7, 1, 9, 5 ?", ["5", "7", "3", "1"], 0, "Rangées dans l’ordre (1, 3, 5, 7, 9), la valeur centrale est 5."),
            ("Le mode d’une série est…", ["la valeur la plus fréquente", "la plus grande valeur", "la valeur centrale", "l’écart moyen"], 0, "Le mode est la valeur qui apparaît le plus souvent."),
        ],
    },
    "Dispersion et écart-type": {
        E: [
            ("Quelle est l’étendue de la série 4, 10, 7, 1 ?", ["9", "10", "6", "3"], 0, "Étendue = maximum − minimum = 10 − 1 = 9."),
            ("Un écart-type nul signifie que…", ["toutes les valeurs sont égales", "la moyenne est nulle", "la série est vide", "les valeurs sont négatives"], 0, "Sans dispersion, chaque valeur est égale à la moyenne."),
            ("L’écart-type s’exprime…", ["dans l’unité des données", "toujours en pourcentage", "sans unité", "au carré de l’unité"], 0, "C’est la racine carrée de la variance : il retrouve l’unité des données."),
        ],
    },
    "Lire un jeu de données": {
        E: [
            ("Dans un tableau de données, une ligne correspond généralement à…", ["une observation", "une variable", "une moyenne", "un graphique"], 0, "Chaque ligne décrit un individu ou une observation."),
            ("L’âge d’une personne est une variable…", ["quantitative", "qualitative", "textuelle", "booléenne"], 0, "Elle prend des valeurs numériques mesurables."),
            ("La couleur des yeux est une variable…", ["qualitative", "quantitative continue", "quantitative discrète", "temporelle"], 0, "Elle décrit une catégorie, pas une quantité."),
        ],
    },
    "Équations du premier degré": {
        E: [
            ("Résoudre 2x + 6 = 10.", ["x = 1", "x = 2", "x = 3", "x = 8"], 1, "2x = 4, donc x = 2."),
            ("Résoudre 3x − 9 = 0.", ["x = −3", "x = 3", "x = 9", "x = 0"], 1, "3x = 9, donc x = 3."),
            ("Que vaut (a + b)² ?", ["a² + b²", "a² + 2ab + b²", "a² − 2ab + b²", "2a + 2b"], 1, "C’est une identité remarquable."),
        ],
    },
    "Comprendre le bilan comptable": {
        E: [
            ("Que représente l’actif d’un bilan ?", ["Ce que l’entreprise doit", "Ce que l’entreprise possède", "Le chiffre d’affaires", "Le résultat net"], 1, "L’actif recense les biens et créances de l’entreprise."),
            ("Quelle égalité est toujours vraie dans un bilan ?", ["Total actif = total passif", "Actif = charges", "Passif = produits", "Actif = résultat"], 0, "Le bilan est équilibré : total actif = total passif."),
            ("Les capitaux propres figurent…", ["à l’actif", "au passif", "dans le compte de résultat", "uniquement en annexe"], 1, "Ils font partie des ressources, donc du passif."),
        ],
    },
}

# Activité simulée : (apprenant, titre du cours, niveau, bonnes réponses, sans réponse, jours avant aujourd'hui)
ACTIVITY = [
    ("amina", "Fonctions et modules", E, 2, 0, 44),
    ("amina", "Modèle relationnel", E, 2, 0, 38),
    ("amina", "Jointures", E, 2, 0, 33),
    ("amina", "Requêtes SELECT", M, 2, 0, 27),
    ("amina", "Jointures", E, 3, 0, 24),
    ("amina", "Modèle relationnel", E, 3, 0, 20),
    ("amina", "Requêtes SELECT", E, 4, 0, 17),
    ("amina", "Moyenne, médiane et mode", E, 2, 0, 15),
    ("amina", "Dispersion et écart-type", E, 2, 0, 14),
    ("amina", "Lire un jeu de données", E, 3, 0, 14),
    ("amina", "Structures de contrôle", E, 3, 0, 12),
    ("amina", "Structures de contrôle", M, 3, 0, 9),
    ("amina", "Variables, types et opérateurs", E, 4, 0, 6),
    ("amina", "Variables, types et opérateurs", M, 4, 1, 3),
    ("amina", "Variables, types et opérateurs", E, 5, 0, 1),
    ("brice", "Variables, types et opérateurs", E, 3, 1, 20),
    ("brice", "Structures de contrôle", E, 3, 0, 13),
    ("brice", "Les bases de JavaScript", E, 2, 1, 6),
    ("brice", "Variables, types et opérateurs", M, 4, 0, 2),
    ("nadine", "Requêtes SELECT", E, 2, 1, 18),
    ("nadine", "Jointures", E, 1, 1, 9),
    ("nadine", "Fonctions et modules", E, 2, 0, 4),
    ("paul", "Comprendre le bilan comptable", E, 2, 0, 60),
]

# Lecture des PDF (apprenant, cours, part des pages lues de 0 à 1, jours)
READINGS = [
    ("amina", "Variables, types et opérateurs", 0.5, 0),
    ("amina", "Structures de contrôle", 0.25, 1),
    ("amina", "Requêtes SELECT", 0.8, 3),
    ("amina", "Fonctions et modules", 0.15, 5),
    ("amina", "Jointures", 1.0, 12),
    ("amina", "Modèle relationnel", 1.0, 20),
    ("brice", "Variables, types et opérateurs", 0.75, 2),
    ("nadine", "Requêtes SELECT", 0.5, 4),
]

# Contenu des PDF d'exemple : titre du cours -> [(titre de la page, [paragraphes])]
PAGES = {
    "Variables, types et opérateurs": [
        ("Notion 01 · Les variables : donner un nom à une valeur", [
            "Une variable est un nom qui désigne une valeur stockée en mémoire. En Python, on la crée avec le signe =.",
            "On peut ensuite réutiliser son nom dans le programme. Le nom est à gauche du signe =, la valeur à droite.",
            "Exemple : age = 20 puis print(age) affiche 20. La valeur d’une variable peut changer au fil du programme.",
            "Un nom de variable ne commence pas par un chiffre, ne contient ni espace ni tiret, et ne peut pas être un mot réservé (class, if…).",
        ]),
        ("Notion 02 · Les types de base", [
            "Python distingue plusieurs types de valeurs : int (nombres entiers), float (nombres à virgule), str (chaînes de caractères) et bool (True ou False).",
            "La fonction type() renvoie le type d’une valeur : type(3.14) renvoie float, type(\"12\") renvoie str.",
            "Les guillemets créent toujours une chaîne de caractères, même si son contenu ressemble à un nombre.",
        ]),
        ("Notion 03 · Les conversions", [
            "On convertit une valeur avec int(), float() ou str(). Par exemple int(\"5\") renvoie l’entier 5.",
            "int() tronque la partie décimale sans arrondir : int(3.99) renvoie 3.",
            "bool() renvoie False pour 0, une chaîne vide ou None, et True pour toute autre valeur : bool(\"False\") vaut True.",
        ]),
        ("Notion 04 · Les opérateurs", [
            "Opérateurs arithmétiques : + - * / ; // donne la division entière, % le reste, ** la puissance.",
            "Exemple : 7 // 2 vaut 3 et 7 % 2 vaut 1, donc 7 // 2 + 7 % 2 vaut 4.",
            "Le signe = affecte une valeur à une variable. Le double égal == compare deux valeurs et renvoie True ou False.",
            "Par exemple : age = 20 est une affectation ; age == 20 est une comparaison qui renvoie True.",
            "Attention aux flottants : 0.1 + 0.2 == 0.3 renvoie False à cause de l’arrondi binaire.",
        ]),
    ],
    "Structures de contrôle": [
        ("Les conditions", ["Une condition commence par if, suivie éventuellement de elif et else.", "Le bloc exécuté est délimité par l’indentation : quatre espaces par niveau."]),
        ("La boucle for", ["for parcourt une séquence : for i in range(3) produit 0, 1 et 2.", "range(début, fin, pas) génère des entiers ; la borne de fin est exclue."]),
        ("La boucle while", ["while répète un bloc tant que sa condition est vraie.", "Exemple : x = 0 puis while x < 3: x += 1 ; la boucle s’arrête quand x vaut 3."]),
        ("break, continue et else", ["break quitte immédiatement la boucle ; continue passe à l’itération suivante.", "Le bloc else d’une boucle s’exécute si elle se termine sans break."]),
    ],
    "Requêtes SELECT": [
        ("Sélectionner", ["SELECT * FROM client sélectionne toutes les colonnes de la table client.", "On peut lister les colonnes voulues : SELECT nom, ville FROM client."]),
        ("Filtrer", ["WHERE filtre les lignes : SELECT * FROM client WHERE ville = 'Douala'.", "LIKE 'A%' sélectionne les valeurs commençant par A ; % remplace une suite de caractères."]),
        ("Trier et dédoublonner", ["ORDER BY trie le résultat, ASC ou DESC.", "SELECT DISTINCT élimine les lignes identiques."]),
        ("Agréger", ["COUNT(*) compte les lignes ; SUM, AVG, MIN et MAX calculent des agrégats.", "GROUP BY regroupe les lignes ; HAVING filtre après l’agrégation, alors que WHERE filtre avant."]),
        ("Synthèse", ["Ordre d’écriture : SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY.", "Testez chaque clause pas à pas pour comprendre son effet."]),
    ],
    "Jointures": [
        ("Pourquoi joindre ?", ["Une jointure relie les lignes de deux tables à l’aide d’une condition, souvent clé étrangère = clé primaire.", "La condition de jointure suit le mot-clé ON."]),
        ("INNER JOIN", ["INNER JOIN ne garde que les lignes ayant une correspondance dans les deux tables."]),
        ("LEFT JOIN", ["LEFT JOIN conserve toutes les lignes de la table de gauche ; les colonnes de droite valent NULL sans correspondance."]),
    ],
}
