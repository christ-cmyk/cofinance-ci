---
# COFINANCE CI — Debug Log

## Bug #001 — InconsistentMigrationHistory
**Date :** 15/06/2026
**Symptôme :** migrate échoue avec InconsistentMigrationHistory
**Cause :** dossiers migrations/ absents lors du premier migrate,
historique Django corrompu
**Solution appliquée :** suppression de db.sqlite3 + migrate propre
**Statut :** ✅ Résolu
