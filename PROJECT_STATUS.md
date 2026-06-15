---
# COFINANCE CI — Project Status

## Phase actuelle : 2 — credits + repayments
## Dernière mise à jour : 14/06/2026

## Phases complétées
- [x] Phase 0 — Init
- [x] Phase 1 — accounts
- [x] Phase 2 — credits + repayments

## Ce qui est fait (détail)
### Phase 0 — Init
- Structure complète du projet Django créée (config, apps, templates, static, fixtures)
- requirements.txt, .gitignore, README.md

### Phase 1 — accounts
- Modèle User custom (AbstractUser + rôles CLIENT/AGENT/ADMIN)
- Serializers : Register, Login, UserProfile, UserList
- Views : RegisterView, LoginView, ProfileView, UserListView (admin)
- Permissions : IsAdmin, IsAgent, IsClient, IsAdminOrAgent
- Endpoints : `/api/auth/*`, `/api/users/*`
- Documentation drf-spectacular sur tous les endpoints

### Phase 2 — credits + repayments
- **Modèles credits** (`apps/credits/models.py`) :
  - LoanApplication (client, agent, amount, purpose, status, eligibility_score, documents)
  - RepaymentSchedule (loan, installment_number, due_date, amount_due, is_paid)
- **Services credits** (`apps/credits/services.py`) :
  - `calculate_eligibility_score()` — score sur 100 basé sur montant et historique
  - `generate_repayment_schedule()` — génération des échéances
- **Vues credits** :
  - LoanApplicationCreateView (client soumet)
  - MyLoanListView (client voit ses demandes)
  - LoanApplicationDetailView (client suit son dossier)
  - LoanApplicationUpdateStatusView (agent change statut)
  - LoanListAdminView (admin voit tout)
- **Endpoints credits** : `/api/credits/apply/`, `/api/credits/my-loans/`, `/api/credits/{id}/`, `/api/credits/{id}/update-status/`, `/api/credits/`

- **Modèle repayments** (`apps/repayments/models.py`) :
  - Payment (schedule, amount_paid, recorded_by, payment_method, penalty)
- **Services repayments** (`apps/repayments/services.py`) :
  - `calculate_penalty()` — 2% du montant dû par jour de retard
  - `get_recovery_rate()` — taux de recouvrement
- **Vues repayments** :
  - RecordPaymentView (agent enregistre, marque échéance payée)
  - ClientPaymentHistoryView (client consulte)
  - RepaymentScheduleView (client voit son échéancier)
- **Endpoints repayments** : `/api/repayments/pay/`, `/api/repayments/history/`, `/api/repayments/schedule/`

- **Notifications** (`apps/notifications/models.py`) :
  - Notification (recipient, message, is_read, created_at)

- **Tâches Celery** (`apps/repayments/tasks.py`) :
  - `send_due_date_alert()` — J-3 avant échéance
  - `send_overdue_alert()` — J+1 après échéance + pénalité

- **Configuration Celery** :
  - `config/celery.py` — app Celery avec autodiscover
  - `config/__init__.py` — import celery_app
  - Settings : broker Redis, timezone Africa/Abidjan

## Bloquants / points d'attention
- Aucun

## Prochaine étape
- Phase 3 — Application `insurance` : modèles et endpoints d'assurance
