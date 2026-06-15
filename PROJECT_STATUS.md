---
# COFINANCE CI — Project Status

## Phase actuelle : 3 — insurance + notifications
## Dernière mise à jour : 14/06/2026

## Phases complétées
- [x] Phase 0 — Init
- [x] Phase 1 — accounts
- [x] Phase 2 — credits + repayments
- [x] Phase 3 — insurance + notifications

## Ce qui est fait (détail)
### Phase 0 — Init
- Structure complète du projet Django créée (config, apps, templates, static, fixtures)
- requirements.txt, .gitignore, README.md

### Phase 1 — accounts
- Modèle User custom (AbstractUser + rôles CLIENT/AGENT/ADMIN)
- Authentification JWT, permissions, profils
- Endpoints : `/api/auth/*`, `/api/users/*`

### Phase 2 — credits + repayments
- LoanApplication, RepaymentSchedule, Payment
- Workflow de crédit (soumission → analyse → approbation → décaissement)
- Calcul de score d'éligibilité et pénalités
- Échéancier de remboursement
- Tâches Celery : alertes J-3 et J+1
- Endpoints : `/api/credits/*`, `/api/repayments/*`

### Phase 3 — insurance + notifications
- **Modèles insurance** (`apps/insurance/models.py`) :
  - InsuranceProduct (name, description, premium, coverage_type, duration_days)
  - Subscription (client, product, start_date, end_date, is_active)
- **Services insurance** (`apps/insurance/services.py`) :
  - `check_expiring_subscriptions()` — tâche Celery J-15 avant fin → Notification
- **Vues insurance** : InsuranceProductListView, SubscribeView, MySubscriptionsView
- **Endpoints insurance** : `/api/insurance/products/`, `/api/insurance/subscribe/`, `/api/insurance/my-subscriptions/`

- **Modèle Notification enrichi** (`apps/notifications/models.py`) :
  - Nouveaux champs : title, notif_type (CREDIT_STATUS, PAYMENT, INSURANCE, CHAT), related_object_id
- **Signaux** (`apps/notifications/signals.py`) :
  - `post_save` LoanApplication → notif changement de statut
  - `post_save` Payment → notif confirmation de paiement
  - `post_save` Subscription → notif confirmation de souscription
- **Vues notifications** : NotificationListView, MarkAsReadView, MarkAllAsReadView
- **Endpoints notifications** : `/api/notifications/`, `/api/notifications/{id}/read/`, `/api/notifications/read-all/`

- **Configuration** : AppConfig avec `ready()` pour charger les signaux

## Bloquants / points d'attention
- Aucun

## Prochaine étape
- Phase 4 — Application `chat` : WebSocket, messagerie temps réel
