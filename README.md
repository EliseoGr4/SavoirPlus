# Savoir+ v2

**Savoir+** est une plateforme d’apprentissage en ligne (LMS) développée avec **Django 5.2** et **Python 3.12**. Elle permet de structurer des cours PDF, d’évaluer les apprenants par des quiz multi-niveaux, de suivre leur progression, de délivrer des certificats PDF vérifiables par QR code et d’interroger un assistant pédagogique basé sur le contenu des cours.

> Pour les étapes détaillées d’installation et de lancement en local ou avec Docker, consultez le guide **[LANCEMENT.md](./LANCEMENT.md)**.  
> Pour héberger gratuitement la plateforme (espace apprenant, administration et base de données), consultez **[HEBERGEMENT.md](./HEBERGEMENT.md)**.

---

## Fonctionnalités principales

### 1. Pages publiques et accès
- **Accueil & catalogue public** (`/`, `/formations/`) : présentation des branches, domaines, matières et cours publiés sans compte requis (la lecture des PDF, les quiz et l’assistant demandent une connexion).
- **Inscription et connexion** (`/inscription/`, `/connexion/`) :
  - Inscription avec validation du mot de passe (6 caractères minimum par défaut) et acceptation obligatoire des conditions d’utilisation (horodatée).
  - Option *« Se souvenir de moi »* (session de 30 jours par défaut) et bouton d’affichage du mot de passe.
  - Réinitialisation du mot de passe par e-mail (`/mot-de-passe/oublie/`, lien signé valable 3 jours).
- **Connexion administrateur dédiée** (`/gestion/connexion/`) : accès réservé aux comptes ayant le rôle administrateur, avec journalisation des connexions et limitation des tentatives échouées (protection anti force brute, `LOGIN_MAX_ATTEMPTS`).
- **Vérification publique des certificats** (`/verifier/<code>/`) : page publique cible des QR codes imprimés sur les certificats PDF (titulaire, domaine, moyenne, date).
- **Pages légales et d’aide** : confidentialité, conditions d’utilisation, aide.

### 2. Espace apprenant
- **Tableau de bord** (`/tableau-de-bord/`) : vue synthétique avec le *« prochain petit pas »* (dernier cours lu ou tenté) et des recommandations personnalisées.
- **Catalogue & Explorer** (`/explorer/`, `/recherche/`, `/matieres/<id>/`) : navigation par **Branche → Domaine → Matière → Cours** et recherche.
- **Mes cours** (`/mes-cours/`) : distinction entre cours *En cours* et cours *Terminés*.
- **Lecteur PDF intégré avec suivi de lecture (« % lu »)** (`/cours/<id>/`) :
  - Lecture du PDF directement dans la page via **PDF.js** (avec reprise à la dernière page consultée).
  - Mesure automatique du pourcentage de pages lues (transmise au serveur en continu) et téléchargement du cours et du résumé PDF (accès réservé aux utilisateurs connectés).
  - **Notes et avis** (`/cours/<id>/avis/`) : note de 1 à 5 étoiles et commentaire modifiable/supprimable par l’apprenant.
- **Quiz multi-niveaux** (`/quiz/<id>/commencer/`, `/tentative/<id>/`) :
  - Jusqu’à 3 niveaux par cours (*facile*, *moyen*, *difficile*), avec une question par page et enregistrement des réponses au clic.
  - Options configurables par quiz : **ordre aléatoire** (questions et choix) et **chronomètre** (1 à 600 minutes avec soumission automatique à l’échéance).
  - **Résultat et correction détaillée** (`/tentative/<id>/resultat/`) : affichage du score, du pourcentage, des explications et mode **« Refaire uniquement mes erreurs »** (`/tentative/<id>/mes-erreurs/`, entraînement non comptabilisé dans la moyenne ni la certification).
- **Progression** (`/progression/`) : progression globale (moyenne des meilleurs scores des cours tentés), taux de réussite, courbe hebdomadaire sur 7 semaines glissantes et historique des tentatives.
- **Certifications PDF + QR code** (`/certifications/`, `/certifications/<id>/telecharger/`) :
  - Délivrance automatique dès que les cours publiés d’un domaine sont tentés (réglable via `CERTIFICATION_REQUIRE_ALL_COURSES`) et que la moyenne atteint le seuil commun (70 % par défaut).
  - Génération d’un certificat PDF (ReportLab) avec code unique (`SP-<DOM>-<ANNÉE>-<4CHIFFRES>`), QR code de vérification et bouton de partage LinkedIn.
- **Notifications et rappels de révision espacés** (`/notifications/`) :
  - Cloche en barre supérieure et centre de notifications (nouveau cours publié, résultat de quiz, certification obtenue, rappel de révision, réponse de l’assistant).
  - Rappels de révision espacés (J+1, +3, +7, +14, +30 jours) via `python manage.py send_reminders`.
- **Profil et préférences** (`/profil/`) : photo de profil, niveau d’études, filière, choix de la langue (FR/EN) et préférences de notifications par événement.

### 3. Assistant pédagogique
- **Page dédiée et tiroir intégré au cours** (`/assistant/`, `/assistant/envoyer/`) : historique des conversations et questions contextuelles.
- **Sources citées cliquables** : les PDF des cours et résumés sont indexés en base (`CourseChunk`, via `pypdf` et `index_courses`) ; chaque réponse cite ses sources avec lien direct vers la page du cours.
- **Moteurs configurables** (`AI_PROVIDER`) :
  - `local` (par défaut, gratuit et sans API externe) : sélectionne et cite les passages pertinents du cours et des corrections.
  - `anthropic` (Claude) ou `openai` (et API compatibles via `AI_BASE_URL` : Mistral, Groq, Ollama…).
- **Garde-fous** : quota journalier par apprenant (`AI_DAILY_QUOTA=40`), limite de longueur des questions (`1 200` caractères), protection contre l’injection de code (échappement HTML) et filtrage des détournements de consignes.

### 4. Espace d’administration (Back-office)
Accessible depuis `/gestion/` (connexion sur `/gestion/connexion/`) :
- **Vue d’ensemble et journal d’activités** (`/gestion/`, `/gestion/journal/`) : indicateurs globaux et audit des actions (connexions admin, publications, imports, invitations, certifications…).
- **Gestion du catalogue** (`/gestion/catalogue/`) : interface à 3 colonnes (Branches, Domaines, Matières) et réglage du **seuil de certification commun** à tous les domaines.
- **Gestion des cours** (`/gestion/cours/`) : statuts *Brouillon*, *Publié* (notifie les apprenants), *Archivé* (conserve les résultats avec possibilité de restauration) et suppression sécurisée avec **bandeau d’impact** (nombre de quiz, questions, tentatives et apprenants affectés).
- **Gestion des quiz et questions** (`/gestion/quiz/`) : création par niveau, activation du chronomètre et de l’ordre aléatoire, éditeur de questions (2 à 4 choix, points, explication).
- **Import Excel de banques de questions** (`/gestion/imports/`) :
  - Import de fichiers `.xlsx` (colonnes `enonce`, `choix_1`, `choix_2`, `choix_3`, `choix_4`, `bonne_reponse`, `explication`, `points`), téléchargement d’un modèle `.xlsx` prêt à l’emploi (`/gestion/imports/modele.xlsx`), historique des imports et **rapport CSV des lignes rejetées** (`/gestion/imports/<id>/rapport.csv`).
- **Gestion des utilisateurs et invitations** (`/gestion/utilisateurs/`) : création/invitation par e-mail avec lien d’activation valable 3 jours (ou lien affiché sans serveur SMTP), modification de rôle/profil, activation/désactivation.
- **Statistiques et exports** (`/gestion/statistiques/`, `/gestion/exports/<kind>.<fmt>`) : apprenants actifs sur 30 jours, taux de réussite, score moyen par niveau, quiz les plus difficiles, évolution hebdomadaire et exports **Excel (`.xlsx`) / CSV**.

### 5. Langues, ergonomie et mode hors ligne (PWA)
- **Bilingue Français / Anglais** (`/langue/`, `locale/en/`) : bascule instantanée dans la barre supérieure, appliquée également aux e-mails et certificats PDF.
- **Mode sombre & accessibilité** : thème clair/sombre mémorisé localement, navigation clavier, version mobile avec barre de navigation basse.
- **PWA & lecture hors ligne** (`/manifest.webmanifest`, `/sw.js`, `/hors-ligne/`) : installation possible et mise en cache locale des cours enregistrés pour lecture hors connexion.

---

## Pile technique et structure du projet

- **Backend** : Python 3.10+ (3.12 recommandé), Django 5.2, Gunicorn, WhiteNoise.
- **Base de données** : SQLite (par défaut en développement), PostgreSQL ou MySQL/MariaDB (scripts SQL fournis dans `database/`).
- **Bibliothèques clés** ([requirements.txt](./requirements.txt)) : `openpyxl` (imports/exports Excel), `reportlab` (certificats PDF), `Pillow` (images/avatars), `pypdf` (extraction et indexation des PDF).

```text
.
├── manage.py                 # Point d'entrée des commandes Django
├── requirements.txt          # Dépendances Python
├── .env.example              # Modèle de configuration
├── Dockerfile · docker-compose.yml · docker-entrypoint.sh
├── instructions.md           # Guide détaillé d'installation et de gestion
├── config/                   # Réglages Django, URLs racine, pages publiques et PWA
├── accounts/                 # Comptes, rôles (admin/apprenant), connexion, profil, invitations
├── catalog/                  # Catalogue 4 niveaux, lecteur PDF, % lu, avis
├── learning/                 # Quiz, notation, progression, certifications PDF + QR, tests
├── assistant/                # Indexation des PDF, recherche plein texte, moteur local / LLM
├── activity/                 # Notifications (cloche + e-mails) et journal d'audit
├── backoffice/               # Administration, import Excel, statistiques, exports, seed_demo / seed_realistic
├── database/                 # Schémas SQL (SQLite, PostgreSQL, MySQL) et migrations v1 -> v2
├── locale/                   # Traductions anglaises (django.po / django.mo)
├── static/                   # CSS, JS (PDF.js, lecteur, assistant), polices Inter & Lora, icônes PWA
└── templates/                # Gabarits HTML (public, auth, apprenant, administrateur)
```

---

## Comptes de démonstration

Avec le jeu de données réaliste (`python manage.py seed_realistic`) ou le jeu minimal (`seed_demo`), le mot de passe commun par défaut est **`Savoir2026!`** :

| Rôle | Adresse e-mail | Page de connexion |
|------|----------------|-------------------|
| Administrateur | `mehdi.kaci@exemple.fr` ou `s.roux@exemple.fr` | `/gestion/connexion/` |
| Apprenante (certifiée « Données ») | `amina.benali@exemple.fr` | `/connexion/` |
| Apprenants | `brice.mballa@exemple.fr`, `nadine.t@exemple.fr` | `/connexion/` |

> **Sécurité** : ne conservez jamais ces comptes ni `DEBUG=1` en production. Consultez [LANCEMENT.md](./LANCEMENT.md) pour démarrer l’application étape par étape.
