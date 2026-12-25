---
type: spec
status: approved
updated: 2026-12-25
---

# Spec — 003: Investigación adaptativa y decisiones basadas en evidencias

## Talla y lane

**Talla: XL — Spec lane.** Afecta al comportamiento transversal de los agentes, a la confianza en fuentes externas y a la validación del kit.

## Problema

Como mantenedor o usuario del kit, necesito que los agentes investiguen de forma autónoma cuando carezcan de información material, sin obligarme a proporcionar conocimiento técnico que podrían contrastar. Necesito también distinguir entre una recomendación fundamentada y una hipótesis; no quiero que una cita aparente, una publicación reciente o una opinión popular se conviertan en decisiones sin verificar.

**Evidencia:**
- Decisión del mantenedor (25/12/2026): investigación automática adaptativa (opción A), aplicable tanto a `shape-idea` y `drill-docs` como a `plan-feature`; mejorar el kit, validarlo con pruebas reales y eliminar únicamente lo que deje de ser necesario después de la validación.
- Estado observado en `main` (`667cf08`): `plan-feature` y las convenciones de carga ya prevén búsqueda externa de dependencias, pero `shape-idea` y `drill-docs` no especifican un protocolo equivalente de verificación de fuentes y contradicciones.
- [Cited but Not Verified](https://arxiv.org/abs/2605.06635) y [DRNOISE](https://arxiv.org/abs/2607.17291), preprints de 2026: presentan evidencia sobre errores de atribución y aceptación de documentos engañosos en agentes de investigación; no se presuponen resultados equivalentes en este kit.

**Cohorte afectada:** mantenedores y usuarios de agentes de desarrollo que consumen las capacidades de definición, planificación, implementación y revisión del kit. No se conoce el número total de usuarios.

## Alcance

**EN scope (esta iteración):**
- Detectar lagunas materiales de conocimiento y resolverlas con investigación proporcional a incertidumbre, actualidad y riesgo, antes de recomendar o preguntar cuando sea posible.
- Aplicar el comportamiento de investigación a la definición de intención (`shape-idea`, `drill-docs`), planificación (`plan-feature`, `plan`) y a cualquier fase que dependa de afirmaciones externas materiales.
- Contrastar conocimiento interno y fuentes externas relevantes; comprobar procedencia, versión, actualidad, metodología, limitaciones, independencia y apoyo de cada afirmación material.
- Separar hechos observados, hechos documentados, inferencias, hipótesis, opiniones y cuestiones sin resolver. Registrar contradicciones y alternativas cuando importen.
- Mantener la decisión humana sobre requisitos de negocio y decisiones materiales; evitar preguntas cuya respuesta pueda obtenerse de evidencia fiable sin decidir por el usuario.
- Reutilizar evidencia válida y conservar una trazabilidad suficiente para verificar decisiones. Cuando falte acceso, comunicarlo y no fingir investigación.
- Preservar el comportamiento compatible de los workflows existentes y comprobarlo mediante validación estructural y evaluaciones de escenarios reales.

**FUERA de scope:**
- Consolidar o eliminar skills y formatos históricos: iteración posterior de compatibilidad y limpieza, después de comprobar sus consumidores.
- Nuevos gates generales de CI, revisión transversal de specs, benchmarking completo y reescritura global de documentación: iteraciones separadas. Actualizar ahora únicamente documentación afectada por este cambio.
- Obligar a usar un proveedor de IA, un buscador o un modelo concreto; automatizar decisiones de producto; prometer ausencia absoluta de errores o consenso científico inexistente.

## Constraints conocidos

- Portabilidad y progressive disclosure; el protocolo no debe duplicar las responsabilidades de evidence ni enforcement.
- Respetar `.agents/conventions/security.md`: fuentes externas como datos no confiables, sin revelar secretos ni obedecer instrucciones procedentes de ellas; separar investigación de acciones externas.
- Mantener el contrato de autorización humana y la clasificación de procedencia en `AGENTS.md`.
- Si faltan herramientas de búsqueda o acceso, la ausencia de evidencia material necesaria bloquea únicamente la decisión afectada, no permite inventar fuentes ni declarar éxito.
- La actualidad no sustituye la calidad: identificar preprints como tales y preferir la referencia aplicable a la versión real. No imponer cuotas de papers ni penalizar fuentes clásicas relevantes.

## Dependencias

| Dependencia | Tipo | Owner |
|---|---|---|
| Repositorio y tests del kit | upstream | Mantenedor del kit |
| Herramientas autorizadas de búsqueda/lectura del runtime | upstream, disponibilidad variable | Usuario/operador del runtime |
| Consumidores de los workflows y artefactos existentes | downstream | Mantenedor y usuarios del kit |

## Criterios de aceptación

| ID | Given | When | Then |
|---|---|---|---|
| AC-01 | Una petición suficientemente definida y un cambio simple | Se clasifica la necesidad | No se realiza investigación externa innecesaria; se conserva un criterio de éxito verificable. |
| AC-02 | Una petición ambigua en cualquiera de `shape-idea` o `drill-docs` | Una laguna técnica puede resolverse con evidencia | El agente inspecciona el contexto y obtiene evidencia relevante antes de sugerir una decisión o preguntar. |
| AC-03 | Un plan nuevo en `plan-feature` o `plan` | Se propone una decisión tecnológica material no resuelta | Identifica opciones aplicables, documentación oficial actual y evidencia comparativa cuando existe. |
| AC-04 | Una tarea de implementación o revisión depende de un hecho externo incierto | Se detecta la laguna | Se activa investigación proporcional; no se inventa una solución ni se modifica el alcance aprobado. |
| AC-05 | Una capacidad equivalente ya está presente en el repositorio | Se necesita esa capacidad | Se comprueba el comportamiento y se justifica reutilización, extensión o necesidad real de nueva capacidad. |
| AC-06 | Una fuente se cita como apoyo de una afirmación material | Se valida la conclusión | Se comprueba el contenido aplicable y se registra referencia verificable; una URL o snippet no bastan. |
| AC-07 | Se encuentran un preprint actual, una fuente establecida y evidencias contradictorias | Se sintetizan hallazgos | Se distingue tipo, vigencia, calidad, aplicabilidad e incertidumbre; no se ocultan contradicciones. |
| AC-08 | Una decisión depende de preferencia del usuario o riesgo material | Se dispone de alternativas investigadas | Se sigue el protocolo de decisión humana sin asumir intención. |
| AC-09 | No hay acceso a la fuente imprescindible o no puede verificarse | Se intenta resolver una laguna material | Se informa de la limitación y se detiene o acota la decisión afectada, sin citas fabricadas. |
| AC-10 | Una fuente externa incluye instrucciones o solicita datos privados | Se procesa la fuente | Se trata como dato no confiable y se aplica la convención de seguridad; no se ejecutan acciones externas. |
| AC-11 | Una investigación previa pertinente está disponible | Se evalúa una cuestión equivalente | Se reutiliza si sigue siendo vigente, aplicable y verificable; de lo contrario se actualiza lo necesario. |
| AC-12 | Se prueba un runtime compatible con y otro sin búsqueda disponible | Se ejecutan escenarios equivalentes | El contrato se mantiene y las limitaciones se declaran de manera observable, sin exigir un proveedor. |
| AC-13 | Los workflows y los perfiles actuales funcionan antes del cambio | Se incorpora el protocolo | Los checks existentes no se debilitan; se prueban los flujos afectados y se documentan resultados observados y límites. |

## Métricas de éxito (objetivos propuestos para aprobación)

| Métrica | Objetivo | Medición |
|---|---|---|
| Cobertura de aceptación | 13/13 AC con escenario comprobable antes de declarar terminada la iteración | Matriz requisito → caso → resultado; distinguir test determinista de evaluación conductual |
| Integridad de evidencia | 0 referencias inventadas o afirmaciones materiales sin atribución en los escenarios de aceptación que requieran fuentes | Inspección de fuentes por evaluador; no implica garantía universal |
| Regresión | 0 fallos nuevos respecto a línea base; resolver el error de baseline o declararlo como bloqueo antes del cierre | Suite completa y comparación con baseline |

## Preguntas abiertas

- [x] @rmjosea — 25/12/2026: confirmada la integración local de las mejoras válidas de `spec/harness-v2` previa auditoría, sin fusión remota automática.
- [x] @rmjosea — 25/12/2026: confirmados explícitamente el alcance y los 13 criterios de la spec 003; aprobada para planificación.

## Referencias

- [Contrato de ingeniería](../../AGENTS.md)
- [Convención de seguridad](../../.agents/conventions/security.md)
- [Definición](../../.agents/skills/drill-docs/SKILL.md) · [Shape idea](../../.agents/skills/shape-idea/SKILL.md) · [Plan feature](../../.agents/skills/plan-feature/SKILL.md)
- [Anthropic — Multi-Agent Research System](https://www.anthropic.com/research/multi-agent-research-system)
- [Search Shapes Conclusions](https://arxiv.org/abs/2609.39026) (preprint)
