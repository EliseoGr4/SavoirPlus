# Savoir+ — jeu de données réaliste

Contenu fictif mais crédible pour présenter, tester ou former sur la plateforme : **4 branches, 8 domaines, 15 matières, 20 cours publiés + 2 brouillons, 60 quiz (239 questions), 2 administrateurs, 20 apprenants**, avec lectures, tentatives, avis et certifications calculés par les règles de la plateforme.

## 1. Ce que contient le jeu

| Branche | Domaine | Matières → cours |
|---------|---------|------------------|
| Informatique | Développement web | Python → *Variables, types et opérateurs* · *Structures de contrôle* · *Fonctions et modules* · (*Programmation orientée objet*, brouillon) ; JavaScript → *Les bases de JavaScript* |
| | Données | Bases de données et SQL → *Modèle relationnel* · *Requêtes SELECT* · *Jointures* · (*Normalisation*, brouillon) ; Analyse de données → *Statistiques descriptives* |
| Sciences | Mathématiques | Algèbre → *Équations et inéquations du premier degré* ; Probabilités → *Introduction aux probabilités* |
| | Physique | Mécanique → *Mouvement, vitesse et accélération* ; Électricité → *Circuits électriques et loi d'Ohm* |
| Gestion | Comptabilité | Comptabilité générale → *Le bilan comptable* · *Le compte de résultat* |
| | Management | Marketing → *Le marketing mix (4P)* ; Gestion de projet → *Planifier un projet* |
| Langues et communication | Anglais | Anglais professionnel → *Rédiger un e-mail professionnel en anglais* ; Grammaire anglaise → *Present simple et present perfect* |
| | Communication | Expression écrite → *Rédiger un compte rendu* ; Expression orale → *Prendre la parole en public* |

Chaque cours publié a :
- un **PDF de cours** (6 pages : présentation, une page par partie avec exemples, page « À retenir ») ;
- un **résumé PDF** d'une page ;
- **3 quiz** (facile, moyen, difficile) de 4 questions chacun, avec explications.

**Comptes** (mot de passe commun par défaut : `Savoir2026!`, à changer) :
- administrateurs : Mehdi Kaci `mehdi.kaci@exemple.fr`, Sophie Roux `s.roux@exemple.fr` ;
- 20 apprenants aux profils variés (bons, moyens, en difficulté, peu actifs), dont Paul Ndzana **désactivé** et Linda Abena **invitation en attente** (sans mot de passe). Liste complète : `comptes.csv`.

**Activité simulée sur ~3 mois** : environ 210 tentatives, 60 lectures de PDF, une vingtaine d'avis, 13 certifications (codes et moyennes dans `certifications.csv`). Les données sont reproductibles : même graine (`--seed`), mêmes résultats.

## 2. Contenu du dossier exporté

```
donnees/
├── LISEZMOI.md          ce fichier
├── catalogue.csv        les 22 cours : branche, domaine, matière, statut, pages, auteur, nombre de questions, nom des fichiers
├── comptes.csv          les 22 comptes : nom, e-mail, rôle, mot de passe, statut, niveau, filière
├── certifications.csv   les certifications délivrées : code, apprenant, domaine, moyenne, date, fichier
├── cours/               22 PDF de cours  (NN_titre.pdf)
├── resumes/             20 résumés PDF   (NN_titre_resume.pdf)
├── quiz/                60 banques Excel au format d'import (NN_titre_facile|moyen|difficile.xlsx)
└── certificats/         certificats PDF délivrés (avec QR code de vérification)
```
Les fichiers `.csv` utilisent le point-virgule et s'ouvrent directement dans Excel.

## 3. Méthode A — installation automatique (recommandée)

Depuis le dossier du projet, environnement virtuel activé :

```bash
python manage.py migrate
python manage.py seed_realistic                 # sur une base sans catalogue
```
Si la base contient déjà un catalogue (par exemple les données de `seed_demo`) :
```bash
python manage.py seed_realistic --reset         # demande de taper « oui » ; --yes pour ne pas demander
```
`--reset` **efface tout le contenu pédagogique** (branches, cours, quiz, tentatives, progression, certifications, avis, conversations, notifications, journal) ainsi que les comptes portant les adresses du jeu ; les autres comptes sont conservés. Faites une sauvegarde avant de l'utiliser sur une base réelle. L'opération est atomique : en cas d'erreur, rien n'est modifié.

Options :

| Option | Effet |
|--------|-------|
| `--password "MotDePasse"` | Mot de passe de tous les comptes créés |
| `--export donnees` | Écrit aussi les fichiers décrits en section 2 dans le dossier `donnees` |
| `--seed 7` | Autre tirage de l'activité simulée (autres scores et dates) |

La commande crée les fichiers dans `MEDIA_ROOT`, indexe les PDF pour l'assistant, importe les quiz **avec le véritable importeur Excel** (mêmes contrôles que l'écran *Imports Excel*), publie les quiz, puis calcule progression et certifications avec les règles de la plateforme.

Vérification : connectez-vous avec `amina.benali@exemple.fr` (certification « Données », code SP-DON-2026-0417) puis avec `mehdi.kaci@exemple.fr` sur `/gestion/connexion/` (vue d'ensemble, statistiques, journal).

## 4. Méthode B — saisie manuelle par l'interface

Utile pour une plateforme déjà en service, ou pour ne reprendre qu'une partie des cours. Elle utilise les fichiers exportés.

1. **Catalogue** (*Administration → Catalogue*) : créer les branches, domaines et matières en suivant `catalogue.csv`. Le seuil de certification (70 %) est commun à tous les domaines.
2. **Cours** (*Catalogue → matière → Ajouter un cours*) : titre et description (colonnes de `catalogue.csv`), déposer `cours/NN_titre.pdf` comme **Cours PDF** et `resumes/NN_titre_resume.pdf` comme **Résumé PDF**, statut **Publié**.
3. **Quiz** (*Imports Excel*) : pour chaque cours, choisir le cours cible, le niveau (facile, moyen, difficile) et déposer le fichier `quiz/NN_titre_<niveau>.xlsx` correspondant. Un quiz créé par import démarre **en brouillon** : le publier ensuite dans *Quiz et questions → Gérer → Statut : Publié*.
4. **Comptes** (*Utilisateurs → Inviter*) : inviter les personnes de `comptes.csv` ; chacune choisit son mot de passe via le lien reçu par e-mail (ou transmis par vous si aucun serveur d'e-mail n'est configuré).
5. **Certificats** : ils sont délivrés automatiquement quand un apprenant remplit les conditions. Les PDF du dossier `certificats/` correspondent à l'activité simulée de la méthode A et servent d'exemples : ils ne sont pas importables (un certificat n'est valable que s'il existe dans la base, ce que vérifie le QR code).

L'activité simulée (tentatives, lectures, avis) n'existe qu'avec la méthode A.

## 5. Remarques

- Noms, adresses e-mail et contenus sont **fictifs** ; le domaine `exemple.fr` ne doit pas recevoir d'e-mails réels : ne configurez pas de serveur SMTP en production avec ces comptes.
- Avant une mise en production, supprimez ou désactivez ces comptes, ou relancez `seed_realistic` uniquement sur une base de démonstration.
- Les certificats et les liens de vérification utilisent `SITE_URL` : renseignez-le avant l'export si les certificats doivent pointer vers votre adresse publique.
- Pour modifier le contenu : `backoffice/realistic/content_info_sciences.py`, `content_gestion_langues.py` (cours, résumés, questions) et `people.py` (comptes et profils), puis relancer avec `--reset`.
