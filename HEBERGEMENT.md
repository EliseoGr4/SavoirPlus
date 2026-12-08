# Guide d’hébergement gratuit — Savoir+ v2

## Principe important : un seul hébergement pour apprenant + administrateur
Dans **Savoir+**, l’espace apprenant (`/`, `/tableau-de-bord/`, `/cours/…`) et l’espace administrateur (`/gestion/`, `/admin/`) font partie **de la même application Django**.  
Il n’est donc pas nécessaire de déployer deux serveurs différents : un seul déploiement héberge les deux interfaces sur la même adresse (par exemple `https://votre-app.onrender.com/` pour les apprenants et `https://votre-app.onrender.com/gestion/connexion/` pour les administrateurs).

---

## Comparatif des options gratuites

| Option | Apprenant + Admin | Base de données gratuite | Fichiers PDF (`media/`) | Limites du plan gratuit |
|---|---|---|---|---|
| **1. PythonAnywhere (Beginner)** | Oui (WSGI natif, pas de mise en veille) | SQLite ou MySQL inclus gratuitement | **Persistants sur disque** | Accès Internet sortant restreint (utiliser `AI_PROVIDER=local`) ; renouvellement manuel tous les 3 mois |
| **2. Render + Neon (ou Supabase)** | Oui (Web Service gratuit via GitHub) | **PostgreSQL gratuit persistant** sur Neon ou Supabase | **Éphémères** sur Render Free (perdus au redémarrage) | Mise en veille après ~15 min d’inactivité (30–50 s au réveil) ; utiliser `seed_realistic` ou un stockage externe pour les PDF |
| **3. Koyeb + Neon (ou Supabase)** | Oui (conteneur / buildpack gratuit) | **PostgreSQL gratuit persistant** sur Neon ou Supabase | **Éphémères** (même remarque) | Limites CPU/RAM du tier gratuit ; stockage externe requis pour des PDF déposés durablement |

---

## Option 1 — PythonAnywhere (le plus simple avec PDF persistants)

1. Créez un compte gratuit (*Beginner*) sur **pythonanywhere.com**.
2. Ouvrez une console *Bash* et clonez votre dépôt GitHub :
   ```bash
   git clone https://github.com/EliseoGr4/Savoir-.git savoirplus
   cd savoirplus
   python3.12 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
3. Créez le fichier `.env` :
   ```ini
   DEBUG=0
   SECRET_KEY=<générez-une-clé-longue-aléatoire>
   ALLOWED_HOSTS=<votre-identifiant>.pythonanywhere.com
   CSRF_TRUSTED_ORIGINS=https://<votre-identifiant>.pythonanywhere.com
   SITE_URL=https://<votre-identifiant>.pythonanywhere.com
   DB_ENGINE=sqlite
   AI_PROVIDER=local
   SECURE_SSL_REDIRECT=1
   BEHIND_PROXY=1
   ```
   *(Ou configurez `DB_ENGINE=mysql` avec la base MySQL gratuite fournie dans l’onglet **Databases** de PythonAnywhere.)*
4. Initialisez la base et les fichiers statiques :
   ```bash
   python manage.py migrate
   python manage.py seed_realistic
   python manage.py collectstatic --noinput
   ```
   *(En production réelle, supprimez ou changez les mots de passe des comptes de démonstration.)*
5. Dans l’onglet **Web** → *Add a new web app* → *Manual configuration (Python 3.12)* :
   - **Source code** : `/home/<votre-identifiant>/savoirplus`
   - **Virtualenv** : `/home/<votre-identifiant>/savoirplus/.venv`
   - **WSGI configuration file** :
     ```python
     import os, sys
     path = "/home/<votre-identifiant>/savoirplus"
     if path not in sys.path:
         sys.path.insert(0, path)
     os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"
     from django.core.wsgi import get_wsgi_application
     application = get_wsgi_application()
     ```
   - **Static files** : URL `/static/` → `/home/<votre-identifiant>/savoirplus/staticfiles`
   - Cliquez sur **Reload**.

---

## Option 2 — Render (Django) + Neon ou Supabase (PostgreSQL gratuit)

1. **Base de données gratuite** :
   - Créez un projet gratuit sur **neon.tech** (ou **supabase.com**).
   - Copiez l’URI de connexion PostgreSQL (`postgresql://utilisateur:motdepasse@hote/base?sslmode=require`).
2. **Service web gratuit sur Render** :
   - Créez un compte sur **render.com** → *New* → *Web Service* → connectez le dépôt GitHub `EliseoGr4/Savoir-`.
   - **Build Command** :
     ```bash
     pip install -r requirements.txt && python manage.py collectstatic --noinput
     ```
   - **Start Command** :
     ```bash
     python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 2 --timeout 60
     ```
   - **Variables d’environnement** (*Environment*) :
     - `DEBUG=0`
     - `SECRET_KEY=<clé-aléatoire-50-caractères>`
     - `DATABASE_URL=<votre-uri-postgresql-neon-ou-supabase>`
     - `AI_PROVIDER=local`
     - `SECURE_SSL_REDIRECT=1`
     - `BEHIND_PROXY=1`
     *(Note : `RENDER_EXTERNAL_HOSTNAME` est détecté automatiquement dans `config/settings.py` pour `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` et `SITE_URL`.)*
3. Une fois le déploiement démarré, créez un administrateur (via *Shell* ou en exécutant `python manage.py createsuperuser` en local pointant vers `DATABASE_URL`) :
   ```bash
   python manage.py seed_realistic
   # ou pour une base vierge :
   python manage.py createsuperuser
   ```

> **Important pour les PDF sur Render/Koyeb Free** : le disque local des plans gratuits est réinitialisé à chaque redéploiement. Les cours de démonstration (`seed_realistic`) peuvent être régénérés, mais pour conserver durablement de nouveaux PDF déposés en production, il faudra soit héberger sur PythonAnywhere, soit brancher un stockage objet (ex. Cloudflare R2 / S3).

---

## Services complémentaires gratuits
- **E-mails transactionnels** : **Brevo** (300 e-mails/jour gratuits) via `EMAIL_HOST`, `EMAIL_PORT=587`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` dans `.env`.
- **Assistant pédagogique** : le mode `AI_PROVIDER=local` est intégré et gratuit sans aucune clé API.
