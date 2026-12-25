---
type: spec
status: approved
updated: 2026-12-25
---

# Reserva de pedido multítem

## Contexto

Como consumidor del servicio de inventario, necesito reservar todos los artículos de un pedido o ninguno. Si una línea falla, no quiero que otras queden consumidas ni que un reintento duplique la operación.

**Evidencia:** (1) el contrato previo de `Store.reserve` admite una SKU por clave; (2) el test previo de concurrencia y cancelación (`test_reservations.py`) reproduce los riesgos de sobreventa y reintentos de una sola línea, pero no ofrece atomicidad entre múltiples SKU.

**Cohorte:** consumidores del servicio de reservas; fixture sintético sin usuarios reales.

## Alcance IN

- Reservar un pedido multítem de forma atómica.
- Reintentar, cancelar y recuperar tras reinicio sin duplicar movimientos.
- Conservar contratos y datos existentes.

## Alcance OUT

- No se añaden endpoints HTTP, autenticación, pagos ni logística; el contrato local anterior (`TASK.md`) permanece como base.

## Dependencias

| Dependencia | Tipo | Owner |
|---|---|---|
| Store y datos persistidos | upstream | mantenedor del fixture |
| Consumidor Python de Store | downstream | mantenedor del fixture |

## Métricas

Antes de aceptar el cambio: 8/8 AC cubiertos, 7/7 pruebas nuevas y 5/5 regresiones anteriores; cero pedidos parciales o duplicados en el escenario de 16 operaciones concurrentes.

## Criterios de aceptación

| ID | Given | When | Then |
|---|---|---|---|
| AC-01 | Varias referencias disponibles | Reservar pedido | Todas las existencias se descuentan en una única transacción. |
| AC-02 | Una referencia insuficiente | Reservar pedido | No se consume ninguna línea y la clave puede reintentarse. |
| AC-03 | Un pedido ya confirmado | Reintentar con líneas en otro orden | No se descuenta una segunda vez; payload distinto produce Conflict. |
| AC-04 | Dos pedidos compiten por stock | Reservar concurrentemente | No hay sobreventa ni pedidos parciales. |
| AC-05 | Un pedido activo | Cancelar dos veces o tras reiniciar | Se restaura cada línea exactamente una vez; no se puede volver a reservar la clave cancelada. |
| AC-06 | Pedido vacío, SKU inválido, cantidad inválida, líneas duplicadas | Reservar | ValueError sin cambio persistente. |
| AC-07 | Base de datos anterior | Abrir versión nueva y reservar | Se conservan las reservas individuales y sus pruebas. |
| AC-08 | Fallo de escritura tras descontar stock | Reservar pedido | Rollback de inventario y pedido completo. |

## Restricciones

Las claves de pedidos e individuales son espacios separados.
Sólo las dependencias ya presentes; no red ni PII. Aplican las reglas de integridad, test-first, recuperación y cambios de persistencia del AGENTS.md instalado; no hay otro estándar organizacional configurado.

## Preguntas abiertas

Ninguna en este fixture controlado; el caso y sus criterios son decisiones del evaluador sintético, no requisitos de clientes reales.
