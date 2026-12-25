---
type: spec
status: approved
updated: 2026-12-25
---

# Consolidación del kit

El mantenedor solicita un único punto de entrada por capacidad, conservar únicamente
las prácticas de calidad y renovar la documentación de presentación. La
distribución actual contiene cuatro pares de skills con responsabilidades solapadas.

| ID | Given | When | Then |
|---|---|---|---|
| AC-01 | Dos skills tienen la misma responsabilidad | Se instala el kit | Solo existe un punto de entrada por capacidad. |
| AC-02 | Artefactos existentes usan contratos clásicos | Se usa el flujo unificado | Se preservan contratos, IDs, esquemas y verificación; nuevos proyectos usan Shape A. |
| AC-03 | Un proyecto instala una versión anterior | Actualiza el kit | Solo las skills retiradas intactas y gestionadas se limpian de forma segura; las personalizadas no se pisan. |
| AC-04 | Un visitante abre el repositorio | Lee el README | Comprende valor, flujo, instalación y pruebas sin promesas falsas; diagramas originales legibles. |
| AC-05 | Se ejecuta el gate del kit | Se verifica el candidato | Las pruebas de migración, referencia y regresión pasan. |
