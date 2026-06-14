# COFINANCE CI

Plateforme de microcrédit et finance solidaire en Côte d'Ivoire.

## Technologies

- Django 5+
- Django REST Framework
- Channels (WebSocket)
- Celery / Redis
- PostgreSQL (prod) / SQLite (dev)

## Installation

```bash
python -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate sur Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Structure

```
cofinance_ci/
├── config/        # Configuration Django (settings, urls, asgi, wsgi)
├── apps/          # Applications métier
│   ├── accounts/  # Authentification, utilisateurs
│   ├── credits/   # Gestion des crédits
│   ├── repayments/# Remboursements
│   ├── insurance/ # Assurance
│   ├── notifications/ # Notifications
│   ├── chat/      # Messagerie temps réel
│   └── dashboard/ # Tableau de bord
├── templates/     # Templates Django
├── static/        # Fichiers statiques
└── fixtures/      # Données de démonstration
```
