---
type: plan
status: draft
updated: 2026-12-25
spec: ./spec.md
spec_version: 2026-12-25
target_repos:
  - agentic-sdlc-kit
---

# Plan — Separar evidencia de código y deltas

## §3 Cambios

- AC-01, AC-02, AC-03, AC-04, AC-07: corregir el checker local existente,
  conservar el código de salida para errores estructurales, introducir
  `--feature` y `--strict-overlap` para coordinación explícita; comprobar
  entradas reales, no determinar comportamiento a partir de texto.
- AC-05, AC-06: extraer parser común de tareas a herramienta portátil,
  preservar las dos interfaces públicas; evitar ejemplos fenced y respetar bloqueos.
- AC-08: actualizar catálogo, convenciones, README y guía; instalación
  real y pruebas de regresión. Revisión independiente del cambio de contratos.

## §5 Cobertura

AC-01 a AC-08: ver test-plan.md y tasks.md. La autoridad de implementación
es código + ejecución; los artefactos son evidencia histórica de intención.
