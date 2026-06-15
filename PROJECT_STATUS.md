---
# COFINANCE CI — Project Status

## Phase actuelle : 1 — accounts (Authentification & Profils)
## Dernière mise à jour : 14/06/2026

## Phases complétées
- [x] Phase 0 — Init
- [x] Phase 1 — accounts

## Ce qui est fait (détail)
### Phase 0 — Init
- Structure complète du projet Django créée :
  - `config/` : settings (base, dev, prod), urls, wsgi, asgi (Channels)
  - `apps/` : 7 applications métier (accounts, credits, repayments, insurance, notifications, chat, dashboard)
  - `templates/`, `static/`, `fixtures/`
- `requirements.txt` avec toutes les dépendances
- `.gitignore` configuré
- Dépôt Git initialisé

### Phase 1 — accounts
- **Modèle User custom** (`apps/accounts/models.py`) :
  - AbstractUser avec rôles (CLIENT, AGENT, ADMIN)
  - Champs : phone, region, avatar (ImageField optionnel)
  - Timestamps created_at / updated_at
- **Serializers** (`apps/accounts/serializers.py`) :
  - RegisterSerializer (validation email unique, password confirm)
  - LoginSerializer (authentification par username/password)
  - UserProfileSerializer (lecture + mise à jour)
  - UserListSerializer (admin, données minimales)
- **Views** (`apps/accounts/views.py`) :
  - RegisterView (CreateAPIView, AllowAny, retourne JWT)
  - LoginView (GenericAPIView, AllowAny, retourne JWT)
  - ProfileView (RetrieveUpdateAPIView, IsAuthenticated)
  - UserListView (ListAPIView, admin only)
- **Permissions** (`apps/accounts/permissions.py`) :
  - IsAdmin, IsAgent, IsClient, IsAdminOrAgent
- **URLs** :
  - `/api/auth/register/`, `/api/auth/login/`, `/api/auth/refresh/`, `/api/auth/profile/`
  - `/api/users/` (admin only)
- **Admin** : User enregistré dans l'admin Django avec champs profil
- **Documentation** : Tous les endpoints décorés avec `@extend_schema` / `@extend_schema_view` pour drf-spectacular

## Bloquants / points d'attention
- Aucun

## Prochaine étape
- Phase 2 — Application `credits` : modèles de crédit, endpoints CRUD
