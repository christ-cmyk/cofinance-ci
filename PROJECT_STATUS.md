---
# COFINANCE CI — Project Status

## Phase actuelle : 4 — chat (Support client temps réel)
## Dernière mise à jour : 14/06/2026

## Phases complétées
- [x] Phase 0 — Init
- [x] Phase 1 — accounts
- [x] Phase 2 — credits + repayments
- [x] Phase 3 — insurance + notifications
- [x] Phase 4 — chat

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
- InsuranceProduct, Subscription avec tâche Celery J-15
- Notification enrichie (title, notif_type, related_object_id)
- Signaux : LoanApplication, Payment, Subscription → Notification
- Endpoints : `/api/insurance/*`, `/api/notifications/*`

### Phase 4 — chat
- **Modèles** (`apps/chat/models.py`) :
  - Conversation (client, agent, status OPEN/ASSIGNED/CLOSED, timestamps)
  - Message (conversation, sender, content, sent_at, is_read)
- **WebSocket Consumer** (`apps/chat/consumers.py`) :
  - `ChatConsumer(AsyncJsonWebsocketConsumer)` — connexion, déconnexion, messages, typing indicator
  - Vérification d'accès par rôle (client/agent/admin)
  - Sauvegarde persistante des messages via `database_sync_to_async`
- **Middleware JWT WebSocket** (`apps/chat/middleware.py`) :
  - `JWTAuthMiddleware` — extrait token JWT du query string `?token=...`
  - `JWTAuthMiddlewareStack` — compose avec `AuthMiddlewareStack` de Channels
- **REST views** (`apps/chat/views.py`) :
  - ConversationCreateView (client crée)
  - ConversationListView (client voit ses convs, agent/admin voit toutes)
  - ConversationDetailView (historique des messages)
  - AssignAgentView (admin assigne un agent)
  - CloseConversationView (agent/admin ferme)
- **Endpoints REST** :
  - `GET/POST /api/chat/conversations/`
  - `POST /api/chat/conversations/create/`
  - `GET /api/chat/conversations/{id}/`
  - `PATCH /api/chat/conversations/{id}/assign/`
  - `PATCH /api/chat/conversations/{id}/close/`
- **WebSocket** : `ws://host/ws/chat/{conversation_id}/?token={jwt}`
- **Interface démo** (`templates/chat/room.html`) : `/chat/`
  - Design pro (bleu #1A56DB), login JWT
  - Liste des conversations, messagerie temps réel
  - Indicateur "écrit...", statuts des conversations

## Bloquants / points d'attention
- Aucun

## Prochaine étape
- Phase 5 — Application `dashboard` : tableaux de bord, statistiques, agrégation
