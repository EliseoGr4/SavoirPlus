# Savoir+ v2 — guide d’installation, de personnalisation et de gestion

Plateforme d’apprentissage en ligne (Django 5.2 / Python 3.12). La version 2 applique la maquette mise à jour (35 écrans desktop et mobile) et les évolutions validées.

---

## 1. Contenu du projet

```
savoirplus/
├── manage.py · requirements.txt · .env.example · instructions.md
├── Dockerfile · docker-compose.yml · docker-entrypoint.sh
├── config/        réglages, URL racine, pages publiques (pages.py : accueil, pages légales, PWA)
├── accounts/      comptes, connexion apprenant / administrateur, inscription, mot de passe oublié, invitation, profil
├── catalog/       branche, domaine, matière, cours ; Explorer, catalogue public, cours + lecteur PDF, avis
├── learning/      quiz, tentatives, progression, lecture (% lu), certifications (PDF + QR), tableau de bord apprenant
├── assistant/     assistant pédagogique : conversations, index des PDF, appel au modèle de langage
├── activity/      notifications (cloche + e-mail) et journal d’activités
├── backoffice/    administration : vue d’ensemble, catalogue, cours, quiz, imports, utilisateurs, statistiques, exports
│   └── management/commands/  seed_demo, recompute_progress, send_reminders, index_courses
├── templates/ · static/ (css, js, polices Inter et Lora, pdf.js, images de la maquette)
├── locale/en/     traduction anglaise (django.po / django.mo)
├── database/      scripts SQL (sqlite, postgresql, mysql) + mises à jour v1 → v2 + generate_sql.py
└── media/         fichiers déposés (créé automatiquement)
```

### 1.1 Évolutions réalisées (numéros de la liste validée)

| Bloc | Numéros | Remarques |
|------|---------|-----------|
| A. Identité et navigation | 1, 2, 3, 5, 6, 7 | Charte de la maquette (palette, Lora/Inter **embarquées**, rayons 8/12/16/22). Barre latérale, barre supérieure (recherche, langue, cloche, mode sombre, avatar). Interface **FR / EN**. Version mobile avec navigation basse à 4 onglets. Vignettes de matières par **fichier déposé** ou **adresse en ligne**. |
| B. Pages publiques et accès | 8, 9, 10, 11, 12, 13, 14, 15 | Accueil public, catalogue public (lecture réservée aux connectés), connexion v2 (« Se souvenir de moi », afficher le mot de passe), mot de passe oublié par e-mail, inscription v2 (**6 caractères minimum**, conditions obligatoires), pages Confidentialité / Conditions / Aide, connexion administrateur dédiée, date d’acceptation des conditions enregistrée. |
| C. Espace apprenant | 16, 17, 19, 20, 21, 23, 25, 28, 29, 30, 31, 32, 33, 34 | Tableau de bord, « prochain petit pas », recommandations, Explorer v2, Mes cours, **% lu** mesuré dans le lecteur PDF (pas de notions : D4), quiz v2 (sauvegarde au clic), résultat v2, courbe hebdomadaire, certifications v2 (consultation en ligne), profil v2 (niveau et filière **facultatifs**), préférences et centre de notifications + e-mails, paramètres du compte. |
| D. Assistant | 35, 36, 39 | Page Assistant (historique, nouvelle conversation, exemples de questions), tiroir dans le cours avec sources cliquables, **assistant réel** (modèle de langage via API, réponses limitées aux PDF et corrections du cours, quotas, journal, filtres). |
| E. Administration | 41, 42, 43, 44, 45, 46, 47, 49, 51, 52, 53, 54, 55, 56, 57 | Vue d’ensemble (sans répartition des niveaux), journal d’activités, catalogue en 3 colonnes, formulaire de domaine avec **seuil commun à tous les domaines**, bandeau d’impact avant suppression (option Archiver), formulaire de cours v2, statut des quiz, éditeur de question v2, import Excel v2 (glisser-déposer, rapport téléchargeable, « Importé par »), utilisateurs v2, modification de compte, **invitation par e-mail**, statistiques, exports CSV / Excel. |
| F. Autres | 61, 62, 63, 64, 70, 71, 72 | Ordre aléatoire et chronomètre optionnels, « Refaire uniquement mes erreurs », rappels de révision espacés, QR code + partage LinkedIn, PWA et lecture hors ligne, mode sombre et accessibilité, notes et avis. |

Décisions appliquées : **D1** progression globale = moyenne des meilleurs scores des cours tentés ; taux de réussite = part des tentatives ≥ seuil ; apprenant actif = connecté dans les 30 derniers jours. **D2** « % lu » (pages affichées), « % complété » (cours validés), « terminé » (toutes les pages lues). **D3** assistant réel (39). **D4** PDF seulement, sans notions. **D5** catalogue public, lecture connectée. **D6** données de démonstration alignées (Sophie Roux, Brice Mballa, Nadine Tchoumi, Paul Ndzana ; POO en brouillon ; « Statistiques descriptives » ; SP-DON-2026-0417). **D7** e-mails : serveur SMTP gratuit pris en charge (section 3.2), console en développement. **D8** français par défaut, anglais disponible. **D9 / D10** non retenues : la suppression définitive reste l’action par défaut (l’archivage est proposé à côté), pas d’objectif hebdomadaire.

### 1.2 Pages principales

| Écran (maquette) | Rôle | URL |
|------------------|------|-----|
| Accueil public · Catalogue public | Visiteur | `/` · `/formations/` |
| Connexion · Inscription · Mot de passe oublié | Visiteur | `/connexion/` · `/inscription/` · `/mot-de-passe/oublie/` |
| Connexion administrateur | Administrateur | `/gestion/connexion/` |
| Tableau de bord · Explorer · Mes cours | Apprenant | `/tableau-de-bord/` · `/explorer/` · `/mes-cours/` |
| Cours (aperçu, lecteur PDF, résumé, avis, tiroir assistant) | Apprenant | `/cours/<id>/` |
| Quiz · Résultat | Apprenant | `/tentative/<id>/` · `/tentative/<id>/resultat/` |
| Progression · Certifications · Assistant · Profil · Notifications | Apprenant | `/progression/` · `/certifications/` · `/assistant/` · `/profil/` · `/notifications/` |
| Vue d’ensemble · Journal | Administrateur | `/gestion/` · `/gestion/journal/` |
| Catalogue (3 colonnes) · Cours · Quiz et questions | Administrateur | `/gestion/catalogue/` · `/gestion/cours/` · `/gestion/quiz/` |
| Imports Excel · Utilisateurs · Statistiques | Administrateur | `/gestion/imports/` · `/gestion/utilisateurs/` · `/gestion/statistiques/` |
| Vérification publique d’un certificat (cible du QR code) | Tous | `/verifier/<code>/` |

---

## 2. Démarrage rapide (poste local)

Prérequis : Python 3.10 ou plus récent (3.12 recommandé).

**Linux / macOS**
```bash
cd savoirplus
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo            # données d’exemple (facultatif)
python manage.py runserver
```

**Windows (PowerShell)**
```powershell
cd savoirplus
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```
Ouvrir <http://127.0.0.1:8000>.

### Comptes de démonstration (créés par `seed_demo`, mot de passe `Savoir2026!`)

| Rôle | E-mail |
|------|--------|
| Administrateur | `mehdi.kaci@exemple.fr`, `s.roux@exemple.fr` |
| Apprenante (activité complète, certification « Données ») | `amina.benali@exemple.fr` |
| Apprenants | `brice.mballa@exemple.fr`, `nadine.t@exemple.fr` (`p.ndzana@exemple.fr` est désactivé) |

Mot de passe personnalisé : `python manage.py seed_demo --password "MonMotDePasse"`. **Ne laissez jamais ces comptes en production.**

### 2.1 Jeu de données réaliste (4 branches)
La base `db.sqlite3` livrée contient déjà ce jeu de données. Pour le recréer ou l'installer sur une autre base :
```bash
python manage.py seed_realistic                  # base sans catalogue
python manage.py seed_realistic --reset          # remplace le catalogue existant (demande confirmation)
python manage.py seed_realistic --export donnees # exporte aussi PDF, banques Excel, comptes, certificats
```
4 branches (Informatique, Sciences, Gestion, Langues et communication), 8 domaines, 20 cours publiés avec PDF et résumé, 2 brouillons, 60 quiz (239 questions), 2 administrateurs (Mehdi Kaci, Sophie Roux), 20 apprenants, environ 210 tentatives et 13 certifications obtenues selon les règles de la plateforme. Mot de passe de tous les comptes : `Savoir2026!` (option `--password`). Détails, liste des fichiers et méthode de saisie manuelle : `backoffice/realistic/LISEZMOI.md`. `seed_demo` (jeu réduit de la maquette) reste disponible.

### 2.2 Mettre à jour une installation v1 existante
```bash
pip install -r requirements.txt
python manage.py migrate              # ajoute les colonnes et les 7 nouvelles tables
python manage.py index_courses        # compte les pages des PDF existants et les indexe pour l’assistant
python manage.py collectstatic --noinput   # en production
```
Les données v1 sont conservées. Les quiz existants restent publiés. Le compte de démonstration v1 « Sarah Roux » n’est pas renommé : supprimez-le ou désactivez-le si besoin (`seed_demo` crée « Sophie Roux »).

---

## 3. Configuration (`.env`)

Les réglages sont lus dans les variables d’environnement ou dans le fichier `.env` à la racine.

| Variable | Défaut | Rôle |
|----------|--------|------|
| `DEBUG` | `1` | `1` en développement, **`0` en production**. |
| `SECRET_KEY` | (clé de dev) | **Obligatoire si `DEBUG=0`.** Générer : `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `ALLOWED_HOSTS` · `CSRF_TRUSTED_ORIGINS` | `localhost,127.0.0.1` · vide | Domaines servis / origines HTTPS de confiance. |
| `SITE_URL` | `http://127.0.0.1:8000` | **Adresse publique** utilisée dans les e-mails (liens) et le QR code des certificats. |
| `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | `sqlite` | Base de données (section 4). |
| `MEDIA_ROOT` | `./media` | PDF des cours, vignettes de matières, photos de profil. |
| `TIME_ZONE` · `SITE_NAME` | `Africa/Douala` · `Savoir+` | Fuseau horaire, nom du site. |
| `DEFAULT_CERTIFICATION_THRESHOLD` | `70` | Seuil proposé quand aucun domaine n’existe (ensuite, le seuil commun se règle dans l’interface). |
| `CERTIFICATION_REQUIRE_ALL_COURSES` | `1` | Voir section 6. |
| `MAX_PDF_SIZE_MB` · `MAX_IMPORT_ROWS` | `25` · `2000` | Limites de dépôt. |
| `PASSWORD_MIN_LENGTH` | `6` | Longueur minimale des mots de passe. |
| `REMEMBER_ME_DAYS` | `30` | Durée de session avec « Se souvenir de moi » (sinon fermée avec le navigateur). |
| `USE_ONLINE_IMAGES` | `1` | `0` = ignorer les vignettes de matières indiquées par adresse en ligne (les fichiers déposés restent affichés). |
| `EMAIL_*`, `DEFAULT_FROM_EMAIL` | vide | Section 3.2. |
| `AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL`, `AI_BASE_URL`, `AI_MAX_TOKENS`, `AI_DAILY_QUOTA`, `AI_TIMEOUT` | `local` | Section 7. |
| `SECURE_SSL_REDIRECT` · `BEHIND_PROXY` | `0` | HTTPS en production. |

### 3.1 Langue
Le français est la langue par défaut. Chaque utilisateur choisit sa langue avec le sélecteur de la barre supérieure ou dans *Mon profil → Paramètres du compte* ; elle est mémorisée dans son compte et réappliquée à chaque connexion (e-mails et certificat PDF compris).

### 3.2 E-mails (mot de passe oublié, invitations, notifications) — gratuit
Sans `EMAIL_HOST`, les e-mails sont **affichés dans la console** du serveur (pratique en développement). Pour un envoi réel, il suffit d’un compte SMTP gratuit :

- **Brevo** (300 e-mails/jour gratuits) : créer un compte, *SMTP & API → SMTP*, puis
  `EMAIL_HOST=smtp-relay.brevo.com`, `EMAIL_PORT=587`, `EMAIL_HOST_USER=<identifiant SMTP>`, `EMAIL_HOST_PASSWORD=<clé SMTP>`, `DEFAULT_FROM_EMAIL=Savoir+ <adresse validée chez Brevo>`.
- **Gmail** (petits volumes) : activer la validation en deux étapes, créer un *mot de passe d’application*, puis
  `EMAIL_HOST=smtp.gmail.com`, `EMAIL_PORT=587`, `EMAIL_HOST_USER=<adresse gmail>`, `EMAIL_HOST_PASSWORD=<mot de passe d’application>`.

Test : `python manage.py sendtestemail votre@adresse.fr`. Une panne SMTP ne bloque jamais l’application (l’échec est journalisé). Sans serveur configuré, l’invitation d’un utilisateur affiche le **lien d’activation** à l’administrateur pour qu’il le transmette lui-même.

---

## 4. Base de données

### 4.1 Les 20 tables
v1 (13) : `branch`, `domain`, `subject`, `course`, `user`, `quiz`, `question`, `choice`, `question_import`, `quiz_attempt`, `attempt_answer`, `progress`, `certification`.
v2 (7) : `course_reading` (pages lues, « % lu »), `course_review` (notes et avis), `notification`, `activity_log`, `conversation`, `message` (assistant), `course_chunk` (texte des PDF indexé pour l’assistant).

Colonnes ajoutées : `user` (niveau d’études, filière, photo, langue, date d’acceptation des conditions, date de désactivation, date d’invitation, 4 préférences de notifications) ; `subject` (`image`, `image_url`) ; `course` (`page_count`, statut `archived`) ; `quiz` (`status`, `shuffle`, `time_limit`) ; `question_import` (`difficulty`, `report`) ; `quiz_attempt` (`mode`, `source_attempt_id`, `question_order`, `shuffle_seed`, `deadline`) ; `progress` (`review_step`, `next_review_at`).

Rappels : la table s’appelle `user` (écrire `"user"` en PostgreSQL/SQLite, `` `user` `` en MySQL) ; tout le SQL est en minuscules.

### 4.2 Deux façons de créer la base
**A. Avec Django (recommandé)** : `python manage.py migrate`.

**B. Avec les scripts SQL** du dossier `database/` (`savoirplus_sqlite.sql`, `savoirplus_postgresql.sql`, `savoirplus_mysql.sql`), générés depuis les modèles par `python database/generate_sql.py`. Le script SQLite a été **testé** (chargé, comparé aux 20 tables Django : colonnes et nullabilité identiques, puis utilisé avec l’application) ; les scripts PostgreSQL et MySQL sont générés de la même façon mais **n’ont pas été exécutés** sur un vrai serveur. Après le script, branchez Django dessus :
```bash
python manage.py migrate accounts --fake
python manage.py migrate catalog --fake
python manage.py migrate learning --fake
python manage.py migrate activity --fake
python manage.py migrate assistant --fake
python manage.py migrate          # crée les tables techniques de Django (sessions, admin…)
python manage.py createsuperuser
```

**Mise à jour d’une base v1 créée par script SQL** : exécuter `database/savoirplus_upgrade_v2_<moteur>.sql`, puis
```bash
python manage.py migrate accounts 0001 --fake
python manage.py migrate catalog 0001 --fake
python manage.py migrate learning 0001 --fake
# puis les cinq commandes « --fake » et « migrate » ci-dessus
```
(Séquence testée sur SQLite.) Une base v1 créée par Django se met à jour simplement avec `python manage.py migrate`.

### 4.3 PostgreSQL / MySQL, sauvegardes
Inchangé par rapport à la v1 : installer `psycopg[binary]` ou `mysqlclient`, renseigner `DB_*`, `migrate`. Sauvegardez la base **et** le dossier `MEDIA_ROOT` (PDF, vignettes, photos).

---

## 5. Gérer la plateforme (guide administrateur)

Connexion par **`/gestion/connexion/`** (refuse les comptes apprenants ; chaque connexion administrateur est inscrite au journal). La connexion apprenant fonctionne aussi pour un administrateur.

### 5.1 Vue d’ensemble et journal
Indicateurs (apprenants et nouveaux du mois, cours et brouillons, matières, quiz), histogramme des quiz passés sur 7 semaines, brouillons à finaliser, dernières activités. Le **journal** complet (filtrable par type) trace publications, brouillons, archivages, suppressions, imports, inscriptions, modifications de comptes, invitations, quiz, catalogue, certifications et connexions administrateur.

### 5.2 Catalogue (branches → domaines → matières → cours)
Trois colonnes en cascade, puis le tableau des cours de la matière choisie. « Modifier » ouvre le formulaire ; un élément vide peut y être supprimé.
- **Seuil de certification commun** : le formulaire de domaine affiche le seuil ; le modifier l’applique à **tous** les domaines.
- **Vignette de matière** : déposer une image (JPG/PNG/WebP, 3 Mo) ou indiquer une adresse en ligne ; le fichier est prioritaire. Sans vignette, un dégradé portant le nom de la matière s’affiche.
- **Supprimer un cours** affiche un bandeau d’impact (quiz, questions, tentatives, apprenants concernés) et propose **Archiver** (le cours disparaît pour les apprenants, rien n’est effacé ; « Restaurer » le remet en brouillon) ou **Supprimer** définitivement.

### 5.3 Cours
Formulaire v2 : PDF par glisser-déposer, statut en boutons (Brouillon / Publié), panneau « Détails du cours » (créé par, mise à jour, quiz liés, lecteurs, tentatives) et rappel « Avant de publier ». À la **première publication**, les apprenants qui l’acceptent reçoivent une notification (et un e-mail). Le nombre de pages du PDF est calculé et son texte indexé automatiquement pour l’assistant.

### 5.4 Quiz et questions
- Réglages d’un quiz : **statut** (un brouillon est invisible pour les apprenants), **ordre aléatoire** des questions et des choix, **chronomètre** facultatif (en minutes ; à l’échéance les réponses sont soumises automatiquement).
- Éditeur de question : choix en grille, bouton radio pour l’unique bonne réponse, explication (facultative, conseillée), points, « Enregistrer et ajouter une autre ». Liste de contrôle qualité affichée à côté.

### 5.5 Import Excel
Même format qu’en v1 (`enonce`, `choix_1` … `choix_4`, `bonne_reponse`, `explication`, `points`). Nouveautés : dépôt par glisser-déposer, **rapport CSV des lignes rejetées** téléchargeable (aussi depuis l’historique), colonne « Importé par ». Un quiz créé par import démarre **en brouillon** : publiez-le depuis *Quiz et questions*.

### 5.6 Utilisateurs
Liste paginée (recherche, rôle, statut : actif / désactivé avec sa date / invitation en attente), colonne Activité (dernière connexion) et panneau de détail (inscription, cours tentés et ouverts, tentatives, score moyen, certifications, acceptation des conditions).
- **Inviter** : prénom, nom, e-mail, rôle → e-mail avec un lien d’activation valable 3 jours (la personne choisit son mot de passe et accepte les conditions). « Renvoyer l’invitation » si besoin.
- **Modifier le compte** : prénom et nom, e-mail, rôle, statut. Désactiver un compte conserve ses résultats. Vous ne pouvez pas modifier votre propre rôle ou statut.

### 5.7 Statistiques et exports
Taux de réussite, score moyen (et évolution sur 30 jours), apprenants actifs, certifications par domaine, courbe du score moyen sur 7 semaines, score moyen par niveau, suivi des apprenants, quiz les plus difficiles. **Exporter** : résultats des quiz et suivi des apprenants, en Excel ou CSV.

---

## 6. Règles métier (regroupées dans `learning/services.py`)

1. **Score** = somme des points des questions justes ; pourcentage = score ÷ total du quiz ; sans réponse = 0.
2. **Progression par cours** (`progress`) : meilleur pourcentage tous niveaux confondus, nombre de tentatives.
3. **Progression globale** (D1) = moyenne des meilleurs scores des cours tentés. **Cours validé** = meilleur score ≥ seuil.
4. **« % lu »** (D2) = pages du PDF restées affichées au moins une seconde dans le lecteur ÷ nombre de pages. **Terminé** = toutes les pages lues (le quiz n’est pas requis).
5. **Certification** : moyenne des meilleurs scores ≥ seuil **commun**, et (si `CERTIFICATION_REQUIRE_ALL_COURSES=1`) tous les cours publiés du domaine ayant un quiz publié ont été tentés. Jamais retirée. Code `SP-<3 lettres>-<année>-<4 chiffres>`, vérifiable par QR code.
6. **Révision des erreurs** (« Refaire uniquement mes erreurs ») : tentative d’entraînement sur les questions fausses ou sans réponse ; **non comptée** dans la progression ni la certification.
7. **Rappels de révision espacés** : après une tentative sur un cours non maîtrisé (< 100 %), rappels à J+1, 3, 7, 14 et 30, envoyés par `python manage.py send_reminders` (à planifier chaque jour, section 10).
8. **Notifications** : cloche pour tous les types ; e-mail pour nouveaux cours, certifications et rappels. Chaque utilisateur règle 4 interrupteurs dans son profil.

Après un changement de règle : `python manage.py recompute_progress` puis `python manage.py test`.

---

## 7. Assistant pédagogique

L’assistant répond **uniquement à partir des extraits** des PDF (cours et résumé) et des corrections de quiz : le texte des PDF est extrait à l’enregistrement du cours (`course_chunk`), les passages pertinents sont retrouvés par recherche plein texte (type BM25), puis transmis au modèle avec la question. Les réponses citent leurs sources ([1], [2]…) : un clic ouvre le cours **à la page citée**.

| `AI_PROVIDER` | Fonctionnement | Coût |
|---------------|----------------|------|
| `local` (défaut) | Aucun appel externe : l’assistant cite les passages pertinents tels quels. | Gratuit, fonctionne hors ligne. |
| `anthropic` | API Messages d’Anthropic. `AI_API_KEY` = clé de la console Anthropic ; `AI_MODEL` facultatif (défaut `claude-haiku-5-5`, modèle rapide et économique). | Payant à l’usage. |
| `openai` | API Chat Completions d’OpenAI (`AI_MODEL` défaut `gpt-4o-mini`) **ou de tout service compatible** via `AI_BASE_URL` : Mistral (`https://api.mistral.ai/v1`), Groq (`https://api.groq.com/openai/v1`), ou un modèle installé sur votre serveur avec Ollama (`http://localhost:11434/v1`, sans clé). | Selon le service. |

Garde-fous : quota de questions par apprenant et par jour (`AI_DAILY_QUOTA`, 0 = illimité), longueur maximale d’une question, filtre des tentatives de détournement des consignes (message bloqué et marqué), consignes système (rester dans le cours, refuser la triche et le hors-sujet), journalisation de chaque échange (moteur, jetons consommés) consultable dans `/admin/` → Conversations. Le nom et l’e-mail de l’apprenant ne sont jamais transmis.

Après l’import de nombreux PDF ou un changement de cours : `python manage.py index_courses`. Un PDF scanné (images sans texte) ne peut pas être exploité par l’assistant.

---

## 8. Traduction (français / anglais)

Les textes de l’interface sont écrits en français dans les gabarits (`{% translate %}`) et le code (`_()`). La traduction anglaise est dans `locale/en/LC_MESSAGES/django.po` (compilée dans `django.mo`, fournie).

Pour modifier une traduction : éditer `django.po`, puis compiler avec `python manage.py compilemessages` (nécessite GNU gettext : `apt install gettext` sous Linux ; sous Windows, installer « gettext for Windows »). Pour ajouter les nouveaux textes après une modification des gabarits : `python manage.py makemessages -l en`, compléter les `msgstr` vides, puis `compilemessages`.

Les contenus pédagogiques (titres de cours, PDF, questions) ne sont pas traduits : ils s’affichent dans la langue où ils ont été saisis.

---

## 9. Personnalisation

| Je veux changer… | Où |
|------------------|----|
| Couleurs, polices, arrondis, thème sombre | Variables `:root` et `[data-theme="dark"]` en tête de `static/css/savoirplus.css`. Polices Inter et Lora embarquées dans `static/fonts/` (aucun appel à Google Fonts). |
| Photo de l’accueil et de la connexion | `static/img/hero.jpg`, ou `SITE_IMAGES["hero"]` dans `config/settings.py` (chemin statique ou adresse https). |
| Vignettes des matières | Dans l’interface (*Catalogue → Modifier la matière*). |
| Textes légaux | `templates/pages/privacy.html`, `terms.html`, `help.html` (**modèles à compléter** : responsable du traitement, contact…). |
| Icône de l’application installée | `static/img/icon.svg`, `icon-192.png`, `icon-512.png`. |
| Certificat PDF | `learning/certificate.py` (couleurs de la charte, QR code). |
| Consignes de l’assistant | `assistant/services.py`, fonction `system_prompt`. |
| Intervalles des rappels | `REVIEW_INTERVALS` dans `learning/services.py`. |

**Application installable et hors ligne (PWA)** : le navigateur propose « Installer Savoir+ ». Sur la page d’un cours, « Disponible hors ligne » enregistre la page et ses PDF sur l’appareil ; ils restent consultables sans réseau. Les copies sont effacées à la déconnexion. Le service worker n’est actif qu’en **HTTPS** (ou sur `localhost`).

---

## 10. Déploiement en production

Checklist : `DEBUG=0`, `SECRET_KEY`, `ALLOWED_HOSTS`, HTTPS + `SECURE_SSL_REDIRECT=1`, `CSRF_TRUSTED_ORIGINS`, **`SITE_URL=https://votre-domaine`**, serveur SMTP (3.2), comptes de démonstration supprimés, `MEDIA_ROOT` hors du code et sauvegardé, `python manage.py check --deploy`.

Installation Gunicorn + Nginx : inchangée par rapport à la v1 (service systemd, `proxy_pass`, `client_max_body_size 30M;`). Les images déposées (`/media/subjects/`, `/media/avatars/`) sont servies par l’application ; vous pouvez les faire servir directement par Nginx (`location /media/subjects/ { alias <MEDIA_ROOT>/subjects/; }`, idem pour `avatars`). Les PDF ne sont **jamais** exposés publiquement.

**Rappels de révision** : planifier une exécution quotidienne.
- Linux (cron) : `0 8 * * * cd /home/savoir/app && .venv/bin/python manage.py send_reminders`
- Windows : Planificateur de tâches → `python manage.py send_reminders` chaque jour.
- Docker : le service `reminders` du `docker-compose.yml` s’en charge.

**Docker** : `cp .env.example .env` (renseigner `SECRET_KEY`, `DB_PASSWORD`, `ALLOWED_HOSTS`, `SITE_URL`, e-mail, assistant), puis `docker compose up -d --build` et `docker compose exec web python manage.py createsuperuser`. Les fichiers Docker **n’ont pas été exécutés** dans l’environnement de conception.

---

## 11. Maintenance

| Besoin | Commande |
|--------|----------|
| Tests automatisés (41 tests) | `python manage.py test` |
| Recréer le jeu de données réaliste | `python manage.py seed_realistic --reset` |
| Mise à jour du code | `pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput`, puis redémarrer |
| Recalculer progression et certifications | `python manage.py recompute_progress` |
| Envoyer les rappels de révision | `python manage.py send_reminders` |
| Indexer les PDF pour l’assistant (et compter les pages) | `python manage.py index_courses` |
| Tester l’envoi d’e-mails | `python manage.py sendtestemail adresse@exemple.fr` |
| Réinitialiser un mot de passe | `python manage.py changepassword adresse@exemple.fr` |
| Régénérer les scripts SQL après un changement de modèle | `python database/generate_sql.py` |

---

## 12. Dépannage

| Symptôme | Cause probable / solution |
|----------|---------------------------|
| Aucun e-mail reçu | `EMAIL_HOST` vide (e-mails dans la console) ou identifiants SMTP faux : `python manage.py sendtestemail`. Vérifier les courriers indésirables et l’adresse d’expéditeur validée chez le fournisseur. |
| Liens des e-mails ou QR code vers `127.0.0.1` | Renseigner `SITE_URL`. |
| L’assistant répond « injoignable » ou « refusé (code 401) » | Clé `AI_API_KEY` absente ou invalide, quota du fournisseur, pare-feu sortant. En attendant : `AI_PROVIDER=local`. |
| L’assistant ne trouve rien dans un cours | PDF scanné sans texte, ou cours non indexé : `python manage.py index_courses`. |
| « % lu » qui ne progresse pas | Le lecteur intégré nécessite JavaScript ; une page compte comme lue après une seconde d’affichage. |
| Bouton « Disponible hors ligne » absent | Site servi en HTTP sur un autre hôte que `localhost` : le service worker exige HTTPS. |
| Texte resté en français en anglais | Traduction manquante : voir section 8. |
| `ImproperlyConfigured: SECRET_KEY`, `DisallowedHost`, CSRF, CSS absent, 413 | Voir v1 : `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` + `BEHIND_PROXY=1`, `collectstatic`, `client_max_body_size`. |

---

## 13. Limites connues

- Pas de découpage des cours en notions (D4) : le lecteur affiche le PDF ; « % lu » se mesure par page.
- L’assistant « réel » dépend d’un service externe payant (sauf Ollama sur votre propre serveur) ; le mode `local` cite les passages sans reformuler.
- Les notifications de nouveau cours sont envoyées pendant l’enregistrement du cours : avec plusieurs centaines d’apprenants et un SMTP lent, l’enregistrement peut prendre quelques secondes.
- Vérifié dans l’environnement de conception : migrations, 41 tests, rendu de tous les écrans (desktop, mobile, clair/sombre, FR/EN) dans Chrome, mode `DEBUG=0`, script SQLite et mise à jour v1 → v2. Non vérifiés : PostgreSQL/MySQL réels, Docker, Nginx, envoi SMTP réel, appel réel aux API de modèles de langage (le format des requêtes est testé avec une réponse simulée).
