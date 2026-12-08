# Guide de lancement — Savoir+ v2

Ce document décrit **toutes les étapes** pour installer, configurer et lancer l’application **Savoir+ v2** en local (Windows PowerShell ou Linux/macOS) ainsi qu’avec Docker.

---

## 1. Prérequis

- **Python 3.10 ou supérieur** (Python 3.12 recommandé) avec `pip` et `venv`
- **Git** (pour cloner le dépôt)
- *(Optionnel)* **Docker** et **Docker Compose** pour un lancement conteneurisé avec PostgreSQL

---

## 2. Lancement pas à pas en local (Windows PowerShell)

### Étape 1 — Cloner le dépôt et entrer dans le dossier
```powershell
git clone https://github.com/EliseoGr4/Savoir-.git
cd Savoir-
```
*(Si vous êtes déjà dans le dossier du projet `savoirplus_maj`, placez-vous simplement à sa racine où se trouve `manage.py`.)*

### Étape 2 — Créer et activer l’environnement virtuel (`.venv`)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```
> **Remarque PowerShell** : si l’exécution de scripts est bloquée, vous pouvez soit exécuter `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, soit utiliser directement `.venv\Scripts\python.exe` sans activer le script (voir Étape 8).

### Étape 3 — Installer les dépendances Django
```powershell
pip install -r requirements.txt
```
Cela installe notamment `Django`, `openpyxl`, `reportlab`, `whitenoise`, `gunicorn`, `Pillow` et `pypdf`.

### Étape 4 — Créer le fichier de configuration `.env`
Copiez le modèle fourni vers `.env` :
```powershell
copy .env.example .env
```
Par défaut, `.env.example` est prêt pour le développement local (`DEBUG=1`, base SQLite `db.sqlite3`, assistant en mode `local`, e-mails affichés dans la console).  
Les principaux réglages disponibles dans `.env` sont :
- `DEBUG` (`1` en local, `0` en production)
- `SECRET_KEY` (obligatoire si `DEBUG=0`)
- `ALLOWED_HOSTS` (`localhost,127.0.0.1` par défaut)
- `SITE_URL` (`http://127.0.0.1:8000` par défaut, utilisé dans les liens d’e-mails et QR codes)
- **Base de données** : `DATABASE_URL` (PostgreSQL Neon/Supabase/Render, MySQL ou SQLite) ou `DB_ENGINE` (`sqlite`, `postgresql`, `mysql`)
- **Sécurité connexion** : `LOGIN_MAX_ATTEMPTS` (`5` tentatives par défaut) et `LOGIN_LOCKOUT_SECONDS` (`900` secondes)
- `AI_PROVIDER` (`local` par défaut, ou `anthropic` / `openai`)
- `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` (laisser vide en local pour afficher les e-mails dans la console)

### Étape 5 — Initialiser la base de données (migrations)
```powershell
python manage.py migrate
```

### Étape 6 — Charger les données de démonstration
Deux commandes sont disponibles selon vos besoins :

- **Option A — Jeu de données réaliste complet (recommandé)** :  
  4 branches, 8 domaines, 15 matières, 22 cours avec PDF et résumés, 60 quiz (239 questions), 22 comptes et 13 certifications :
  ```powershell
  python manage.py seed_realistic
  ```
  *(Si la base contient déjà un catalogue, ajoutez `--reset` : `python manage.py seed_realistic --reset`.)*

- **Option B — Jeu de démonstration minimal (maquette)** :
  ```powershell
  python manage.py seed_demo
  ```

*(Facultatif)* Si vous ajoutez des PDF manuellement ou mettez à jour une base existante, indexez les cours pour l’assistant pédagogique :
```powershell
python manage.py index_courses
```

### Étape 7 — Vérifier le projet (recommandé)
```powershell
python manage.py check
python manage.py migrate --check
```

### Étape 8 — Lancer le serveur Django
```powershell
python manage.py runserver
```
*(Ou sans activation préalable du `.venv` : `.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000`)*

Pour choisir un autre port (exemple `8001`) :
```powershell
python manage.py runserver 127.0.0.1:8001
```

---

## 3. Lancement pas à pas sur Linux / macOS

```bash
git clone https://github.com/EliseoGr4/Savoir-.git
cd Savoir-
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_realistic
python manage.py check
python manage.py runserver
```

---

## 4. Accéder à l’application dans le navigateur

Une fois le serveur démarré sur le port `8000` :

| Espace | URL locale |
|--------|------------|
| Accueil public | http://127.0.0.1:8000/ |
| Catalogue public | http://127.0.0.1:8000/formations/ |
| Connexion apprenant | http://127.0.0.1:8000/connexion/ |
| Inscription | http://127.0.0.1:8000/inscription/ |
| **Connexion administrateur (back-office)** | http://127.0.0.1:8000/gestion/connexion/ |
| **Tableau de bord administrateur** | http://127.0.0.1:8000/gestion/ |
| Administration technique Django | http://127.0.0.1:8000/admin/ |

### Comptes créés par défaut (mot de passe : `Savoir2026!`)
- **Administrateurs** : `mehdi.kaci@exemple.fr` ou `s.roux@exemple.fr`
- **Apprenants** : `amina.benali@exemple.fr`, `brice.mballa@exemple.fr`, `nadine.t@exemple.fr`

> **Astuce multi-instances** : si vous exécutez deux serveurs locaux en parallèle sur `8000` et `8001`, utilisez `http://127.0.0.1:8000/` pour l’un et `http://localhost:8001/` pour l’autre afin d’éviter tout conflit de cookie CSRF entre ports sur le même nom d’hôte.

---

## 5. Lancement avec Docker (PostgreSQL + Gunicorn)

1. Préparez `.env` à partir de `.env.example` et renseignez obligatoirement `SECRET_KEY` et `DB_PASSWORD` (voir `docker-compose.yml`).
2. Démarrez les services (`db`, `web` et `reminders`) :
   ```bash
   docker compose up -d --build
   ```
3. Créez un administrateur (ou chargez le jeu de données) :
   ```bash
   docker compose exec web python manage.py createsuperuser
   # ou :
   docker compose exec web python manage.py seed_realistic
   ```
L’application est alors accessible sur http://localhost:8000/.

---

## 6. Hébergement gratuit en ligne

L’espace utilisateur et l’espace administrateur fonctionnent ensemble dans la même application Django et peuvent être hébergés gratuitement (avec **PythonAnywhere** ou **Render/Koyeb + PostgreSQL Neon/Supabase**). Voir le guide complet **[HEBERGEMENT.md](./HEBERGEMENT.md)**.

---

## 7. Commandes utiles au quotidien

| Action | Commande |
|--------|----------|
| Lancer les tests automatisés | `python manage.py test` |
| Réinitialiser le jeu de données réaliste | `python manage.py seed_realistic --reset` |
| Indexer les PDF des cours pour l’assistant | `python manage.py index_courses` |
| Recalculer progressions et certifications | `python manage.py recompute_progress` |
| Envoyer les rappels de révision espacés | `python manage.py send_reminders` |
| Collecter les fichiers statiques (production) | `python manage.py collectstatic --noinput` |
| Tester l’envoi d’e-mails | `python manage.py sendtestemail votre@adresse.fr` |
