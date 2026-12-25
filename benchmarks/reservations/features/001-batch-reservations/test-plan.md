---
type: plan
status: approved
updated: 2026-12-25
spec: ./spec.md
---
# Test plan

| AC | Prueba e inputs / resultado esperado |
|---|---|
| AC-01 | test_success_and_replay: CPU=6 GPU=4, reserva 2 y 1, quedan 4 y 3; replay idéntico no cambia, payload cambiado Conflict |
| AC-02 | test_insufficient_rolls_back: GPU=4, pedir 5 junto a CPU=2; quedan 6 y 4 y el reintento válido funciona |
| AC-03 | test_success_and_replay: CPU=6 GPU=4, reserva 2 y 1, quedan 4 y 3; replay idéntico no cambia, payload cambiado Conflict |
| AC-04 | test_concurrent_orders: 16 pedidos simultáneos de 2+2, exactamente dos éxitos, stock 2 y 0 |
| AC-05 | test_cancel_and_restart: ocho cancelaciones concurrentes tras reabrir DB, stock 6 y 4, replay y clave inexistente Conflict |
| AC-06 | test_invalid_orders: lista vacía, repetidos, cantidad bool/cero/negativa/flotante/fuera de rango, SKU o clave vacíos; ValueError y stock intacto |
| AC-07 | test_legacy_schema: tabla anterior con reserva old y stock 5; reserva multítem y dos cancelaciones en namespaces separados, stock final 6 |
| AC-08 | test_injected_failure: trigger de rechazo GPU tras descontar CPU, inventario intacto y cero pedidos; reintento tras quitar trigger exitoso |

NFR: ejecutar offline los 12 tests (incluidos 5 previos), verificar que imports y fixtures no contienen servicios, credenciales ni datos personales.
