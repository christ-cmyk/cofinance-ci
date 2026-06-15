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
