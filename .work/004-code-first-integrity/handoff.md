# Evidencia de implementación — 004

- AC-01 a AC-04 y AC-07: test_code_first.py, red inicial 6/6 fallos,
  green tras corregir checker, normalización, Gherkin y planes divididos.
- AC-05 y AC-06: parser común usado por telemetría y preview; tests con
  ejemplos fenced, bloqueos, repo canónico y modos; preview no ejecuta agentes.
- AC-08: perfiles default/full instalados y verificados sobre una spec de
  reservas con 8 AC, 12 tests y estado SQLite real; se conserva el contrato
  previo y la prueba de rollback por trigger.
- Revisión independiente detectó siete incompatibilidades; corregidas y
  reevaluadas. Independientemente se ejecutaron 25 tests focalizados y
  12 de reservas, todos green, sin bloqueos funcionales.
- Code-first: spec como delta, los solapamientos entre deltas son señales,
  no autoridad sobre comportamiento; inspección del código y tests obligatoria.
- Cierre formal pendiente de merge y autorización de notaría; no simular SHA.
