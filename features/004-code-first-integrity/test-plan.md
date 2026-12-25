---
type: plan
status: draft
updated: 2026-12-25
spec: ./spec.md
---

# Pruebas

| AC | Caso | Resultado esperado |
|---|---|---|
| AC-01 | Spec cerrada con valor incompatible | Sin conflicto |
| AC-02 | Dos aprobadas, misma clave y valores distintos | Aviso; modo estricto exit 1 |
| AC-03 | Plan sin AC y AC repetido | Exit 1 |
| AC-04 | Selección explícita de feature con otro inválido | Validación del seleccionado, aviso no bloqueante si procede |
| AC-05 | Markdown con bloque fenced y tarea bloqueada | Sin tareas ficticias; bloqueada no programada |
| AC-06 | Estado y modalidades mixtas | Métricas exactas y preview sin ejecución |
| AC-07 | Symlink/archivo inexistente | Error y sin mutaciones |
| AC-08 | Instalar default/full; gate unificado | Exit 0 |
