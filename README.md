# Grâce Divine Multiservices

Application web React/Vite avec API Django REST Framework et base de données SQLite en développement ou PostgreSQL/Supabase via `DATABASE_URL`.

## Structure

- `frontend/` : application React, boutique, panier, blog, contact et authentification.
- `backend/` : API Django, modèles, permissions, commandes et administration.
- `backend/core/` : configuration et routes principales.

## Configuration locale

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 0.0.0.0:8000
```

Sous Windows, active l'environnement avec `.venv\\Scripts\\activate`.

Par défaut, Django utilise SQLite. Pour PostgreSQL/Supabase, renseigner une URL de connexion complète dans `DATABASE_URL`. En production, générer une vraie `SECRET_KEY`, définir `DEBUG=False`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` et configurer le stockage persistant des médias.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Vite démarre normalement sur `http://localhost:5173`. En développement, l'API est appelée sur `http://localhost:8000`. En production, définir `VITE_API_URL` si l'API est hébergée sur une origine différente ; sinon laisser la variable vide pour utiliser la même origine.

## API

| Méthode | Route | Accès | Rôle |
|---|---|---|---|
| GET | `/api/health/` | Public | État de l'API et de la base |
| POST | `/api/auth/register/` | Public, limité | Inscription client |
| POST | `/api/auth/login/` | Public, limité | Obtention JWT |
| POST | `/api/auth/refresh/` | Public | Renouvellement JWT |
| GET | `/api/auth/profile/` | JWT | Profil courant |
| GET | `/api/services/categories/` | Public | Catégories |
| POST/PUT/PATCH/DELETE | `/api/services/categories/` | Personnel Django | Gestion des catégories |
| GET | `/api/services/list/` | Public | Produits et services |
| POST/PUT/PATCH/DELETE | `/api/services/list/` | Personnel Django | Gestion du catalogue |
| GET | `/api/content/slides/` | Public | Slides actifs |
| GET | `/api/content/articles/` | Public | Articles publiés |
| GET | `/api/content/articles/{slug}/` | Public | Article publié |
| GET | `/api/content/push-config/` | Public | Clé publique VAPID |
| POST | `/api/content/push-subscriptions/` | Public, limité | Enregistrer un abonnement push |
| GET/POST | `/api/orders/` | JWT | Lire ses commandes / créer une commande |
| GET | `/api/orders/{id}/` | JWT propriétaire | Lire une commande |
| POST | `/api/contact/send/` | Public, limité | Envoyer un message |

Les prix des commandes sont recalculés par le backend à partir des produits en base. Le client ne choisit ni le total ni le statut. Les commandes sont initialement créées avec le statut `pending`; les changements de statut sont réservés au personnel dans l'administration Django.

Les opérations de paiement ne sont pas intégrées : une commande enregistrée n'est pas un paiement confirmé.

## Administration

L'administration Django est accessible à `/marcus/`. Les utilisateurs, catégories, produits, galeries, articles, slides, commandes et messages de contact sont gérés depuis cette interface.

Les rôles applicatifs (`client`, `seller`, `employee`, `admin`) ne remplacent pas les permissions Django `is_staff` et `is_superuser`. L'accès à l'administration et aux écritures d'API exige les permissions Django correspondantes.

## Notifications push

Configurer les deux variables `VAPID_PUBLIC_KEY` et `VAPID_PRIVATE_KEY` côté backend. La clé publique est fournie au navigateur par `/api/content/push-config/`. Sans ces clés, les notifications sont désactivées sans bloquer la publication des articles.

## Vérifications

```bash
cd backend
python manage.py check
python manage.py collectstatic --noinput
python manage.py makemigrations --check --dry-run
python manage.py test

cd ../frontend
npm test
npm run build
```

Le workflow GitHub Actions exécute ces contrôles sur les pull requests.
