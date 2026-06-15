# COFINANCE CI — Plateforme de Microfinance

Plateforme de microcrédit et finance solidaire en Côte d'Ivoire avec messagerie temps réel, assurance et tableau de bord.

## Technologies

- **Backend** : Django 5+, Django REST Framework, Channels (WebSocket)
- **Auth** : JWT (SimpleJWT)
- **Base de données** : PostgreSQL (prod) / SQLite (dev)
- **Cache / Queue** : Redis, Celery
- **Documentation API** : drf-spectacular (Swagger)

## Prérequis

- Python 3.10+
- Redis (pour Channels et Celery)
- PostgreSQL (optionnel, SQLite par défaut en dev)

## Installation

```bash
# Cloner le projet
git clone <url>
cd cofinance_ci

# Créer l'environnement virtuel
python -m venv venv
# Activer :
# Linux/Mac : source venv/bin/activate
# Windows   : venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Appliquer les migrations
python manage.py migrate

# Créer les données de démo
python manage.py seed_db

# Lancer le serveur (development)
python manage.py runserver
```

## Lancement du serveur ASGI (pour le chat temps réel)

```bash
# Lancer avec Daphne (recommandé)
daphne -p 8000 config.asgi:application

# Démarrer Celery pour les tâches planifiées
celery -A config worker -l info

# Redis doit être en cours d'exécution sur localhost:6379
```

## Endpoints API principaux

| Catégorie | Méthode | Endpoint | Description |
|-----------|---------|----------|-------------|
| **Auth** | POST | `/api/auth/register/` | Inscription |
| | POST | `/api/auth/login/` | Connexion (retourne JWT) |
| | POST | `/api/auth/refresh/` | Rafraîchir JWT |
| | GET/PUT | `/api/auth/profile/` | Profil utilisateur |
| | GET | `/api/users/` | Liste des utilisateurs (admin) |
| **Crédits** | POST | `/api/credits/apply/` | Soumettre une demande |
| | GET | `/api/credits/my-loans/` | Mes demandes |
| | GET | `/api/credits/{id}/` | Détail d'une demande |
| | PATCH | `/api/credits/{id}/update-status/` | Changer statut (agent) |
| | GET | `/api/credits/` | Toutes les demandes (admin) |
| **Remboursements** | POST | `/api/repayments/pay/` | Enregistrer paiement |
| | GET | `/api/repayments/history/` | Mon historique |
| | GET | `/api/repayments/schedule/` | Mon échéancier |
| **Assurance** | GET | `/api/insurance/products/` | Catalogue produits |
| | POST | `/api/insurance/subscribe/` | Souscrire |
| | GET | `/api/insurance/my-subscriptions/` | Mes souscriptions |
| **Chat** | GET/POST | `/api/chat/conversations/` | Conversations |
| | GET | `/api/chat/conversations/{id}/` | Détail + messages |
| | PATCH | `/api/chat/conversations/{id}/assign/` | Assigner agent |
| | PATCH | `/api/chat/conversations/{id}/close/` | Fermer conversation |
| **Notifications** | GET | `/api/notifications/` | Mes notifications |
| | PATCH | `/api/notifications/{id}/read/` | Marquer comme lue |
| | PATCH | `/api/notifications/read-all/` | Tout marquer comme lu |
| **Dashboard** | GET | `/api/dashboard/stats/` | Statistiques (admin) |

## Documentation API (Swagger)

```bash
# Interface Swagger
http://localhost:8000/api/docs/

# Schema OpenAPI brut
http://localhost:8000/api/schema/
```

## Démo du chat en temps réel

1. Lancez le serveur ASGI : `daphne -p 8000 config.asgi:application`
2. Ouvrez http://localhost:8000/chat/ dans **deux onglets** navigateur
3. Connectez un onglet en tant que **client** et l'autre en tant qu'**agent**
4. Créez une conversation depuis le compte client
5. Les messages apparaissent en temps réel dans les deux onglets

> **Important** : Le WebSocket nécessite un token JWT valide. Connectez-vous via l'interface de démo pour obtenir automatiquement le token.

## Comptes de démo

Après avoir exécuté `python manage.py seed_db` :

| Rôle | Identifiant | Mot de passe |
|------|-------------|--------------|
| Admin | `admin` | `admin1234` |
| Agent 1 | `agent1` | `demo1234` |
| Agent 2 | `agent2` | `demo1234` |
| Agent 3 | `agent3` | `demo1234` |
| Client 1 | `client1` | `demo1234` |
| ... | `client2..10` | `demo1234` |

## Fixtures

```bash
# Charger les produits d'assurance
python manage.py loaddata fixtures/insurance_products.json
```

## Structure du projet

```
cofinance_ci/
├── config/                # Configuration Django
│   ├── settings/          # Settings (base, dev, prod)
│   ├── urls.py            # URLs racine
│   ├── asgi.py            # ASGI (Channels + WebSocket)
│   ├── wsgi.py            # WSGI
│   ├── celery.py          # Celery worker
│   └── __init__.py        # Celery import
├── apps/                  # Applications métier
│   ├── accounts/          # Auth (User custom, JWT, permissions)
│   ├── credits/           # Gestion des crédits (LoanApplication, RepaymentSchedule)
│   ├── repayments/        # Remboursements (Payment, pénalités, Celery)
│   ├── insurance/         # Assurance (InsuranceProduct, Subscription)
│   ├── notifications/     # Notifications (signaux, push)
│   ├── chat/              # Messagerie temps réel (WebSocket, REST)
│   └── dashboard/         # Tableau de bord (KPI, stats)
├── templates/             # Templates Django
│   └── chat/              # Interface démo chat
├── static/                # Fichiers statiques
├── fixtures/              # Données de démonstration
├── requirements.txt
└── manage.py
```

## License

Projet interne COFINANCE CI.
