"""Contenu des cours : branches Gestion et Langues et communication (même format que content_info_sciences)."""

COURSES = [
    # ======================================================================= GESTION
    dict(
        branch="Gestion", domain="Comptabilité", subject="Comptabilité générale",
        title="Le bilan comptable", author="mehdi", published=57,
        description="Lire et construire un bilan : actif, passif, capitaux propres et équilibre.",
        sections=[
            ("À quoi sert le bilan ?",
             "Le bilan est une photographie du patrimoine de l'entreprise à une date donnée, en général la fin de l'exercice. Il montre ce que l'entreprise possède (l'actif) et comment ces biens sont financés (le passif).\n\n"
             "Il est utilisé par les dirigeants, les banques, les investisseurs et l'administration fiscale pour juger de la solidité de l'entreprise.",
             None),
            ("L'actif",
             "L'actif immobilisé regroupe les biens durables : terrains, bâtiments, matériel, véhicules, logiciels.\n\n"
             "L'actif circulant regroupe les éléments liés à l'activité courante : stocks, créances clients, disponibilités (banque, caisse).",
             None),
            ("Le passif",
             "Les capitaux propres représentent les ressources apportées par les associés (capital) et le résultat conservé.\n\n"
             "Les dettes regroupent les emprunts bancaires, les dettes fournisseurs, fiscales et sociales.",
             None),
            ("L'équilibre du bilan",
             "Le total de l'actif est toujours égal au total du passif : chaque bien est financé par une ressource.\n\n"
             "Exemple : une boutique possède du matériel (2 000 000 F), un stock (800 000 F) et 700 000 F en banque, soit 3 500 000 F d'actif. Elle est financée par 2 500 000 F de capitaux propres et 1 000 000 F d'emprunt.",
             "ACTIF                          PASSIF\nMatériel     2 000 000         Capitaux propres  2 500 000\nStock          800 000         Emprunt           1 000 000\nBanque         700 000\nTotal        3 500 000         Total             3 500 000"),
        ],
        summary=[
            "Le bilan est une photographie du patrimoine à une date donnée.",
            "Actif = ce que l'entreprise possède : immobilisé (durable) et circulant (courant).",
            "Passif = financement : capitaux propres et dettes.",
            "Total actif = total passif, toujours.",
        ],
        easy=[
            ("Le bilan présente…", ["les ventes de l'année", "le patrimoine à une date donnée", "les salaires", "le budget prévisionnel"], 1, "C'est une photographie du patrimoine."),
            ("Le matériel de l'entreprise figure…", ["au passif", "à l'actif", "dans le compte de résultat", "nulle part"], 1, "C'est un bien possédé."),
            ("Un emprunt bancaire figure…", ["à l'actif", "au passif", "dans les stocks", "dans les produits"], 1, "C'est une dette, donc une ressource."),
            ("Le total de l'actif est…", ["supérieur au passif", "égal au passif", "inférieur au passif", "sans lien avec le passif"], 1, "Le bilan est toujours équilibré."),
        ],
        medium=[
            ("Les stocks font partie de…", ["l'actif immobilisé", "l'actif circulant", "des capitaux propres", "des dettes"], 1, "Ils sont liés à l'activité courante."),
            ("Le capital apporté par les associés figure dans…", ["les dettes", "les capitaux propres", "l'actif circulant", "les immobilisations"], 1, "C'est une ressource propre."),
            ("Actif : 3 500 000 F ; capitaux propres : 2 500 000 F. Montant des dettes ?", ["6 000 000 F", "1 000 000 F", "2 500 000 F", "0 F"], 1, "Passif = actif : 3 500 000 − 2 500 000."),
            ("Les sommes dues par les clients sont…", ["des dettes", "des créances", "des capitaux propres", "des charges"], 1, "Ce sont des créances clients, à l'actif."),
        ],
        hard=[
            ("Un achat de matériel payé par chèque modifie…", ["le total du bilan", "la composition de l'actif seulement", "le passif seulement", "rien"], 1, "Matériel augmente, banque diminue."),
            ("Un emprunt reçu en banque…", ["augmente l'actif et le passif", "augmente seulement l'actif", "diminue le passif", "ne change rien"], 0, "Banque (+) à l'actif, emprunt (+) au passif."),
            ("Un logiciel acheté pour plusieurs années est…", ["une charge", "une immobilisation", "un stock", "une dette"], 1, "C'est un bien durable."),
            ("Des capitaux propres négatifs signifient que…", ["l'entreprise est très rentable", "les dettes dépassent l'actif", "le capital a doublé", "le bilan est faux"], 1, "Les pertes ont absorbé les apports."),
        ],
    ),
    dict(
        branch="Gestion", domain="Comptabilité", subject="Comptabilité générale",
        title="Le compte de résultat", author="mehdi", published=43,
        description="Charges, produits et résultat : mesurer la performance d'une entreprise sur une période.",
        sections=[
            ("Rôle du compte de résultat",
             "Le compte de résultat retrace l'activité d'une entreprise sur une période, en général un an. Il compare ce que l'entreprise a gagné (les produits) à ce qu'elle a consommé (les charges).\n\n"
             "Là où le bilan est une photographie, le compte de résultat est un film de l'année.",
             None),
            ("Les charges",
             "Les charges sont les consommations de l'exercice : achats de marchandises, loyers, électricité, salaires et cotisations sociales, impôts et taxes, intérêts d'emprunt, dotations aux amortissements.",
             None),
            ("Les produits",
             "Les produits sont les ressources de l'exercice : ventes de marchandises, prestations de services, subventions d'exploitation, produits financiers.",
             None),
            ("Le résultat",
             "Résultat = produits − charges. Positif, c'est un bénéfice ; négatif, une perte.\n\n"
             "Le résultat est reporté au passif du bilan, dans les capitaux propres : c'est le lien entre les deux documents.",
             "Ventes            12 000 000\n− Achats           6 500 000\n− Salaires         3 000 000\n− Loyer et autres  1 200 000\n= Résultat         1 300 000  (bénéfice)"),
        ],
        summary=[
            "Le compte de résultat mesure l'activité d'une période.",
            "Charges = consommations ; produits = ressources de l'exercice.",
            "Résultat = produits − charges : bénéfice ou perte.",
            "Le résultat rejoint les capitaux propres au bilan.",
        ],
        easy=[
            ("Les salaires versés sont…", ["des produits", "des charges", "des immobilisations", "des créances"], 1, "Ils sont consommés pendant l'exercice."),
            ("Les ventes de marchandises sont…", ["des charges", "des produits", "des dettes", "du capital"], 1, "Ce sont des ressources de l'exercice."),
            ("Résultat = …", ["charges − produits", "produits − charges", "actif − passif", "ventes − salaires"], 1, "Produits moins charges."),
            ("Un résultat négatif est…", ["un bénéfice", "une perte", "un emprunt", "une subvention"], 1, "Les charges dépassent les produits."),
        ],
        medium=[
            ("Produits : 12 000 000 F ; charges : 10 700 000 F. Résultat ?", ["1 300 000 F", "22 700 000 F", "−1 300 000 F", "10 700 000 F"], 0, "12 000 000 − 10 700 000."),
            ("Le loyer du local est…", ["une charge", "un produit", "une immobilisation", "du capital"], 0, "C'est une consommation de l'exercice."),
            ("Où le résultat apparaît-il dans le bilan ?", ["À l'actif circulant", "Dans les capitaux propres", "Dans les dettes", "Il n'y apparaît pas"], 1, "Il appartient aux associés."),
            ("Le compte de résultat couvre…", ["une date précise", "une période", "toute la vie de l'entreprise", "un seul mois toujours"], 1, "C'est le « film » de l'exercice."),
        ],
        hard=[
            ("Les intérêts d'un emprunt sont…", ["des charges financières", "des produits financiers", "un remboursement de dette", "une immobilisation"], 0, "Le remboursement du capital, lui, n'est pas une charge."),
            ("Le remboursement du capital d'un emprunt est…", ["une charge", "une diminution de dette", "un produit", "une immobilisation"], 1, "Il réduit la dette au bilan."),
            ("Une subvention d'exploitation est…", ["une charge", "un produit", "une dette", "du capital"], 1, "Elle s'ajoute aux ressources de l'exercice."),
            ("Un bénéfice de 1 300 000 F conservé dans l'entreprise…", ["augmente les capitaux propres", "augmente les dettes", "diminue l'actif", "ne change pas le bilan"], 0, "Il renforce les ressources propres."),
        ],
    ),
    dict(
        branch="Gestion", domain="Management", subject="Marketing",
        title="Le marketing mix (4P)", author="sophie", published=50,
        description="Produit, prix, distribution et communication : construire une offre cohérente.",
        sections=[
            ("Le marketing et la cible",
             "Le marketing consiste à comprendre les besoins des clients pour leur proposer une offre adaptée et rentable. Avant tout, on segmente le marché et on choisit une cible : par exemple, les étudiants de Douala qui travaillent le soir.\n\n"
             "Le positionnement est l'image que l'on veut occuper dans l'esprit de cette cible : le moins cher, le plus pratique, le plus haut de gamme...",
             None),
            ("Produit et prix",
             "Produit : caractéristiques, qualité, marque, emballage, services associés (garantie, livraison).\n\n"
             "Prix : il doit couvrir les coûts, rester acceptable pour la cible et cohérent avec la concurrence et le positionnement. Stratégie d'écrémage : prix élevé au lancement ; stratégie de pénétration : prix bas pour conquérir vite des parts de marché.",
             None),
            ("Place (distribution)",
             "La distribution définit comment le produit arrive au client : vente directe, boutique, revendeurs, grande distribution, vente en ligne, livraison à domicile.\n\n"
             "Un circuit court (producteur → client) laisse plus de marge mais demande plus d'effort logistique.",
             None),
            ("Promotion (communication) et cohérence",
             "La communication fait connaître l'offre : publicité, réseaux sociaux, promotions, relations presse, bouche-à-oreille.\n\n"
             "Les 4P doivent être cohérents : un produit haut de gamme vendu au rabais dans un circuit discount brouille le positionnement.",
             "Exemple — application de soutien scolaire :\nProduit : cours vidéo + quiz · Prix : 2 500 F/mois\nPlace : application mobile · Promotion : WhatsApp et ambassadeurs étudiants"),
        ],
        summary=[
            "Segmenter, cibler, positionner avant de construire l'offre.",
            "Produit : caractéristiques, marque, services ; Prix : coûts, cible, concurrence.",
            "Place : circuits de distribution ; Promotion : faire connaître l'offre.",
            "Les 4P doivent être cohérents avec le positionnement.",
        ],
        easy=[
            ("Que désignent les 4P ?", ["Produit, Prix, Place, Promotion", "Plan, Profit, Prix, Public", "Produit, Personnel, Prix, Partenaires", "Prix, Publicité, Paiement, Profit"], 0, "Les quatre leviers du marketing mix."),
            ("Le « P » de Place correspond à…", ["l'emplacement du siège", "la distribution", "la place dans le classement", "le parking"], 1, "Comment le produit arrive au client."),
            ("Une campagne sur les réseaux sociaux relève de…", ["Produit", "Prix", "Place", "Promotion"], 3, "C'est de la communication."),
            ("La cible désigne…", ["les concurrents", "le groupe de clients visé", "le prix minimum", "le fournisseur"], 1, "Les clients que l'on veut atteindre."),
        ],
        medium=[
            ("Un prix bas au lancement pour gagner vite des clients est une stratégie de…", ["écrémage", "pénétration", "alignement", "prestige"], 1, "La pénétration vise la part de marché."),
            ("La garantie et la livraison font partie du…", ["Prix", "Produit", "Place", "Promotion"], 1, "Ce sont des services associés au produit."),
            ("Un circuit court signifie…", ["peu d'intermédiaires", "un délai court", "un prix bas", "une publicité courte"], 0, "Producteur → client, au plus un intermédiaire."),
            ("Le positionnement est…", ["le prix de vente", "l'image visée dans l'esprit de la cible", "l'emplacement en rayon", "le nombre de concurrents"], 1, "Comment on veut être perçu."),
        ],
        hard=[
            ("Quelle situation montre une incohérence des 4P ?", ["Produit de luxe vendu en boutique sélective", "Produit haut de gamme bradé en circuit discount", "Produit simple à prix bas en supermarché", "Service en ligne promu sur les réseaux sociaux"], 1, "Le prix et la distribution contredisent le positionnement."),
            ("L'écrémage convient surtout à…", ["un produit banal très concurrencé", "un produit innovant à forte valeur perçue", "un fin de série", "un produit de première nécessité"], 1, "Les premiers acheteurs acceptent un prix élevé."),
            ("Avant de fixer les 4P, il faut d'abord…", ["imprimer les affiches", "segmenter, cibler et positionner", "choisir le logo", "fixer le salaire des vendeurs"], 1, "Les 4P découlent de la stratégie."),
            ("Le prix doit au minimum…", ["être le plus bas du marché", "couvrir les coûts à terme", "être rond", "égaler celui du leader"], 1, "Sinon l'offre n'est pas rentable."),
        ],
    ),
    dict(
        branch="Gestion", domain="Management", subject="Gestion de projet",
        title="Planifier un projet", author="sophie", published=35,
        description="Objectifs SMART, découpage en tâches, planning de Gantt et suivi des risques.",
        sections=[
            ("Qu'est-ce qu'un projet ?",
             "Un projet est un ensemble d'actions temporaires mené pour atteindre un objectif unique, avec des ressources et un délai limités : organiser un forum des métiers, lancer un site web, ouvrir une boutique.\n\n"
             "Trois contraintes s'équilibrent : le coût, le délai et la qualité (le périmètre). Modifier l'une affecte les autres.",
             None),
            ("Des objectifs SMART",
             "Un bon objectif est Spécifique, Mesurable, Atteignable, Réaliste et Temporellement défini.\n\n"
             "« Améliorer le site » n'est pas SMART ; « publier 20 cours en ligne avant le 30 juin » l'est.",
             None),
            ("Découper le travail et planifier",
             "On découpe le projet en lots puis en tâches (WBS, organigramme des tâches). Pour chaque tâche : durée, responsable, ressources et dépendances.\n\n"
             "Le diagramme de Gantt représente les tâches sur une ligne du temps. Le chemin critique est la suite de tâches dont le moindre retard repousse la fin du projet.",
             "Tâche                     S1  S2  S3  S4\nRéserver la salle          ██\nContacter les entreprises  ██  ██\nCommunication                  ██  ██\nJour J                                 ██"),
            ("Suivre et maîtriser les risques",
             "On suit l'avancement réel par rapport au planning (réunions courtes, indicateurs) et on ajuste.\n\n"
             "Un risque est un événement incertain qui menacerait le projet : on évalue sa probabilité et son impact, puis on prévoit une action (éviter, réduire, transférer, accepter).",
             None),
        ],
        summary=[
            "Projet = objectif unique, ressources et délai limités ; triangle coût-délai-qualité.",
            "Objectifs SMART : spécifique, mesurable, atteignable, réaliste, temporel.",
            "Découper en tâches, puis planifier avec un Gantt ; repérer le chemin critique.",
            "Suivre l'avancement et traiter les risques (probabilité × impact).",
        ],
        easy=[
            ("Un projet est…", ["une activité permanente", "un ensemble d'actions temporaires vers un objectif", "un service de l'entreprise", "un budget annuel"], 1, "Il a un début et une fin."),
            ("Que signifie le M de SMART ?", ["Motivant", "Mesurable", "Modeste", "Mensuel"], 1, "On doit pouvoir mesurer l'atteinte."),
            ("Le diagramme de Gantt représente…", ["le budget", "les tâches dans le temps", "l'organigramme de l'entreprise", "les ventes"], 1, "Une barre par tâche sur une ligne du temps."),
            ("Quelles sont les trois contraintes classiques d'un projet ?", ["Coût, délai, qualité", "Prix, place, produit", "Actif, passif, résultat", "Risque, chance, hasard"], 0, "Le triangle du projet."),
        ],
        medium=[
            ("Lequel est un objectif SMART ?", ["Améliorer le site", "Avoir plus de clients", "Publier 20 cours avant le 30 juin", "Être les meilleurs"], 2, "Précis, mesurable et daté."),
            ("Le chemin critique est…", ["la tâche la plus chère", "la suite de tâches sans marge de retard", "la première tâche", "la liste des risques"], 1, "Tout retard repousse la fin du projet."),
            ("Le découpage du projet en tâches s'appelle…", ["Gantt", "WBS (organigramme des tâches)", "SWOT", "Bilan"], 1, "Work Breakdown Structure."),
            ("Réduire le délai sans changer le périmètre a souvent pour effet…", ["de baisser le coût", "d'augmenter le coût ou de réduire la qualité", "aucun effet", "d'augmenter le délai"], 1, "Les trois contraintes sont liées."),
        ],
        hard=[
            ("Un risque se priorise selon…", ["sa date seulement", "sa probabilité et son impact", "son responsable", "son coût de traitement seul"], 1, "Criticité = probabilité × impact."),
            ("Souscrire une assurance contre l'annulation d'un événement, c'est…", ["éviter le risque", "transférer le risque", "accepter le risque", "ignorer le risque"], 1, "Les conséquences sont transférées à l'assureur."),
            ("Tâches A (3 j) puis B (2 j) ; C (4 j) en parallèle de A et B. Durée minimale ?", ["4 jours", "5 jours", "9 jours", "7 jours"], 1, "Chemin A + B = 5 j, plus long que C."),
            ("Une tâche hors du chemin critique prend 1 jour de retard alors qu'elle a 3 jours de marge. La fin du projet…", ["est repoussée d'un jour", "n'est pas repoussée", "est avancée", "est repoussée de 3 jours"], 1, "La marge absorbe le retard."),
        ],
    ),
    # ======================================================================= LANGUES ET COMMUNICATION
    dict(
        branch="Langues et communication", domain="Anglais", subject="Anglais professionnel",
        title="Rédiger un e-mail professionnel en anglais", author="sophie", published=47,
        description="Structure, formules d'ouverture et de clôture, registre et erreurs fréquentes.",
        sections=[
            ("La structure d'un e-mail",
             "Un e-mail professionnel comprend un objet clair (subject line), une salutation, un paragraphe d'introduction qui annonce le but, le corps du message, une action attendue, une formule de clôture et la signature.\n\n"
             "Visez la concision : une idée par paragraphe, des phrases courtes.",
             "Subject: Request for internship information\n\nDear Ms Smith,\nI am writing to ask about internship opportunities in your marketing team.\n...\nI look forward to hearing from you.\nKind regards,\nGrâce Mbarga"),
            ("Ouvrir et conclure",
             "Ouverture : Dear Mr/Ms + nom de famille si vous connaissez le destinataire ; Dear Sir or Madam sinon ; Hi + prénom dans un échange moins formel.\n\n"
             "Clôture : Kind regards ou Best regards (neutre), Yours sincerely (très formel, après un nom), Yours faithfully (après Dear Sir or Madam, en anglais britannique).",
             None),
            ("Formules utiles",
             "Annoncer le but : I am writing to… / I am writing regarding…\n\n"
             "Demander poliment : Could you please… ? / I would be grateful if you could…\n\n"
             "Joindre un document : Please find attached… ; relancer : I am following up on my email of 3 May.",
             None),
            ("Erreurs fréquentes des francophones",
             "Faux amis : actually signifie « en fait » (pas « actuellement » = currently) ; eventually signifie « finalement » (pas « éventuellement » = possibly).\n\n"
             "Majuscules : les jours et les mois prennent une majuscule (Monday, June). On écrit « I » toujours en majuscule. Évitez les contractions (I'm, don't) dans un e-mail très formel.",
             None),
        ],
        summary=[
            "Objet clair, salutation, but, corps, action attendue, clôture, signature.",
            "Dear Mr/Ms + nom ; Dear Sir or Madam si inconnu ; Kind regards (neutre).",
            "I am writing to… ; Could you please… ? ; Please find attached…",
            "Faux amis : actually = en fait, eventually = finalement ; majuscules aux jours et mois.",
        ],
        easy=[
            ("Formule d'ouverture adaptée si vous ne connaissez pas le nom du destinataire ?", ["Hi guys,", "Dear Sir or Madam,", "Hello my friend,", "Yo,"], 1, "Formule formelle et neutre."),
            ("Comment dit-on « Veuillez trouver ci-joint » ?", ["Please find attached", "Please look joined", "Find here the join", "See attached please you"], 0, "Formule standard."),
            ("Quelle clôture est neutre et courante ?", ["Kisses", "Kind regards", "Bye bye", "See ya"], 1, "Kind regards convient à la plupart des situations."),
            ("Que met-on dans la « subject line » ?", ["La signature", "L'objet du message", "La date", "Le nom de l'entreprise uniquement"], 1, "Un objet clair aide le destinataire."),
        ],
        medium=[
            ("« Actually » signifie…", ["actuellement", "en fait", "activement", "exactement"], 1, "Actuellement se dit currently."),
            ("Quelle phrase annonce le but du message ?", ["I write you for…", "I am writing to ask about…", "I am writing for asking…", "I writing about…"], 1, "Structure : I am writing to + verbe."),
            ("Quelle demande est la plus polie ?", ["Send me the file.", "I want the file.", "Could you please send me the file?", "File, please."], 2, "Could you please… ? est poli."),
            ("Quel mot prend une majuscule en anglais ?", ["monday", "Monday", "aucun jour", "seulement sunday"], 1, "Les jours prennent toujours une majuscule."),
        ],
        hard=[
            ("Après « Dear Sir or Madam », en anglais britannique, on termine par…", ["Yours sincerely", "Yours faithfully", "Cheers", "Love"], 1, "Faithfully quand le nom est inconnu."),
            ("« Éventuellement, nous pourrions nous rencontrer » se traduit par…", ["Eventually, we could meet.", "Possibly, we could meet.", "Eventual, we meet.", "Finally we could meet."], 1, "Eventually = finalement ; possibly = éventuellement."),
            ("Pour relancer poliment, on écrit…", ["Why no answer?", "I am following up on my email of 3 May.", "Answer me quickly.", "Did you forget me?"], 1, "Formule de relance professionnelle."),
            ("Dans un e-mail très formel, il vaut mieux éviter…", ["les paragraphes", "les contractions comme I'm", "la signature", "l'objet"], 1, "Écrire I am plutôt que I'm."),
        ],
    ),
    dict(
        branch="Langues et communication", domain="Anglais", subject="Grammaire anglaise",
        title="Present simple et present perfect", author="sophie", published=40,
        description="Former et employer le present simple et le present perfect, et ne plus les confondre.",
        sections=[
            ("Le present simple",
             "Il exprime une habitude, une vérité générale ou un fait permanent : I work in Douala. Water boils at 100 °C.\n\n"
             "Formation : base verbale, avec -s à la 3e personne du singulier (he works). Négation et question avec do / does : She doesn't work. Does he work?",
             "I study every evening.\nShe studies on Saturdays.\nDo you live in Yaoundé?"),
            ("Le present perfect : formation",
             "have / has + participe passé : I have finished, she has visited. Négation : I haven't finished. Question : Have you finished?\n\n"
             "Participe passé des verbes réguliers en -ed (worked) ; les irréguliers s'apprennent : go → gone, see → seen, write → written.",
             None),
            ("Le present perfect : emplois",
             "Il relie le passé au présent : une expérience sans date précise (I have visited London), une action passée dont le résultat compte maintenant (I have lost my keys), une situation qui dure jusqu'à aujourd'hui avec for ou since.\n\n"
             "for + durée (for three years) ; since + point de départ (since 2023).",
             "I have lived here for three years.\nShe has worked at the bank since 2023.\nHave you ever been to Kribi?"),
            ("Present perfect ou prétérit ?",
             "Avec un moment passé précis et terminé (yesterday, last year, in 2020, ago), on emploie le prétérit : I visited London in 2020, pas I have visited London in 2020.\n\n"
             "Mots fréquents avec le present perfect : ever, never, already, yet, just.",
             None),
        ],
        summary=[
            "Present simple : habitudes et vérités ; -s à la 3e personne ; do / does.",
            "Present perfect : have / has + participe passé.",
            "Il relie passé et présent : expérience, résultat présent, durée jusqu'à maintenant.",
            "for + durée, since + point de départ ; date passée précise → prétérit.",
        ],
        easy=[
            ("Complétez : She ___ in a bank.", ["work", "works", "working", "worked has"], 1, "-s à la 3e personne du singulier."),
            ("Le present perfect se forme avec…", ["be + -ing", "have / has + participe passé", "did + base verbale", "will + base verbale"], 1, "I have finished."),
            ("Participe passé de « go » ?", ["goed", "went", "gone", "going"], 2, "go, went, gone."),
            ("Complétez : ___ you live in Douala?", ["Does", "Do", "Are", "Have"], 1, "Question au present simple avec do."),
        ],
        medium=[
            ("Complétez : I have lived here ___ three years.", ["since", "for", "ago", "during since"], 1, "for + durée."),
            ("Complétez : She has worked here ___ 2023.", ["for", "since", "ago", "from ago"], 1, "since + point de départ."),
            ("Quelle phrase est correcte ?", ["He don't like coffee.", "He doesn't like coffee.", "He doesn't likes coffee.", "He not like coffee."], 1, "doesn't + base verbale."),
            ("« Avez-vous déjà visité Kribi ? »", ["Did you ever visit Kribi?", "Have you ever been to Kribi?", "Do you ever visit Kribi?", "Are you ever visited Kribi?"], 1, "Expérience sans date : present perfect + ever."),
        ],
        hard=[
            ("Quelle phrase est correcte (moment passé précis) ?", ["I have visited London in 2020.", "I visited London in 2020.", "I have visit London in 2020.", "I visit London in 2020 already."], 1, "Date passée précise : prétérit."),
            ("Complétez : I ___ my keys, I can't open the door.", ["lost", "have lost", "lose", "am losing"], 1, "Résultat présent d'une action passée."),
            ("Complétez : Have you finished your report ___?", ["already", "yet", "since", "ago"], 1, "yet en fin de question."),
            ("Participe passé de « write » ?", ["wrote", "writed", "written", "writing"], 2, "write, wrote, written."),
        ],
    ),
    dict(
        branch="Langues et communication", domain="Communication", subject="Expression écrite",
        title="Rédiger un compte rendu", author="mehdi", published=52,
        description="Restituer une réunion ou un événement de façon fidèle, structurée et neutre.",
        sections=[
            ("Objectif et qualités",
             "Le compte rendu restitue ce qui s'est dit ou passé, pour informer les absents et garder une trace. Il doit être fidèle (rien d'inventé), objectif (pas d'opinion du rédacteur), clair et concis.\n\n"
             "Il se distingue du rapport, qui analyse une situation et propose des solutions.",
             None),
            ("L'en-tête",
             "Il précise l'objet de la réunion, la date, le lieu, les participants (présents, excusés), le rédacteur et l'ordre du jour.",
             "Compte rendu — Réunion du bureau des étudiants\nDate : 12 novembre · Lieu : salle B2\nPrésents : 8 · Excusés : 2 · Rédactrice : L. Ndongo\nOrdre du jour : forum des métiers, budget"),
            ("Le corps",
             "On suit l'ordre du jour, point par point, avec des titres. Pour chaque point : la question posée, les positions exprimées, les décisions prises.\n\n"
             "Style : phrases courtes, présent de narration ou passé composé, discours rapporté (« Le trésorier indique que le budget est atteint »). On évite le « je » et les jugements.",
             None),
            ("Les décisions et le suivi",
             "On termine par un récapitulatif des décisions et un tableau des actions : quoi, qui, pour quand. On indique la date de la prochaine réunion.\n\n"
             "Relisez avant diffusion : orthographe, noms propres, chiffres.",
             "Action                         Responsable   Échéance\nRéserver l'amphithéâtre        A. Takam       20/11\nContacter 10 entreprises       M. Ewane       30/11"),
        ],
        summary=[
            "Compte rendu : fidèle, objectif, clair, concis ; ≠ rapport (analyse + propositions).",
            "En-tête : objet, date, lieu, participants, rédacteur, ordre du jour.",
            "Corps : point par point, discours rapporté, sans jugement personnel.",
            "Fin : décisions, tableau des actions (qui, quoi, quand), prochaine réunion.",
        ],
        easy=[
            ("Le compte rendu doit être avant tout…", ["fidèle et objectif", "drôle", "très long", "personnel"], 0, "Il restitue sans déformer."),
            ("Où indique-t-on la date et les participants ?", ["En conclusion", "Dans l'en-tête", "En annexe seulement", "Nulle part"], 1, "L'en-tête situe la réunion."),
            ("Le corps du compte rendu suit…", ["l'ordre alphabétique", "l'ordre du jour", "l'ordre d'arrivée des participants", "aucun ordre"], 1, "Point par point."),
            ("Le compte rendu sert à…", ["donner son avis", "informer et garder une trace", "vendre un produit", "remplacer la réunion"], 1, "Il informe les absents et conserve les décisions."),
        ],
        medium=[
            ("Quelle phrase convient à un compte rendu ?", ["Je pense que le budget est trop élevé.", "Le trésorier indique que le budget est atteint.", "Heureusement, tout s'est bien passé !", "On a bien rigolé."], 1, "Discours rapporté et neutre."),
            ("Quelle différence avec un rapport ?", ["Aucune", "Le rapport analyse et propose des solutions", "Le compte rendu est toujours plus long", "Le rapport n'a pas d'en-tête"], 1, "Le compte rendu restitue, le rapport analyse."),
            ("Le tableau des actions précise…", ["les opinions de chacun", "qui fait quoi et pour quand", "les absents uniquement", "le menu du déjeuner"], 1, "Il organise le suivi."),
            ("Quel temps est le plus adapté ?", ["Le futur antérieur", "Le présent de narration ou le passé composé", "Le conditionnel passé", "L'impératif"], 1, "Ils rendent le récit clair."),
        ],
        hard=[
            ("Un participant tient des propos vifs. Comment les restituer ?", ["Les citer mot pour mot avec indignation", "Reformuler l'idée de façon neutre", "Les supprimer", "Ajouter son commentaire"], 1, "On reste fidèle sur le fond, neutre sur la forme."),
            ("Que faut-il vérifier avant diffusion ?", ["Seulement la mise en page", "Orthographe, noms propres et chiffres", "Le nombre de pages", "Rien"], 1, "Une erreur de chiffre ou de nom nuit à la fiabilité."),
            ("Un point de l'ordre du jour n'a pas été traité. On…", ["l'invente", "le signale comme reporté", "le supprime de l'en-tête", "le traite à la place des participants"], 1, "Fidélité : on indique qu'il est reporté."),
            ("Quelle formulation respecte l'objectivité ?", ["La présentation brillante de Boris", "Boris présente les résultats du sondage", "Boris, comme toujours, a trop parlé", "La présentation était ennuyeuse"], 1, "Aucun jugement de valeur."),
        ],
    ),
    dict(
        branch="Langues et communication", domain="Communication", subject="Expression orale",
        title="Prendre la parole en public", author="mehdi", published=33,
        description="Préparer, structurer et délivrer une intervention orale claire et convaincante.",
        sections=[
            ("Préparer son intervention",
             "Commencez par trois questions : qui est mon public ? Quel est mon objectif (informer, convaincre, faire agir) ? De combien de temps je dispose ?\n\n"
             "Formulez votre message clé en une phrase. Tout le reste doit le servir.",
             None),
            ("Structurer le discours",
             "Introduction : une accroche (question, chiffre, anecdote), le sujet et le plan annoncé.\n\n"
             "Développement : deux ou trois parties, chacune illustrée par un exemple. Conclusion : rappel du message clé et ouverture ou appel à l'action.\n\n"
             "À l'oral, on répète davantage qu'à l'écrit : annoncez, développez, résumez.",
             None),
            ("La voix et le corps",
             "Parlez plus lentement qu'en conversation, articulez et marquez des pauses. Variez le ton pour souligner les idées importantes.\n\n"
             "Regardez l'ensemble du public, gardez une posture ouverte et stable, et utilisez des gestes simples. Les supports (diapositives) illustrent : ils ne doivent pas être lus.",
             None),
            ("Gérer le trac et les questions",
             "Le trac est normal : répétez à voix haute, chronométrez-vous, respirez lentement avant de commencer. Connaître parfaitement son introduction aide à démarrer sereinement.\n\n"
             "Face à une question : écoutez jusqu'au bout, reformulez-la, répondez brièvement. Si vous ne savez pas, dites-le et proposez de revenir vers la personne.",
             None),
        ],
        summary=[
            "Public, objectif, durée ; un message clé en une phrase.",
            "Accroche + plan ; 2 ou 3 parties illustrées ; conclusion et appel à l'action.",
            "Débit lent, pauses, regard sur tout le public ; les diapositives ne se lisent pas.",
            "Répéter à voix haute, respirer ; reformuler les questions, admettre ne pas savoir.",
        ],
        easy=[
            ("Avant de préparer un exposé, il faut d'abord identifier…", ["la couleur des diapositives", "le public et l'objectif", "la tenue", "le nombre de blagues"], 1, "Tout part du public et de l'objectif."),
            ("Une bonne introduction contient…", ["une accroche et le plan", "toutes les conclusions", "les remerciements uniquement", "les annexes"], 0, "Accroche, sujet, plan."),
            ("À l'oral, il vaut mieux parler…", ["très vite", "plus lentement qu'en conversation", "sans pause", "en lisant ses notes"], 1, "Le public doit suivre."),
            ("Les diapositives doivent être…", ["lues mot à mot", "un support d'illustration", "remplies de texte", "évitées toujours"], 1, "Elles illustrent le discours."),
        ],
        medium=[
            ("Le « message clé » est…", ["la première diapositive", "l'idée principale résumée en une phrase", "la liste des sources", "la question du public"], 1, "Tout le discours le sert."),
            ("Pourquoi répéter davantage à l'oral qu'à l'écrit ?", ["Pour remplir le temps", "Le public ne peut pas relire", "Par habitude", "Pour impressionner"], 1, "Annoncer, développer, résumer."),
            ("Que faire face à une question dont on ignore la réponse ?", ["Inventer", "Le reconnaître et proposer de revenir vers la personne", "Ignorer la question", "Changer de sujet"], 1, "L'honnêteté renforce la crédibilité."),
            ("Quelle accroche est efficace ?", ["« Bon, alors, euh… »", "Un chiffre frappant lié au sujet", "« Je ne suis pas très préparé »", "La lecture du plan détaillé"], 1, "Elle capte l'attention."),
        ],
        hard=[
            ("Avant de répondre à une question, il est utile de…", ["la reformuler", "regarder ses notes longuement", "interrompre la personne", "répondre à une autre question"], 0, "On vérifie la compréhension et on la partage avec la salle."),
            ("Un exposé pour faire agir doit se conclure par…", ["un résumé technique", "un appel à l'action précis", "une blague", "la bibliographie"], 1, "Le public doit savoir quoi faire."),
            ("Le meilleur moyen de réduire le trac est…", ["improviser", "répéter à voix haute et se chronométrer", "apprendre tout par cœur sans comprendre", "éviter de regarder le public"], 1, "La préparation rassure."),
            ("Combien de parties principales est-il conseillé de développer dans un exposé court ?", ["Une seule", "Deux ou trois", "Six ou plus", "Autant que de diapositives"], 1, "Le public retient mieux une structure simple."),
        ],
    ),
]
