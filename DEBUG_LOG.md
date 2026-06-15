---
# COFINANCE CI — Debug Log

## Bug #001 — InconsistentMigrationHistory
**Date :** 15/06/2026
**Symptôme :** migrate échoue avec InconsistentMigrationHistory
**Cause :** dossiers migrations/ absents lors du premier migrate,
historique Django corrompu
**Solution appliquée :** suppression de db.sqlite3 + migrate propre
**Statut :** ✅ Résolu

## Bug #002 — UNIQUE constraint failed accounts_user.username
**Date :** 15/06/2026
**Symptôme :** seed_db plante si lancé plusieurs fois
**Cause :** create_user/create_superuser sans vérification d'existence
**Solution appliquée :** remplacement par get_or_create sur tous
les objets du seed
**Statut :** ✅ Résolu

## Bug #003 — drf-spectacular : 3 vues sans serializer_class
**Date :** 15/06/2026
**Symptôme :** Erreurs sur CloseConversationView, DashboardStatsView,
MarkAllAsReadView
**Cause :** Vues custom sans serializer_class ni @extend_schema
**Solution appliquée :** Ajout @extend_schema avec
OpenApiResponse/inline_serializer
**Statut :** ✅ Résolu

## Bug #004 — Enum status collision dans drf-spectacular
**Date :** 15/06/2026
**Symptôme :** Warning "non-optimally resolvable collision for fields
named status"
**Cause :** Plusieurs modèles avec champ status aux choices différents
**Solution appliquée :** ENUM_NAME_OVERRIDES dans SPECTACULAR_SETTINGS
**Statut :** ✅ Résolu

## Bug #005 — get_last_message type hint manquant
**Date :** 15/06/2026
**Symptôme :** Warning "unable to resolve type hint for
get_last_message"
**Cause :** SerializerMethodField sans annotation de type
**Solution appliquée :** @extend_schema_field(CharField)
**Statut :** ✅ Résolu
