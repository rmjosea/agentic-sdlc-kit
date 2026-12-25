---
type: plan
status: draft
updated: 2026-12-25
spec: ./spec.md
spec_version: 2026-12-25
target_repos:
  - agentic-sdlc-kit
---

# Plan — Investigación adaptativa

La spec y sus trece criterios fueron aprobados; la implementación integral fue solicitada posteriormente. Se conserva el estado draft de este plan hasta revisión específica.

- AC-01, AC-02, AC-03, AC-04: convención transversal de investigación bajo demanda; integrar puntos de entrada de ambos workflows.
- AC-05: inspección de código y pruebas, reutilización preferente; un solo protocolo.
- AC-06, AC-07, AC-09, AC-10, AC-11: verificación de fuentes, desacuerdos, límites, privacidad y reutilización.
- AC-08: mantener decisión humana sobre requisitos y cambios de alcance.
- AC-12, AC-13: instalación real, regresión, evaluación conductual separada y escenarios con/sin acceso.
- Riesgo: cambios de comportamiento no demostrables solamente con validación estática. La evaluación de agentes y revisión independiente deben registrarse por separado.
- Sin dependencias nuevas. No modificar artefactos históricos ni activar módulos implícitamente.
