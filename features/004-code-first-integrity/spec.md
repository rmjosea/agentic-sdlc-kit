---
type: spec
status: approved
updated: 2026-12-25
---

# 004 — Integridad basada en código y planificación sin duplicidades

## Problema y alcance

El mantenedor ha confirmado que el código ejecutable es la fuente de verdad
sobre el comportamiento actual. Las especificaciones representan cambios de
intención y pueden quedar obsoletas; no deben convertirse en un segundo modelo
del sistema ni impedir un cambio legítimo por discrepancias históricas. Se
elimina además la duplicación del parser de tareas usado por telemetría y
preview. No se eliminan entradas públicas de workflows con formatos distintos.

## Criterios de aceptación

| ID | Given | When | Then |
|---|---|---|---|
| AC-01 | Una spec histórica contradice un cambio nuevo | Se ejecuta el checker | La spec histórica queda excluida y se mantiene el código como autoridad de comportamiento. |
| AC-02 | Dos deltas activos comparten un criterio o discrepan en un contrato | Se ejecuta el checker | Se informa de solapamiento sin bloquear por defecto; un modo estricto explícito falla en un conjunto coordinado. |
| AC-03 | Un cambio actual tiene IDs repetidos o referencias AC incompletas | Se valida su definición | Falla la integridad del artefacto seleccionado, no se confunde con verificación de código. |
| AC-04 | Existe otro artefacto no relacionado con errores | Se selecciona un feature concreto | No bloquea el feature seleccionado; se conservan los avisos relevantes entre deltas. |
| AC-05 | Una tarea está en un ejemplo fenced o sección bloqueada | Se analiza el fichero de tareas | Preview y métricas usan un único parser; ejemplos no cuentan y tareas bloqueadas no se programan. |
| AC-06 | Un fichero de tareas contiene tareas completadas, interactivas y autónomas | Se ejecutan las interfaces instaladas | Preview nunca ejecuta agentes y respeta filtros, pausas, repository y etiquetas; métricas cuentan progresos reales declarados. |
| AC-07 | Se encuentra una ruta insegura o formato no soportado | Se solicita validación | El checker declara el error en vez de afirmar cobertura; nunca escribe ni sigue enlaces simbólicos en artefactos. |
| AC-08 | Se instala el kit en un repositorio nuevo | Se ejecutan tests y CLI reales | Las herramientas y documentación funcionan sin dependencias externas, sin debilitar tests anteriores. |

## Restricciones

Python estándar, sin servicios externos; preservar los entry points actuales.
No interpretar los avisos de texto como evidencia de implementación. Las
decisiones de producto pendientes siguen necesitando autoridad humana.
