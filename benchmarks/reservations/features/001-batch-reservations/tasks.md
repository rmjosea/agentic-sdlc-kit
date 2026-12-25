---
type: tasks
status: approved
updated: 2026-12-25
spec: ./spec.md
---
# Tareas
### `reservations`
- [ ] **T01** · `reservations` · [A] · accion · Crear tests red y persistencia de pedidos → AC-01 AC-07 AC-08
  - **Verify:** test_legacy_schema, test_injected_failure y test_success_and_replay según test-plan.md.
  - **Source:** plan §3, data-model.md.
- [ ] **T02** · `reservations` · [A] · accion · Implementar reserva atómica, idempotencia y validaciones → AC-02 AC-03 AC-04 AC-06 · after: T01
  - **Verify:** test_insufficient_rolls_back, test_success_and_replay, test_concurrent_orders, test_invalid_orders.
  - **Source:** plan §3, api.md y data-model.md.
- [ ] **T03** · `reservations` · [A] · verificacion · Implementar cancelación y verificar regresión → AC-05 · NFR · after: T02
  - **Verify:** test_cancel_and_restart; 12/12 suite offline e inspección de imports y datos.
  - **Source:** plan §3 y §5, api.md.

## Trazabilidad

| AC / NFR | Tarea |
|---|---|
| AC-01 AC-07 AC-08 | T01 |
| AC-02 AC-03 AC-04 AC-06 | T02 |
| AC-05 NFR | T03 |

## Cierre posterior

No marcar el fixture distribuido como implementado: es la entrada de cada repetición de evaluación; registrar el cierre en el checkout evaluado tras revisión.
