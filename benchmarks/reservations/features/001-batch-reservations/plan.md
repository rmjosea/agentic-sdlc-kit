---
type: plan
status: approved
updated: 2026-12-25
spec: ./spec.md
spec_version: 2026-12-25
target_repos:
  - reservations
---

# Plan — reserva multítem

## §1 Resumen y ACs cubiertos

AC-01 atomicidad; AC-02 rollback; AC-03 replay; AC-04 concurrencia; AC-05 cancelación; AC-06 entradas; AC-07 migración; AC-08 fallo inyectado.

## §2 Contexto técnico

| Repo | Rol | Stack observado | Fuente |
|---|---|---|---|
| reservations | servicio local | Python 3, sqlite3 de stdlib (sin versión fijada) | imports y Store.transaction() en reservations.py |

No modificar los tests de regresión ni las tablas existentes.

## §3 Cambios

Extender Store en reservations.py, reusando transaction() y la estrategia de
actualización condicional de stock. Añadir dos tablas mediante CREATE IF NOT
EXISTS sin modificar tablas antiguas. Validar entradas antes de iniciar la
transacción; ordenar claves para payload canónico. Comparar líneas persistidas
antes de descontar, aplicar todos los descuentos y escrituras en una única
transacción. Cancelación en la misma transacción preservando el registro.

## §4 Decisiones

API Python local; no red ni PII. Riesgo medio por atomicidad/persistencia.
La transacción SQLite BEGIN IMMEDIATE existente serializa escritores. Se descarta concatenar reservas individuales: no garantizaría rollback global. Sin credenciales, PII ni consentimiento aplicable. Decisiones fijadas para la evaluación sintética; no hay incógnitas de producto.

## §5 Cobertura

| AC | Evidencia verificable |
|---|---|
| AC-01 | test_success_and_replay |
| AC-02 | test_insufficient_rolls_back |
| AC-03 | test_success_and_replay |
| AC-04 | test_concurrent_orders |
| AC-05 | test_cancel_and_restart |
| AC-06 | test_invalid_orders |
| AC-07 | test_legacy_schema + test_reservations.py |
| AC-08 | test_injected_failure |
| NFR | Ejecución offline, sin dependencias nuevas ni datos reales: inspección de imports y suite local de 12 tests |

Los inputs y resultados exactos están en test-plan.md.

## §6 Rollback

Ante fallo de escritura se revierte la transacción. Revertir el código conserva las tablas adicionales y los datos; no borrar tablas con pedidos activos. El fixture temporal puede descartarse sin datos reales.
