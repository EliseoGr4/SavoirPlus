"""Contenu des cours : branches Informatique et Sciences.

Format d'un cours (dict) :
  branch, domain, subject, title, description, author ("mehdi" | "sophie"), published (jours avant aujourd'hui),
  sections : [(titre, texte (paragraphes séparés par une ligne vide), exemple ou None)],
  summary  : [points à retenir],
  easy / medium / hard : [(énoncé, [choix...], index de la bonne réponse, explication)]
"""

COURSES = [
    # ======================================================================= INFORMATIQUE
    dict(
        branch="Informatique", domain="Développement web", subject="Python",
        title="Variables, types et opérateurs", author="mehdi", published=62,
        description="Stocker des valeurs, connaître les types de base et calculer avec les opérateurs de Python.",
        sections=[
            ("Les variables : donner un nom à une valeur",
             "Une variable est un nom qui désigne une valeur stockée en mémoire. En Python, on la crée avec le signe =, sans déclarer son type : l'interpréteur le déduit de la valeur.\n\n"
             "Le nom est à gauche du signe =, la valeur à droite. Une variable peut ensuite recevoir une nouvelle valeur au fil du programme.\n\n"
             "Un nom de variable commence par une lettre ou un tiret bas, ne contient ni espace ni tiret, et ne peut pas être un mot réservé (if, class, for...). Python distingue majuscules et minuscules : age et Age sont deux variables différentes.",
             "age = 20\nprenom = \"Nadine\"\nage = age + 1\nprint(prenom, age)   # Nadine 21"),
            ("Les types de base",
             "Les quatre types les plus courants sont int (nombre entier), float (nombre à virgule), str (chaîne de caractères) et bool (True ou False).\n\n"
             "La fonction type() renvoie le type d'une valeur. Les guillemets créent toujours une chaîne : \"12\" est un str, même si son contenu ressemble à un nombre.\n\n"
             "None représente l'absence de valeur ; il est souvent renvoyé par une fonction qui ne renvoie rien explicitement.",
             "type(3.14)    # <class 'float'>\ntype(\"12\")    # <class 'str'>\ntype(True)    # <class 'bool'>"),
            ("Les conversions",
             "On convertit une valeur avec int(), float(), str() ou bool(). C'est indispensable avec input(), qui renvoie toujours une chaîne.\n\n"
             "int() tronque la partie décimale sans arrondir : int(3.99) vaut 3. int(\"abc\") provoque une erreur ValueError.\n\n"
             "bool() renvoie False pour 0, 0.0, une chaîne vide \"\" et None ; toute autre valeur donne True, y compris la chaîne \"False\".",
             "annee = int(input(\"Année de naissance : \"))\nprint(2026 - annee)\nint(\"5\") + 1    # 6\nstr(5) + \"1\"    # '51'"),
            ("Les opérateurs",
             "Opérateurs arithmétiques : + - * / ; // donne la division entière, % le reste (modulo) et ** la puissance. La division / renvoie toujours un float.\n\n"
             "Opérateurs de comparaison : == (égal), != (différent), <, >, <=, >=. Ils renvoient un booléen. Ne confondez pas = (affectation) et == (comparaison).\n\n"
             "Opérateurs logiques : and, or, not. Les priorités suivent celles des mathématiques ; utilisez des parenthèses en cas de doute.",
             "7 // 2       # 3\n7 % 2        # 1\n2 ** 3       # 8\n7 / 2        # 3.5\nage == 20    # True ou False"),
        ],
        summary=[
            "Une variable associe un nom à une valeur avec le signe = ; le type est déduit automatiquement.",
            "Types de base : int, float, str, bool ; type() renvoie le type d'une valeur.",
            "input() renvoie toujours un str : convertir avec int() ou float() avant de calculer.",
            "// division entière, % reste, ** puissance ; / renvoie un float.",
            "= affecte une valeur, == compare deux valeurs.",
        ],
        easy=[
            ("Quel type Python représente la valeur 3.14 ?", ["int", "float", "str", "bool"], 1, "Un nombre à virgule est de type float."),
            ("Quelle instruction crée une variable age valant 20 ?", ["age == 20", "age = 20", "int age = 20", "20 = age"], 1, "On affecte une valeur avec un seul signe =."),
            ("Quel est le type de \"12\" ?", ["int", "str", "float", "bool"], 1, "Les guillemets créent une chaîne de caractères."),
            ("Lequel de ces noms de variable est valide ?", ["2nom", "mon-nom", "mon_nom", "class"], 2, "Pas de chiffre au début, pas de tiret, pas de mot réservé."),
        ],
        medium=[
            ("Que vaut 7 // 2 + 7 % 2 ?", ["3", "4", "4.5", "5"], 1, "7 // 2 = 3 et 7 % 2 = 1, donc 4."),
            ("Que renvoie int(3.99) ?", ["4", "3", "3.99", "Une erreur"], 1, "int() tronque la partie décimale sans arrondir."),
            ("Que vaut str(5) + \"1\" ?", ["6", "\"51\"", "51", "Une erreur"], 1, "Concaténer deux chaînes donne la chaîne \"51\"."),
            ("Quel est le type du résultat de 8 / 2 ?", ["int", "float", "str", "bool"], 1, "L'opérateur / renvoie toujours un float (4.0)."),
        ],
        hard=[
            ("Que vaut bool(\"False\") ?", ["False", "True", "None", "Une erreur"], 1, "Toute chaîne non vide est évaluée à True."),
            ("Que vaut 2 ** 3 ** 2 ?", ["64", "512", "36", "18"], 1, "** est associatif à droite : 3 ** 2 = 9, puis 2 ** 9 = 512."),
            ("Que produit int(\"3.5\") ?", ["3", "4", "3.5", "Une erreur ValueError"], 3, "int() n'accepte pas une chaîne décimale ; il faut passer par float()."),
            ("Que vaut -7 // 2 ?", ["-3", "-4", "-3.5", "3"], 1, "La division entière arrondit vers moins l'infini : -3.5 donne -4."),
        ],
    ),
    dict(
        branch="Informatique", domain="Développement web", subject="Python",
        title="Structures de contrôle", author="mehdi", published=55,
        description="Conditions, boucles for et while : donner de la logique à vos programmes.",
        sections=[
            ("Les conditions : if, elif, else",
             "Une condition exécute un bloc seulement si une expression est vraie. Le bloc est délimité par l'indentation (quatre espaces) ; les deux-points en fin de ligne sont obligatoires.\n\n"
             "elif permet d'enchaîner d'autres tests ; else traite tous les cas restants. Dès qu'une branche est vraie, les suivantes sont ignorées.",
             "note = 14\nif note >= 16:\n    print(\"Très bien\")\nelif note >= 10:\n    print(\"Admis\")\nelse:\n    print(\"Ajourné\")"),
            ("La boucle for",
             "for parcourt les éléments d'une séquence : liste, chaîne, ou plage de nombres produite par range().\n\n"
             "range(début, fin, pas) génère des entiers ; la borne de fin est exclue. range(3) produit 0, 1, 2 ; range(1, 10, 3) produit 1, 4, 7.",
             "for i in range(3):\n    print(i)          # 0 1 2\nfor lettre in \"oui\":\n    print(lettre)     # o u i"),
            ("La boucle while",
             "while répète un bloc tant que sa condition est vraie. Il faut s'assurer que la condition finit par devenir fausse, sinon la boucle est infinie.\n\n"
             "On l'utilise quand le nombre de tours n'est pas connu à l'avance, par exemple pour redemander une saisie jusqu'à ce qu'elle soit valide.",
             "x = 0\nwhile x < 3:\n    x += 1\nprint(x)   # 3"),
            ("break, continue et else",
             "break quitte immédiatement la boucle ; continue passe directement à l'itération suivante.\n\n"
             "Une boucle peut avoir un bloc else : il s'exécute si la boucle se termine normalement, sans break. C'est pratique pour une recherche qui échoue.",
             "for n in [3, 8, 11]:\n    if n % 2 == 0:\n        print(\"pair trouvé :\", n)\n        break\nelse:\n    print(\"aucun pair\")"),
        ],
        summary=[
            "if / elif / else : une seule branche exécutée, délimitée par l'indentation.",
            "for parcourt une séquence ; range(début, fin, pas) exclut la borne de fin.",
            "while répète tant que la condition est vraie : attention aux boucles infinies.",
            "break sort de la boucle, continue passe au tour suivant, else s'exécute sans break.",
        ],
        easy=[
            ("Quel mot-clé introduit une condition ?", ["for", "if", "def", "while"], 1, "if teste une condition."),
            ("Combien de valeurs produit range(5) ?", ["4", "5", "6", "0"], 1, "range(5) produit 0, 1, 2, 3, 4."),
            ("Quel mot-clé permet de sortir d'une boucle ?", ["stop", "exit", "break", "return"], 2, "break interrompt la boucle en cours."),
            ("Qu'est-ce qui délimite un bloc en Python ?", ["Les accolades", "L'indentation", "Les parenthèses", "Le mot end"], 1, "Python utilise l'indentation."),
        ],
        medium=[
            ("Combien de fois s'exécute : for i in range(2, 10, 3) ?", ["2", "3", "4", "8"], 1, "Valeurs produites : 2, 5, 8."),
            ("Que vaut x après : x = 0, puis while x < 10: x += 3 ?", ["9", "10", "12", "3"], 2, "x prend 3, 6, 9, 12 ; la boucle s'arrête à 12."),
            ("Que fait continue dans une boucle ?", ["Arrête le programme", "Passe à l'itération suivante", "Recommence la boucle depuis le début", "Ne fait rien"], 1, "Le reste du tour en cours est ignoré."),
            ("Avec note = 12, qu'affiche : if note >= 10: print('A') elif note >= 12: print('B') ?", ["A", "B", "A puis B", "Rien"], 0, "La première branche vraie est exécutée, les suivantes ignorées."),
        ],
        hard=[
            ("Quand s'exécute le bloc else d'une boucle for ?", ["Toujours", "Jamais", "Si la boucle se termine sans break", "Si la boucle est vide uniquement"], 2, "else est sauté en cas de break."),
            ("Que produit list(range(10, 0, -4)) ?", ["[10, 6, 2]", "[10, 6, 2, -2]", "[]", "[6, 2]"], 0, "Pas négatif : 10, 6, 2 ; 0 est exclu."),
            ("Combien de lignes affiche : for i in range(3): for j in range(i): print(i, j) ?", ["3", "6", "2", "9"], 0, "i=0 : 0 tour, i=1 : 1 tour, i=2 : 2 tours, soit 3."),
            ("Quelle boucle est infinie ?", ["while x < 5: x += 1", "while True: break", "while x < 5: print(x)", "for i in range(5): pass"], 2, "x n'est jamais modifié : la condition reste vraie."),
        ],
    ),
    dict(
        branch="Informatique", domain="Développement web", subject="Python",
        title="Fonctions et modules", author="mehdi", published=48,
        description="Découper un programme en fonctions réutilisables et utiliser les modules de Python.",
        sections=[
            ("Définir et appeler une fonction",
             "Une fonction regroupe des instructions sous un nom, pour les réutiliser. On la définit avec def, suivi du nom, des paramètres entre parenthèses et de deux-points.\n\n"
             "return renvoie un résultat à l'appelant et termine la fonction. Une fonction sans return renvoie None.",
             "def aire_rectangle(longueur, largeur):\n    return longueur * largeur\n\nprint(aire_rectangle(4, 3))   # 12"),
            ("Paramètres et valeurs par défaut",
             "Un paramètre peut avoir une valeur par défaut, utilisée si l'appel ne fournit pas d'argument. Les paramètres avec valeur par défaut se placent après les autres.\n\n"
             "On peut aussi nommer les arguments à l'appel, ce qui rend le code plus lisible et permet de changer leur ordre.",
             "def saluer(nom, formule=\"Bonjour\"):\n    return f\"{formule}, {nom} !\"\n\nsaluer(\"Aïcha\")                   # Bonjour, Aïcha !\nsaluer(\"Aïcha\", formule=\"Salut\")   # Salut, Aïcha !"),
            ("Portée des variables",
             "Une variable créée dans une fonction est locale : elle n'existe que pendant l'exécution de la fonction. Une variable définie hors de toute fonction est globale.\n\n"
             "Bonne pratique : faire entrer les données par les paramètres et les faire sortir par return, plutôt que modifier des variables globales.",
             None),
            ("Les modules",
             "Un module est un fichier Python qui regroupe des fonctions. import math donne accès à math.sqrt, math.pi... ; from math import sqrt importe un seul nom.\n\n"
             "La bibliothèque standard fournit de nombreux modules : random (hasard), datetime (dates), statistics (statistiques). Vos propres fichiers .py sont aussi des modules.",
             "import math\nfrom random import randint\n\nprint(math.sqrt(16))     # 4.0\nprint(randint(1, 6))     # nombre entre 1 et 6"),
        ],
        summary=[
            "def nom(paramètres): définit une fonction ; return renvoie le résultat.",
            "Sans return, une fonction renvoie None.",
            "Les paramètres par défaut se placent après les autres ; les arguments peuvent être nommés.",
            "Variables locales à la fonction ; préférer paramètres et return aux variables globales.",
            "import module ou from module import nom pour réutiliser du code.",
        ],
        easy=[
            ("Quel mot-clé définit une fonction ?", ["func", "def", "function", "lambda"], 1, "On écrit def nom():"),
            ("Quelle instruction renvoie une valeur depuis une fonction ?", ["print", "return", "yield", "break"], 1, "return renvoie le résultat à l'appelant."),
            ("Comment importe-t-on le module math ?", ["include math", "import math", "using math", "require math"], 1, "On écrit import math."),
            ("Que renvoie une fonction sans instruction return ?", ["0", "None", "Une chaîne vide", "Une erreur"], 1, "Par défaut, une fonction renvoie None."),
        ],
        medium=[
            ("Avec def f(a, b=2): return a * b, que vaut f(3) ?", ["3", "5", "6", "Une erreur"], 2, "b prend sa valeur par défaut 2 : 3 * 2 = 6."),
            ("Quelle définition est correcte ?", ["def f(a=1, b):", "def f(a, b=1):", "def f(a=1 b=2):", "def f a, b:"], 1, "Les paramètres par défaut se placent après les autres."),
            ("Après from math import sqrt, comment calcule-t-on la racine de 9 ?", ["math.sqrt(9)", "sqrt(9)", "math(9)", "sqrt.math(9)"], 1, "Le nom sqrt est importé directement."),
            ("Que vaut saluer(\"Ali\", formule=\"Salut\") si def saluer(nom, formule=\"Bonjour\"): return formule + \" \" + nom ?", ["Bonjour Ali", "Salut Ali", "Ali Salut", "Une erreur"], 1, "L'argument nommé remplace la valeur par défaut."),
        ],
        hard=[
            ("Que se passe-t-il : def f(): x = 5 ; f() ; print(x) (x non défini ailleurs) ?", ["Affiche 5", "Affiche None", "NameError", "Affiche 0"], 2, "x est local à f : il n'existe pas en dehors."),
            ("Que renvoie : def f(n): if n > 0: return \"positif\" avec f(-2) ?", ["\"positif\"", "None", "False", "Une erreur"], 1, "Aucun return n'est atteint : la fonction renvoie None."),
            ("Quel module fournit la fonction mean() pour calculer une moyenne ?", ["math", "random", "statistics", "datetime"], 2, "statistics.mean calcule la moyenne."),
            ("Que vaut len(saluer.__name__) si def saluer(): pass ?", ["0", "6", "7", "Une erreur"], 1, "__name__ vaut \"saluer\", soit 6 caractères."),
        ],
    ),
    dict(
        branch="Informatique", domain="Développement web", subject="JavaScript",
        title="Les bases de JavaScript", author="sophie", published=41,
        description="Variables, types, fonctions et manipulation simple de la page web avec JavaScript.",
        sections=[
            ("Déclarer des variables",
             "JavaScript déclare les variables avec let (valeur modifiable) ou const (référence non réassignable). var est l'ancienne syntaxe, à éviter dans un code moderne.\n\n"
             "Les instructions se terminent par un point-virgule (recommandé) et les blocs sont délimités par des accolades.",
             "let score = 0;\nconst nom = \"Brice\";\nscore = score + 10;\nconsole.log(nom, score);   // Brice 10"),
            ("Les types et les comparaisons",
             "Types principaux : number (entiers et décimaux), string, boolean, undefined, null, object.\n\n"
             "typeof renvoie le type d'une valeur. Pour comparer, utilisez === (valeur et type) plutôt que == qui convertit les types : \"5\" == 5 vaut true, mais \"5\" === 5 vaut false.",
             "typeof 42          // \"number\"\ntypeof \"42\"        // \"string\"\n\"5\" === 5          // false"),
            ("Les fonctions",
             "Une fonction se déclare avec function ou, plus souvent aujourd'hui, sous forme de fonction fléchée. return renvoie le résultat.",
             "function carre(x) {\n  return x * x;\n}\nconst double = (x) => x * 2;\ncarre(4);    // 16\ndouble(4);   // 8"),
            ("Interagir avec la page",
             "Le navigateur expose la page sous forme d'arbre : le DOM. document.querySelector() sélectionne un élément ; on modifie son texte avec textContent.\n\n"
             "addEventListener() exécute une fonction quand un événement se produit, par exemple un clic sur un bouton.",
             "const bouton = document.querySelector(\"#valider\");\nbouton.addEventListener(\"click\", () => {\n  document.querySelector(\"#message\").textContent = \"Merci !\";\n});"),
        ],
        summary=[
            "let pour une valeur modifiable, const pour une référence fixe ; éviter var.",
            "typeof renvoie le type ; préférer === à == pour comparer.",
            "Fonctions classiques ou fléchées : (x) => x * 2.",
            "querySelector sélectionne un élément ; addEventListener réagit aux événements.",
        ],
        easy=[
            ("Quel mot-clé déclare une constante ?", ["let", "var", "const", "static"], 2, "const déclare une référence non réassignable."),
            ("Que renvoie typeof 42 ?", ["\"int\"", "\"number\"", "\"integer\"", "\"float\""], 1, "Tous les nombres sont de type number."),
            ("Quelle fonction affiche un message dans la console ?", ["print()", "echo()", "console.log()", "write()"], 2, "console.log affiche dans la console du navigateur."),
            ("Que délimitent les accolades { } ?", ["Une chaîne", "Un bloc d'instructions", "Un commentaire", "Un tableau"], 1, "Les accolades délimitent les blocs."),
        ],
        medium=[
            ("Que vaut \"5\" === 5 ?", ["true", "false", "undefined", "Une erreur"], 1, "=== compare aussi le type : string et number diffèrent."),
            ("Que vaut \"5\" == 5 ?", ["true", "false", "undefined", "Une erreur"], 0, "== convertit les types avant de comparer."),
            ("Que renvoie ((x) => x * 2)(5) ?", ["5", "10", "25", "undefined"], 1, "La fonction fléchée double son argument."),
            ("Quelle méthode associe une fonction au clic sur un bouton ?", ["onClick()", "addEventListener()", "listen()", "bind()"], 1, "addEventListener(\"click\", fonction)."),
        ],
        hard=[
            ("Que se passe-t-il : const n = 1; n = 2; ?", ["n vaut 2", "n vaut 1", "TypeError", "n vaut undefined"], 2, "Une constante ne peut pas être réassignée."),
            ("Que vaut \"3\" + 2 ?", ["5", "\"32\"", "\"5\"", "NaN"], 1, "Avec une chaîne, + concatène."),
            ("Que vaut \"3\" * 2 ?", ["6", "\"32\"", "\"33\"", "NaN"], 0, "* convertit la chaîne en nombre : 6."),
            ("Que renvoie typeof null ?", ["\"null\"", "\"undefined\"", "\"object\"", "\"number\""], 2, "C'est une particularité historique du langage."),
        ],
    ),
    dict(
        branch="Informatique", domain="Données", subject="Bases de données et SQL",
        title="Modèle relationnel", author="sophie", published=58,
        description="Tables, clés primaires, clés étrangères et relations entre les données.",
        sections=[
            ("Tables, lignes et colonnes",
             "Une base de données relationnelle organise les données en tables. Chaque colonne (attribut) a un nom et un type ; chaque ligne (enregistrement) décrit un élément.\n\n"
             "Exemple : une table etudiant avec les colonnes id, nom, prenom, ville. Chaque étudiant occupe une ligne.",
             "etudiant(id, nom, prenom, ville)\n1 | Ndongo | Laetitia | Yaoundé\n2 | Kamga  | Hervé    | Douala"),
            ("La clé primaire",
             "La clé primaire identifie chaque ligne de façon unique. Elle ne peut être ni vide (NULL) ni en double.\n\n"
             "On utilise souvent un identifiant numérique automatique (id). Une clé peut aussi être composée de plusieurs colonnes.",
             None),
            ("La clé étrangère et les relations",
             "Une clé étrangère est une colonne qui fait référence à la clé primaire d'une autre table. Elle relie les tables entre elles et garantit la cohérence : on ne peut pas inscrire un étudiant à une filière qui n'existe pas.\n\n"
             "Relation 1 à plusieurs : une filière compte plusieurs étudiants, chaque étudiant appartient à une filière. La clé étrangere se place du côté « plusieurs ».\n\n"
             "Relation plusieurs à plusieurs : un étudiant suit plusieurs cours et un cours a plusieurs étudiants. On crée une table d'association (inscription) avec deux clés étrangères.",
             "filiere(id, nom)\netudiant(id, nom, filiere_id → filiere.id)\ninscription(etudiant_id → etudiant.id, cours_id → cours.id)"),
            ("Intégrité référentielle",
             "Que faire si on supprime une ligne référencée ? Trois comportements courants : RESTRICT (interdire la suppression), CASCADE (supprimer aussi les lignes liées), SET NULL (vider la clé étrangère).\n\n"
             "Le choix dépend du sens métier : on supprime les réponses d'un quiz supprimé (CASCADE), mais on interdit de supprimer une filière qui contient encore des étudiants (RESTRICT).",
             None),
        ],
        summary=[
            "Une table = des colonnes typées et des lignes (enregistrements).",
            "Clé primaire : unique et non vide, identifie chaque ligne.",
            "Clé étrangère : référence la clé primaire d'une autre table.",
            "1-n : clé étrangère côté « plusieurs » ; n-n : table d'association.",
            "Suppression : RESTRICT, CASCADE ou SET NULL selon le sens métier.",
        ],
        easy=[
            ("Dans une table, une ligne représente…", ["un attribut", "un enregistrement", "une base", "une requête"], 1, "Chaque ligne est un enregistrement."),
            ("Une clé primaire doit être…", ["unique et non vide", "toujours un texte", "facultative", "en double"], 0, "Elle identifie chaque ligne de façon unique."),
            ("Une clé étrangère fait référence à…", ["une colonne quelconque", "la clé primaire d'une autre table", "un index", "une vue"], 1, "Elle relie deux tables."),
            ("Comment appelle-t-on une colonne d'une table ?", ["Un tuple", "Un attribut", "Une relation", "Un schéma"], 1, "Une colonne est un attribut."),
        ],
        medium=[
            ("Dans une relation 1-n filière / étudiant, où place-t-on la clé étrangère ?", ["Dans filiere", "Dans etudiant", "Dans les deux", "Dans une table d'association"], 1, "Côté « plusieurs » : chaque étudiant référence sa filière."),
            ("Comment représente-t-on une relation plusieurs à plusieurs ?", ["Une clé étrangère de chaque côté", "Une table d'association", "Une clé primaire composée dans chaque table", "Ce n'est pas possible"], 1, "La table d'association porte deux clés étrangères."),
            ("Que fait ON DELETE CASCADE ?", ["Interdit la suppression", "Supprime aussi les lignes liées", "Met la clé étrangère à NULL", "Archive la ligne"], 1, "La suppression se propage aux lignes dépendantes."),
            ("Une clé primaire peut-elle contenir NULL ?", ["Oui", "Non", "Seulement si elle est composée", "Seulement pour les textes"], 1, "Une clé primaire est toujours renseignée."),
        ],
        hard=[
            ("Quel comportement choisir pour empêcher la suppression d'une filière contenant des étudiants ?", ["CASCADE", "SET NULL", "RESTRICT", "NO ACTION puis CASCADE"], 2, "RESTRICT refuse la suppression tant que des lignes la référencent."),
            ("Dans inscription(etudiant_id, cours_id), quelle clé primaire évite les doubles inscriptions ?", ["etudiant_id seul", "cours_id seul", "le couple (etudiant_id, cours_id)", "aucune"], 2, "La clé composée interdit deux lignes identiques."),
            ("ON DELETE SET NULL suppose que la colonne de clé étrangère…", ["est une clé primaire", "accepte NULL", "est unique", "est de type texte"], 1, "Sinon la mise à NULL est impossible."),
            ("Une clé étrangère garantit principalement…", ["la rapidité", "l'intégrité référentielle", "le chiffrement", "l'unicité des lignes"], 1, "Elle empêche de référencer une ligne inexistante."),
        ],
    ),
    dict(
        branch="Informatique", domain="Données", subject="Bases de données et SQL",
        title="Requêtes SELECT", author="sophie", published=51,
        description="Interroger une table : sélectionner, filtrer, trier et agréger les données.",
        sections=[
            ("Sélectionner des colonnes",
             "SELECT indique les colonnes voulues, FROM la table. SELECT * renvoie toutes les colonnes, ce qui est pratique pour explorer mais à éviter dans une application.",
             "SELECT nom, ville FROM client;\nSELECT * FROM client;"),
            ("Filtrer avec WHERE",
             "WHERE ne garde que les lignes qui vérifient une condition. On combine les conditions avec AND, OR et NOT.\n\n"
             "LIKE recherche un motif : % remplace une suite de caractères, _ un seul caractère. IN teste l'appartenance à une liste, BETWEEN un intervalle, IS NULL l'absence de valeur.",
             "SELECT nom FROM client WHERE ville = 'Douala' AND age >= 18;\nSELECT nom FROM client WHERE nom LIKE 'A%';\nSELECT nom FROM client WHERE telephone IS NULL;"),
            ("Trier et dédoublonner",
             "ORDER BY trie le résultat, par ordre croissant (ASC, par défaut) ou décroissant (DESC). On peut trier sur plusieurs colonnes.\n\n"
             "DISTINCT supprime les lignes identiques ; LIMIT restreint le nombre de lignes renvoyées.",
             "SELECT DISTINCT ville FROM client ORDER BY ville;\nSELECT nom, total FROM commande ORDER BY total DESC LIMIT 5;"),
            ("Agréger : COUNT, SUM, AVG, GROUP BY",
             "Les fonctions d'agrégation calculent une valeur sur plusieurs lignes : COUNT(*) compte, SUM additionne, AVG fait la moyenne, MIN et MAX donnent les extrêmes.\n\n"
             "GROUP BY regroupe les lignes par valeur d'une colonne. HAVING filtre les groupes après l'agrégation, alors que WHERE filtre les lignes avant.",
             "SELECT ville, COUNT(*) AS nb\nFROM client\nGROUP BY ville\nHAVING COUNT(*) > 10\nORDER BY nb DESC;"),
        ],
        summary=[
            "SELECT colonnes FROM table : choisir les données.",
            "WHERE filtre les lignes ; LIKE, IN, BETWEEN, IS NULL.",
            "ORDER BY trie (ASC / DESC), DISTINCT dédoublonne, LIMIT restreint.",
            "COUNT, SUM, AVG, MIN, MAX ; GROUP BY regroupe ; HAVING filtre les groupes.",
            "Ordre d'écriture : SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT.",
        ],
        easy=[
            ("Quelle requête sélectionne toutes les colonnes de la table client ?", ["SELECT ALL client", "SELECT * FROM client", "GET * FROM client", "SELECT client"], 1, "* désigne toutes les colonnes."),
            ("Quelle clause filtre les lignes ?", ["ORDER BY", "WHERE", "GROUP BY", "FROM"], 1, "WHERE applique une condition."),
            ("Quelle clause trie le résultat ?", ["SORT", "ORDER BY", "GROUP BY", "ARRANGE"], 1, "ORDER BY trie."),
            ("Quelle fonction compte le nombre de lignes ?", ["SUM(*)", "COUNT(*)", "TOTAL(*)", "NUMBER(*)"], 1, "COUNT(*) compte les lignes."),
        ],
        medium=[
            ("Quel motif LIKE sélectionne les noms commençant par A ?", ["'%A'", "'A%'", "'_A'", "'A_'"], 1, "% remplace la suite des caractères."),
            ("Comment trier par prix décroissant ?", ["ORDER BY prix ASC", "ORDER BY prix DESC", "SORT prix DOWN", "ORDER prix -1"], 1, "DESC = décroissant."),
            ("Comment tester l'absence de valeur ?", ["= NULL", "IS NULL", "== NULL", "EMPTY"], 1, "On écrit telephone IS NULL."),
            ("Que fait DISTINCT ?", ["Trie les lignes", "Supprime les doublons", "Compte les lignes", "Filtre les NULL"], 1, "DISTINCT élimine les lignes identiques."),
        ],
        hard=[
            ("Quelle différence entre WHERE et HAVING ?", ["Aucune", "WHERE filtre avant l'agrégation, HAVING après", "HAVING filtre avant l'agrégation", "HAVING trie les groupes"], 1, "HAVING porte sur les groupes."),
            ("Quelle requête est correcte ?", ["SELECT ville, COUNT(*) FROM client", "SELECT ville, COUNT(*) FROM client GROUP BY ville", "SELECT COUNT(*) GROUP BY ville FROM client", "SELECT ville FROM client HAVING ville"], 1, "Une colonne non agrégée doit figurer dans GROUP BY."),
            ("Que renvoie SELECT AVG(note) FROM resultat si les notes sont 10, 12 et NULL ?", ["7.33", "11", "NULL", "22"], 1, "AVG ignore les valeurs NULL : (10 + 12) / 2."),
            ("Dans quel ordre écrit-on ces clauses ?", ["SELECT, WHERE, FROM, ORDER BY", "SELECT, FROM, GROUP BY, WHERE", "SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY", "FROM, SELECT, WHERE, ORDER BY"], 2, "C'est l'ordre imposé par la syntaxe SQL."),
        ],
    ),
    dict(
        branch="Informatique", domain="Données", subject="Bases de données et SQL",
        title="Jointures", author="sophie", published=44,
        description="Relier les données de plusieurs tables avec INNER JOIN, LEFT JOIN et les alias.",
        sections=[
            ("Pourquoi joindre des tables ?",
             "Dans une base bien conçue, les données sont réparties dans plusieurs tables reliées par des clés. Une jointure recombine ces données dans un même résultat.\n\n"
             "La condition de jointure, écrite après ON, relie le plus souvent une clé étrangère à la clé primaire qu'elle référence.",
             "SELECT etudiant.nom, filiere.nom\nFROM etudiant\nJOIN filiere ON etudiant.filiere_id = filiere.id;"),
            ("INNER JOIN",
             "INNER JOIN (ou simplement JOIN) ne garde que les lignes qui ont une correspondance dans les deux tables. Un étudiant sans filière n'apparaît pas.",
             None),
            ("LEFT JOIN",
             "LEFT JOIN conserve toutes les lignes de la table de gauche. Quand il n'y a pas de correspondance à droite, les colonnes de droite valent NULL.\n\n"
             "C'est la jointure à utiliser pour trouver les « absents » : les clients sans commande, par exemple, avec WHERE commande.id IS NULL.",
             "SELECT c.nom\nFROM client AS c\nLEFT JOIN commande AS co ON co.client_id = c.id\nWHERE co.id IS NULL;"),
            ("Alias et jointures multiples",
             "Les alias (AS) raccourcissent les noms de tables et lèvent les ambiguïtés quand deux tables ont des colonnes du même nom.\n\n"
             "On peut enchaîner plusieurs jointures, par exemple étudiant → inscription → cours pour lister les cours de chaque étudiant.",
             "SELECT e.nom, c.titre\nFROM etudiant e\nJOIN inscription i ON i.etudiant_id = e.id\nJOIN cours c ON c.id = i.cours_id;"),
        ],
        summary=[
            "Une jointure recombine des données réparties dans plusieurs tables.",
            "La condition suit ON : souvent clé étrangère = clé primaire.",
            "INNER JOIN : seulement les lignes qui correspondent des deux côtés.",
            "LEFT JOIN : toutes les lignes de gauche, NULL à droite sans correspondance.",
            "Alias pour raccourcir et lever les ambiguïtés ; jointures enchaînables.",
        ],
        easy=[
            ("Quel mot-clé introduit la condition de jointure ?", ["WHERE", "ON", "USING", "WITH"], 1, "La condition suit ON."),
            ("INNER JOIN conserve…", ["toutes les lignes de gauche", "les lignes qui correspondent des deux côtés", "toutes les lignes", "les lignes sans correspondance"], 1, "Seulement les correspondances."),
            ("LEFT JOIN conserve…", ["toutes les lignes de la table de gauche", "seulement les correspondances", "toutes les lignes de droite", "aucune ligne"], 0, "Toutes les lignes de gauche sont gardées."),
        ],
        medium=[
            ("Sans correspondance, que valent les colonnes de droite d'un LEFT JOIN ?", ["0", "NULL", "''", "La ligne est exclue"], 1, "Elles valent NULL."),
            ("À quoi sert un alias de table ?", ["Créer une copie de la table", "Raccourcir et lever les ambiguïtés", "Trier", "Indexer"], 1, "e pour etudiant, par exemple."),
            ("JOIN seul est équivalent à…", ["LEFT JOIN", "INNER JOIN", "RIGHT JOIN", "CROSS JOIN"], 1, "JOIN signifie INNER JOIN."),
            ("Pour lister les cours de chaque étudiant via inscription, combien de jointures faut-il ?", ["1", "2", "3", "0"], 1, "etudiant → inscription → cours."),
        ],
        hard=[
            ("Comment trouver les clients sans commande ?", ["INNER JOIN puis WHERE co.id IS NULL", "LEFT JOIN puis WHERE co.id IS NULL", "LEFT JOIN puis WHERE co.id IS NOT NULL", "Impossible en SQL"], 1, "Les clients sans commande ont NULL à droite."),
            ("Une jointure sans condition ON produit…", ["une erreur systématique", "le produit cartésien des deux tables", "une table vide", "la table de gauche"], 1, "Chaque ligne est combinée avec chaque ligne."),
            ("Avec 3 étudiants et 2 filières sans condition de jointure, combien de lignes ?", ["3", "5", "6", "2"], 2, "Produit cartésien : 3 × 2."),
            ("Pourquoi préfixer les colonnes (e.id, c.id) ?", ["Pour aller plus vite", "Pour éviter l'ambiguïté entre colonnes de même nom", "C'est obligatoire dans tous les cas", "Pour trier"], 1, "Plusieurs tables ont une colonne id."),
        ],
    ),
    dict(
        branch="Informatique", domain="Données", subject="Analyse de données",
        title="Statistiques descriptives", author="mehdi", published=37,
        description="Résumer une série de données : moyenne, médiane, mode, étendue et écart-type.",
        sections=[
            ("Population, individus et variables",
             "Une étude statistique porte sur une population composée d'individus. Pour chacun, on observe une ou plusieurs variables.\n\n"
             "Une variable qualitative décrit une catégorie (filière, couleur) ; une variable quantitative prend des valeurs numériques, discrètes (nombre d'enfants) ou continues (taille, revenu).",
             None),
            ("Tendance centrale : moyenne, médiane, mode",
             "La moyenne est la somme des valeurs divisée par l'effectif. Elle est sensible aux valeurs extrêmes.\n\n"
             "La médiane partage la série ordonnée en deux moitiés : avec un effectif impair, c'est la valeur centrale ; avec un effectif pair, la moyenne des deux valeurs centrales. Elle résiste aux valeurs extrêmes.\n\n"
             "Le mode est la valeur la plus fréquente.",
             "Série : 8, 10, 10, 12, 40\nMoyenne = 80 / 5 = 16\nMédiane = 10   ·   Mode = 10"),
            ("Dispersion : étendue, variance, écart-type",
             "L'étendue est l'écart entre la plus grande et la plus petite valeur.\n\n"
             "La variance est la moyenne des carrés des écarts à la moyenne ; l'écart-type est sa racine carrée et s'exprime dans l'unité des données. Plus il est grand, plus les valeurs sont dispersées.",
             "Série : 2, 4, 6 → moyenne 4\nÉcarts : -2, 0, 2 → carrés : 4, 0, 4\nVariance = 8 / 3 ≈ 2,67   ·   Écart-type ≈ 1,63"),
            ("Quartiles et lecture critique",
             "Les quartiles Q1 et Q3 délimitent les 25 % de valeurs les plus basses et les plus hautes ; l'écart interquartile Q3 − Q1 mesure la dispersion des 50 % centraux.\n\n"
             "Toujours confronter moyenne et médiane : un grand écart signale une distribution asymétrique, comme celle des salaires.",
             None),
        ],
        summary=[
            "Variables qualitatives (catégories) ou quantitatives (discrètes, continues).",
            "Moyenne sensible aux extrêmes ; médiane robuste ; mode = valeur la plus fréquente.",
            "Étendue = max − min ; écart-type = racine de la variance, dans l'unité des données.",
            "Écart interquartile Q3 − Q1 : dispersion des 50 % centraux.",
        ],
        easy=[
            ("Quelle est la moyenne de 2, 4 et 9 ?", ["4", "5", "6", "15"], 1, "15 / 3 = 5."),
            ("Le mode d'une série est…", ["la valeur la plus fréquente", "la plus grande valeur", "la valeur centrale", "l'écart moyen"], 0, "C'est la valeur qui revient le plus."),
            ("La filière d'un étudiant est une variable…", ["quantitative continue", "quantitative discrète", "qualitative", "booléenne"], 2, "Elle décrit une catégorie."),
            ("Quelle est l'étendue de 4, 10, 7, 1 ?", ["9", "10", "6", "3"], 0, "10 − 1 = 9."),
        ],
        medium=[
            ("Quelle est la médiane de 3, 7, 1, 9, 5 ?", ["5", "7", "3", "1"], 0, "Ordonnée : 1, 3, 5, 7, 9 ; valeur centrale 5."),
            ("Quelle est la médiane de 2, 4, 6, 8 ?", ["4", "5", "6", "20"], 1, "Moyenne des deux valeurs centrales : (4 + 6) / 2."),
            ("Quel indicateur résiste le mieux à une valeur extrême ?", ["La moyenne", "La médiane", "L'étendue", "La variance"], 1, "La médiane dépend du rang, pas des valeurs extrêmes."),
            ("Un écart-type nul signifie que…", ["toutes les valeurs sont égales", "la moyenne est nulle", "la série est vide", "les valeurs sont négatives"], 0, "Aucune dispersion autour de la moyenne."),
        ],
        hard=[
            ("Quelle est la variance de 2, 4, 6 ?", ["2", "8/3", "4", "√(8/3)"], 1, "Carrés des écarts : 4, 0, 4 ; somme 8, divisée par 3."),
            ("Salaires : moyenne 450 000, médiane 180 000. On en déduit…", ["une distribution symétrique", "quelques salaires très élevés tirent la moyenne", "une erreur de calcul", "que la moitié gagne 450 000"], 1, "La moyenne est tirée vers le haut par les valeurs extrêmes."),
            ("Si on ajoute 5 à toutes les valeurs, l'écart-type…", ["augmente de 5", "est multiplié par 5", "ne change pas", "devient nul"], 2, "Un décalage ne modifie pas la dispersion."),
            ("L'écart interquartile mesure…", ["la dispersion des 50 % centraux", "l'écart entre min et max", "la moyenne des quartiles", "la variance"], 0, "Q3 − Q1."),
        ],
    ),
    # ======================================================================= SCIENCES
    dict(
        branch="Sciences", domain="Mathématiques", subject="Algèbre",
        title="Équations et inéquations du premier degré", author="mehdi", published=60,
        description="Résoudre ax + b = 0, mettre un problème en équation et résoudre une inéquation.",
        sections=[
            ("Qu'est-ce qu'une équation ?",
             "Une équation est une égalité qui contient une inconnue, souvent notée x. La résoudre, c'est trouver toutes les valeurs de x qui rendent l'égalité vraie.\n\n"
             "Une équation du premier degré peut s'écrire ax + b = 0 avec a non nul. Elle a une unique solution : x = −b / a.",
             "3x + 6 = 0\n3x = −6\nx = −2"),
            ("Les règles de transformation",
             "On ne change pas les solutions d'une équation en ajoutant ou soustrayant le même nombre aux deux membres, ni en les multipliant ou divisant par un même nombre non nul.\n\n"
             "Méthode : regrouper les termes en x d'un côté, les constantes de l'autre, puis diviser par le coefficient de x. Toujours vérifier en remplaçant x dans l'équation de départ.",
             "5x − 3 = 2x + 9\n5x − 2x = 9 + 3\n3x = 12\nx = 4      (vérification : 17 = 17)"),
            ("Mettre un problème en équation",
             "1) Choisir l'inconnue et préciser ce qu'elle représente. 2) Traduire l'énoncé par une équation. 3) Résoudre. 4) Vérifier et conclure par une phrase.\n\n"
             "Exemple : un abonnement coûte 2 000 F par mois plus 500 F par connexion. Combien de connexions pour un total de 9 500 F ? 2000 + 500x = 9500, donc x = 15.",
             None),
            ("Les inéquations",
             "Une inéquation utilise <, >, ≤ ou ≥. Elle se résout comme une équation, avec une règle supplémentaire : multiplier ou diviser par un nombre négatif inverse le sens de l'inégalité.\n\n"
             "Les solutions forment un intervalle, que l'on peut représenter sur une droite graduée.",
             "−2x + 4 > 10\n−2x > 6\nx < −3     (le sens s'inverse)\nSolutions : ]−∞ ; −3["),
        ],
        summary=[
            "ax + b = 0 (a ≠ 0) a une solution unique : x = −b / a.",
            "On peut ajouter, soustraire, multiplier ou diviser (par un nombre non nul) les deux membres.",
            "Mise en équation : inconnue, équation, résolution, vérification, conclusion.",
            "Inéquation : diviser par un négatif inverse le sens ; solutions = intervalle.",
        ],
        easy=[
            ("Quelle est la solution de x + 5 = 12 ?", ["5", "7", "17", "-7"], 1, "x = 12 − 5."),
            ("Quelle est la solution de 3x = 18 ?", ["6", "15", "21", "54"], 0, "x = 18 / 3."),
            ("Quelle est la solution de 2x − 4 = 0 ?", ["-2", "2", "4", "8"], 1, "2x = 4, donc x = 2."),
            ("Quelle valeur vérifie x − 3 = −1 ?", ["-4", "2", "4", "-2"], 1, "x = −1 + 3 = 2."),
        ],
        medium=[
            ("Résoudre 5x − 3 = 2x + 9.", ["x = 2", "x = 3", "x = 4", "x = 12"], 2, "3x = 12."),
            ("Abonnement : 2 000 F + 500 F par connexion = 9 500 F. Combien de connexions ?", ["12", "15", "19", "23"], 1, "500x = 7 500."),
            ("Résoudre 4(x − 1) = 2x + 6.", ["x = 1", "x = 3", "x = 5", "x = 10"], 2, "4x − 4 = 2x + 6, donc 2x = 10."),
            ("Quelle est la solution de x / 3 + 2 = 5 ?", ["1", "9", "7", "21"], 1, "x / 3 = 3, donc x = 9."),
        ],
        hard=[
            ("Résoudre −2x + 4 > 10.", ["x > −3", "x < −3", "x > 3", "x < 3"], 1, "Diviser par −2 inverse le sens."),
            ("Combien de solutions a 2x + 3 = 2x + 5 ?", ["Une", "Deux", "Aucune", "Une infinité"], 2, "On obtient 3 = 5 : impossible."),
            ("Combien de solutions a 3(x + 2) = 3x + 6 ?", ["Aucune", "Une", "Deux", "Une infinité"], 3, "L'égalité est vraie pour tout x."),
            ("Un rectangle a un périmètre de 34 cm et une longueur égale à la largeur + 5. Largeur ?", ["5 cm", "6 cm", "11 cm", "12 cm"], 1, "2(l + l + 5) = 34, donc l = 6."),
        ],
    ),
    dict(
        branch="Sciences", domain="Mathématiques", subject="Probabilités",
        title="Introduction aux probabilités", author="mehdi", published=46,
        description="Expérience aléatoire, événements, calcul de probabilités et événements contraires.",
        sections=[
            ("Expérience aléatoire et univers",
             "Une expérience est aléatoire quand on connaît tous les résultats possibles sans pouvoir prévoir lequel se produira. L'ensemble des issues forme l'univers, noté Ω.\n\n"
             "Lancer un dé à six faces : Ω = {1, 2, 3, 4, 5, 6}. Tirer une carte, lancer une pièce ou choisir un étudiant au hasard sont aussi des expériences aléatoires.",
             None),
            ("Événements et équiprobabilité",
             "Un événement est un ensemble d'issues, par exemple « obtenir un nombre pair » = {2, 4, 6}.\n\n"
             "Quand toutes les issues ont la même chance (équiprobabilité), P(A) = nombre d'issues favorables / nombre d'issues possibles. Une probabilité est toujours comprise entre 0 et 1.",
             "Dé équilibré : P(pair) = 3 / 6 = 0,5\nP(obtenir 7) = 0      (événement impossible)\nP(obtenir ≤ 6) = 1    (événement certain)"),
            ("Événement contraire",
             "L'événement contraire de A, noté Ā, est réalisé quand A ne l'est pas. On a toujours P(Ā) = 1 − P(A).\n\n"
             "C'est souvent plus simple de calculer le contraire : « au moins un » a pour contraire « aucun ».",
             "P(ne pas obtenir 6) = 1 − 1/6 = 5/6"),
            ("Réunion, intersection et indépendance",
             "A ∩ B (« A et B ») et A ∪ B (« A ou B »). Formule : P(A ∪ B) = P(A) + P(B) − P(A ∩ B). Si A et B sont incompatibles, P(A ∩ B) = 0.\n\n"
             "Deux expériences sont indépendantes quand le résultat de l'une n'influence pas l'autre ; on multiplie alors les probabilités : P(deux piles) = 1/2 × 1/2 = 1/4.",
             None),
        ],
        summary=[
            "Univers Ω = ensemble des issues ; événement = ensemble d'issues.",
            "Équiprobabilité : P(A) = issues favorables / issues possibles ; 0 ≤ P ≤ 1.",
            "P(Ā) = 1 − P(A) ; « au moins un » est le contraire de « aucun ».",
            "P(A ∪ B) = P(A) + P(B) − P(A ∩ B) ; indépendance : on multiplie.",
        ],
        easy=[
            ("Probabilité d'obtenir pile avec une pièce équilibrée ?", ["0", "1/4", "1/2", "1"], 2, "Deux issues équiprobables."),
            ("Probabilité d'obtenir un 3 avec un dé équilibré ?", ["1/3", "1/6", "3/6", "1/2"], 1, "Une issue favorable sur six."),
            ("Une probabilité est toujours comprise entre…", ["0 et 100", "−1 et 1", "0 et 1", "1 et 6"], 2, "0 pour l'impossible, 1 pour le certain."),
            ("Probabilité d'obtenir 7 avec un dé à six faces ?", ["0", "1/6", "1/7", "1"], 0, "C'est un événement impossible."),
        ],
        medium=[
            ("Probabilité d'obtenir un nombre pair avec un dé ?", ["1/6", "1/3", "1/2", "2/3"], 2, "{2, 4, 6} : 3 issues sur 6."),
            ("Si P(A) = 0,3, que vaut P(Ā) ?", ["0,3", "0,7", "1,3", "0"], 1, "1 − 0,3."),
            ("Une urne contient 3 boules rouges et 7 bleues. P(rouge) ?", ["3/7", "3/10", "7/10", "1/3"], 1, "3 favorables sur 10."),
            ("On lance deux pièces. P(deux faces) ?", ["1/2", "1/3", "1/4", "1"], 2, "Indépendance : 1/2 × 1/2."),
        ],
        hard=[
            ("P(A) = 0,5 ; P(B) = 0,4 ; P(A ∩ B) = 0,2. Que vaut P(A ∪ B) ?", ["0,9", "0,7", "0,2", "1,1"], 1, "0,5 + 0,4 − 0,2."),
            ("On lance un dé trois fois. P(au moins un 6) ?", ["1/2", "1/6", "1 − (5/6)³", "3/6"], 2, "Contraire de « aucun 6 » : (5/6)³."),
            ("Deux événements incompatibles vérifient…", ["P(A ∩ B) = 0", "P(A) = P(B)", "P(A ∪ B) = 0", "P(A) × P(B) = 1"], 0, "Ils ne peuvent pas se produire ensemble."),
            ("Avec deux dés, quelle somme est la plus probable ?", ["2", "6", "7", "12"], 2, "6 combinaisons sur 36 donnent 7."),
        ],
    ),
    dict(
        branch="Sciences", domain="Physique", subject="Mécanique",
        title="Mouvement, vitesse et accélération", author="sophie", published=53,
        description="Décrire un mouvement, calculer une vitesse moyenne et comprendre l'accélération.",
        sections=[
            ("Référentiel et trajectoire",
             "Un mouvement se décrit toujours par rapport à un référentiel, c'est-à-dire un objet de référence. Un passager assis dans un bus est immobile par rapport au bus, mais en mouvement par rapport à la route.\n\n"
             "La trajectoire est l'ensemble des positions successives : rectiligne (droite), circulaire ou curviligne.",
             None),
            ("La vitesse moyenne",
             "La vitesse moyenne est le rapport de la distance parcourue par la durée : v = d / t. Dans le Système international, elle s'exprime en mètres par seconde (m/s).\n\n"
             "Conversion : 1 m/s = 3,6 km/h. Pour passer des km/h aux m/s, on divise par 3,6.",
             "Un taxi parcourt 30 km en 30 min :\nv = 30 km / 0,5 h = 60 km/h\nv = 60 / 3,6 ≈ 16,7 m/s"),
            ("Mouvement uniforme et varié",
             "Un mouvement est uniforme si la vitesse reste constante ; il est accéléré si la vitesse augmente, ralenti si elle diminue.\n\n"
             "En mouvement rectiligne uniforme, la distance est proportionnelle au temps : d = v × t.",
             "v = 15 m/s pendant 8 s → d = 15 × 8 = 120 m"),
            ("L'accélération",
             "L'accélération mesure la variation de la vitesse au cours du temps : a = Δv / Δt, en m/s².\n\n"
             "Une voiture qui passe de 0 à 20 m/s en 10 s a une accélération moyenne de 2 m/s². Une accélération négative correspond à un freinage. Près du sol, un objet en chute libre a une accélération d'environ 9,8 m/s².",
             None),
        ],
        summary=[
            "Le mouvement dépend du référentiel ; trajectoire rectiligne, circulaire ou curviligne.",
            "v = d / t, en m/s ; 1 m/s = 3,6 km/h.",
            "Uniforme : vitesse constante, d = v × t ; accéléré ou ralenti sinon.",
            "a = Δv / Δt en m/s² ; chute libre : environ 9,8 m/s².",
        ],
        easy=[
            ("Quelle est l'unité SI de la vitesse ?", ["km/h", "m/s", "m/s²", "N"], 1, "Le mètre par seconde."),
            ("Formule de la vitesse moyenne ?", ["v = d × t", "v = d / t", "v = t / d", "v = d + t"], 1, "Distance divisée par durée."),
            ("Un passager assis dans un bus est immobile par rapport…", ["à la route", "au bus", "aux arbres", "au soleil"], 1, "Le référentiel est le bus."),
            ("Un mouvement à vitesse constante est dit…", ["accéléré", "uniforme", "ralenti", "circulaire"], 1, "Uniforme = vitesse constante."),
        ],
        medium=[
            ("Une moto parcourt 120 km en 2 h. Vitesse moyenne ?", ["240 km/h", "60 km/h", "122 km/h", "30 km/h"], 1, "120 / 2."),
            ("Convertir 72 km/h en m/s.", ["20 m/s", "259 m/s", "7,2 m/s", "36 m/s"], 0, "72 / 3,6 = 20."),
            ("À 15 m/s pendant 8 s, quelle distance ?", ["23 m", "120 m", "1,9 m", "53 m"], 1, "d = v × t."),
            ("Une vitesse qui diminue correspond à un mouvement…", ["accéléré", "uniforme", "ralenti", "immobile"], 2, "La vitesse baisse : mouvement ralenti."),
        ],
        hard=[
            ("Une voiture passe de 0 à 20 m/s en 10 s. Accélération ?", ["0,5 m/s²", "2 m/s²", "200 m/s²", "10 m/s²"], 1, "a = 20 / 10."),
            ("Un vélo freine de 10 m/s à 0 en 4 s. Accélération ?", ["2,5 m/s²", "−2,5 m/s²", "40 m/s²", "−40 m/s²"], 1, "Δv = −10 m/s sur 4 s."),
            ("Unité de l'accélération ?", ["m/s", "m/s²", "m²/s", "N/m"], 1, "Variation de vitesse (m/s) par seconde."),
            ("Un trajet : 10 km à 20 km/h puis 10 km à 60 km/h. Vitesse moyenne ?", ["40 km/h", "30 km/h", "35 km/h", "80 km/h"], 1, "Durée totale 0,5 + 1/6 h ; 20 km / (2/3 h) = 30 km/h."),
        ],
    ),
    dict(
        branch="Sciences", domain="Physique", subject="Électricité",
        title="Circuits électriques et loi d'Ohm", author="sophie", published=39,
        description="Intensité, tension, résistance, loi d'Ohm et puissance électrique.",
        sections=[
            ("Le circuit électrique",
             "Un circuit comprend un générateur (pile, secteur), des récepteurs (lampe, moteur, résistance) et des fils de connexion. Le courant ne circule que si le circuit est fermé.\n\n"
             "En série, les dipôles sont les uns à la suite des autres sur une seule boucle ; en dérivation, ils sont branchés sur des boucles différentes.",
             None),
            ("Intensité et tension",
             "L'intensité I, mesurée en ampères (A) avec un ampèremètre branché en série, représente le débit de charges électriques.\n\n"
             "La tension U, mesurée en volts (V) avec un voltmètre branché en dérivation, représente la différence d'état électrique entre deux points.\n\n"
             "En série, l'intensité est la même partout et les tensions s'additionnent. En dérivation, les tensions sont égales et les intensités s'additionnent.",
             None),
            ("La loi d'Ohm",
             "Pour un conducteur ohmique, la tension est proportionnelle à l'intensité : U = R × I. R est la résistance, en ohms (Ω).\n\n"
             "On en déduit I = U / R et R = U / I. Deux résistances en série s'additionnent : R = R1 + R2.",
             "R = 100 Ω, U = 12 V\nI = U / R = 12 / 100 = 0,12 A"),
            ("Puissance et énergie",
             "La puissance électrique reçue par un appareil vaut P = U × I, en watts (W). L'énergie consommée vaut E = P × t : en joules si t est en secondes, en kilowattheures (kWh) si P est en kW et t en heures.\n\n"
             "Un fer à repasser de 1 000 W utilisé 2 h consomme 2 kWh.",
             "P = 230 V × 0,5 A = 115 W\nE = 0,115 kW × 4 h = 0,46 kWh"),
        ],
        summary=[
            "Circuit fermé = courant ; montage en série ou en dérivation.",
            "I en ampères (ampèremètre en série), U en volts (voltmètre en dérivation).",
            "Loi d'Ohm : U = R × I ; résistances en série : R1 + R2.",
            "P = U × I (W) ; E = P × t (J ou kWh).",
        ],
        easy=[
            ("Unité de la tension électrique ?", ["Ampère", "Volt", "Ohm", "Watt"], 1, "La tension se mesure en volts."),
            ("Unité de la résistance ?", ["Ohm", "Volt", "Watt", "Joule"], 0, "Symbole Ω."),
            ("Comment branche-t-on un ampèremètre ?", ["En dérivation", "En série", "Sur le générateur seulement", "Il ne se branche pas"], 1, "Il mesure le courant qui le traverse."),
            ("Le courant circule si le circuit est…", ["ouvert", "fermé", "coupé", "isolé"], 1, "Une boucle fermée est nécessaire."),
        ],
        medium=[
            ("Loi d'Ohm : U = 12 V, R = 100 Ω. Intensité ?", ["1 200 A", "0,12 A", "8,3 A", "112 A"], 1, "I = U / R."),
            ("R = 50 Ω, I = 0,2 A. Tension ?", ["250 V", "10 V", "0,004 V", "50,2 V"], 1, "U = R × I."),
            ("Deux résistances de 30 Ω et 70 Ω en série équivalent à…", ["40 Ω", "100 Ω", "21 Ω", "2 100 Ω"], 1, "En série, elles s'additionnent."),
            ("En dérivation, les tensions aux bornes des branches sont…", ["égales", "additionnées", "nulles", "opposées"], 0, "Même tension sur chaque branche."),
        ],
        hard=[
            ("Puissance d'un appareil sous 230 V traversé par 0,5 A ?", ["460 W", "115 W", "230,5 W", "0,002 W"], 1, "P = U × I."),
            ("Énergie d'un fer de 1 000 W utilisé 2 h ?", ["500 Wh", "2 kWh", "2 000 kWh", "1 kWh"], 1, "1 kW × 2 h."),
            ("Dans un circuit série, si une lampe grille…", ["les autres restent allumées", "toutes s'éteignent", "la tension double", "l'intensité augmente"], 1, "Le circuit est ouvert."),
            ("Une lampe de 60 W sous 230 V : intensité approximative ?", ["0,26 A", "3,8 A", "13 800 A", "170 A"], 0, "I = P / U = 60 / 230."),
        ],
    ),
]
