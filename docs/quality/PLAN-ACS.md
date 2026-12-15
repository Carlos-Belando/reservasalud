# Plan de ACS · ReservaSalud · v0.1
| 1.0 | 2026-12-15 | E004 | Cierre de Lab 2: gates G0–G3 implantados en CI/pre-commit, refactorización hexagonal verificada y comparativa final de métricas (E15) |

| Versión | Fecha | Autor | Cambios |
| :--- | :--- | :--- | :--- |
| 0.0 | — | — | Plantilla inicial |
| 0.1 | 2026-12-09 | E004 | Versión inicial: contexto, marco normativo, roles, DoD, estrategia de pruebas, gates G0–G3, seguridad, línea base y riesgos |

## 1. Propósito, alcance y contexto  ·  Lab 2

**ReservaSalud** es la API REST de gestión de citas médicas (`citas-api`, versión `0.9.0`) utilizada por una clínica piloto para reservar, consultar y cancelar consultas de cardiología (45 min), dermatología y medicina general (30 min), con envío automático de avisos por pasarela SMS.

### Características críticas ISO/IEC 25010 y requisitos de calidad medibles
- **RC-1 · Seguridad (Confidencialidad e Integridad):** Ninguna entrada externa puede concatenarse en consultas SQL ni exponer datos clínicos sin autorización. Umbral: `0` vulnerabilidades abiertas de severidad Alta o Crítica en SonarQube/Semgrep y `100 %` de consultas parametrizadas.
- **RC-2 · Mantenibilidad (Analizabilidad y Modificabilidad):** La lógica de negocio debe residir en un núcleo de dominio desacoplado de frameworks, bases de datos y transporte SMTP. Umbral: complejidad ciclomática $V(G) \le 10$ por función/método, `0 %` de líneas duplicadas y cumplimiento estricto de los contratos de capas (`import-linter` en verde).
- **RC-3 · Fiabilidad y Comportamiento Temporal:** Todas las reglas de negocio (horarios, antelación de cancelación de 24 h, solapamientos y asignación de profesional) deben verificarse de forma determinista con reloj inyectado. Umbral: cobertura de pruebas unitarias sobre la capa `dominio` $\ge 80 \%$ y tiempo de respuesta p95 de `/citas` $< 200\text{ ms}$ en entorno local.
- **RC-4 · Adecuación Funcional (Completitud e Integridad):** Toda refactorización arquitectónica debe preservar intacto el contrato HTTP y los efectos observables de la versión heredada, verificados mediante una suite de caracterización automatizada ($\ge 12$ casos con particiones de equivalencia y valores límite).

## 2. Marco normativo  ·  Lab 2

- **RGPD (Reglamento (UE) 2016/679, art. 9):** Los datos de citas médicas (especialidad, profesional, fecha y teléfono vinculado a un paciente) son datos relativos a la salud (categoría especial). Exige confidencialidad por diseño (art. 25), minimización de datos en logs/mensajes y corrección urgente de cualquier brecha de acceso no autorizado (como la inyección SQL detectada en `historial`).
- **NIS2 (Directiva (UE) 2022/2555) y CRA (Cyber Resilience Act):** El sector sanitario es entidad esencial bajo NIS2; obliga a gestionar vulnerabilidades de forma estructurada (divulgación coordinada mediante *Security Advisories*), mantener inventario actualizado de dependencias (SBOM / Dependabot) y aplicar parches de seguridad en plazos definidos.
- **ENS (Esquema Nacional de Seguridad, RD 311/2022):** Referencia de control de accesos, trazabilidad de cambios y protección de comunicaciones si el servicio prestase soporte a entidades del sector público sanitario.
- **AI Act (Reglamento (UE) 2024/1689):** Si en versiones futuras se incorpora un recomendador de huecos basado en IA, deberá garantizar transparencia, supervisión humana y ausencia de sesgos en la asignación de citas; en el desarrollo actual se aplica trazabilidad explícita de uso de IA generativa en `docs/lab2-ia.md`.

## 3. Organización y roles  ·  Lab 2

- **Propietario / Desarrollador principal (`E004`):** Implementación, pruebas, arquitectura, mantenimiento del Plan de ACS y apertura de Pull Requests.
- **Revisor técnico asignado (`CODEOWNERS`):** Revisión obligatoria antes de integrar cambios críticos en código fuente, workflows de CI y configuración de calidad.
- **Matriz RACI mínima:**
  - *Definición de requisitos de calidad y Plan de ACS:* `E004` (R/A), Revisor (C).
  - *Cambios en código (`src/`) y pruebas (`tests/`):* `E004` (R), Revisor (A/C).
  - *Excepciones en Quality Gates o reglas de análisis:* `E004` (R), Revisor (A) — siempre documentadas mediante ADR.
  - *Gestión de avisos de seguridad privados:* `E004` (R/A).

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5
*(Se completará en el Lab 5.)*

## 5. Estándares y Definition of Done  ·  Lab 2

- **Estilo y tipado:** Código Python 3.12 formateado y validado con **Ruff** (`line-length = 100`, reglas `E, F, W, I, B, UP` y límite de complejidad `C901 <= 10`).
- **Commits y ramas:** Prohibido el `push` directo a `main` (protegida mediante *ruleset*). Ramas temáticas (`feat/`, `fix/`, `refactor/`, `docs/`, `ci/`) y mensajes siguiendo **Conventional Commits** (`feat:`, `fix:`, `test:`, `refactor:`, `docs:`, `ci:`).
- **Definition of Done (DoD) de un PR:**
  1. Código implementado y cubierto por pruebas unitarias y/o de caracterización en verde.
  2. Sin errores de Ruff, sin violaciones de contratos de capas (`lint-imports`) ni nuevos avisos en SonarQube Cloud.
  3. Plantilla de PR cumplimentada y enlace a la evidencia correspondiente en `docs/evidencias/lab2/INDICE.md` cuando aplique.
  4. Declaración actualizada en `docs/lab2-ia.md` si se ha empleado IA generativa.

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3

- **Base de caracterización (`tests/caracterizacion/`):** Suite de caja negra sobre la API HTTP con PostgreSQL y Mailpit reales (`@pytest.mark.caracterizacion`), diseñada mediante Particiones de Equivalencia (EP) y Análisis de Valores Límite (BVA) para congelar el comportamiento heredado antes de refactorizar.
- **Pirámide de pruebas objetivo:**
  - *Base (unitarias rápidas, `tests/unit/`):* Pruebas aisladas sobre `dominio` y `aplicacion` usando dobles de prueba en memoria (`tests/unit/dobles.py`) y reloj determinista, sin Docker ni red.
  - *Capa intermedia (integración / caracterización):* Contratos HTTP y adaptadores reales contra PostgreSQL y Mailpit.
  - *Cobertura:* Mínimo `80 %` en la capa `dominio` medido con `pytest-cov`.

## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)

| Gate | Momento | Criterio y umbral | Acción | Responsable | Evidencia |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **G0 · Pre-commit local** | Antes de cada `commit` | Hooks de higiene de ficheros, YAML, Ruff lint/format y detección de secretos sin fallos | **Hard** (bloquea el commit local) | Desarrollador (`E004`) | `.pre-commit-config.yaml` / `E12` |
| **G1 · Pull Request (CI rápido)** | Al abrir/actualizar PR | `ruff check`, `lint-imports` (contratos hexagonales), `pytest tests/unit` y `semgrep` sin errores | **Hard** (bloquea merge a `main`) | GitHub Actions (`calidad.yml`) | Ejecución CI / `E13` |
| **G2 · Análisis estático y Quality Gate** | Análisis de PR y `main` | SonarQube Cloud Quality Gate en verde (`0` vulnerabilidades nuevas, `0` bugs nuevos, deuda técnica $\le 5 \%$, duplicación $\le 3 \%$) | **Hard** (bloquea merge si falla QG) | SonarQube Cloud | `sonar-project.properties` / `E13` |
| **G3 · Seguridad y dependencias** | PR y escaneo semanal | Dependabot activo, `0` dependencias con CVE crítico/alto sin parches y `0` secretos expuestos | **Hard** (para secretos y CVE críticos) / **Soft** (avisos medios) | GitHub Security / Dependabot | `dependabot.yml` / `E14` |

## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4

- **SAST:** Análisis estático continuo con SonarQube Cloud y reglas locales Semgrep (`.semgrep/`) para bloquear inyección SQL (`CWE-89`) y malas prácticas de seguridad.
- **SCA y gestión de dependencias:** Dependencias fijadas mediante lockfile (`requirements.txt` compilado desde `requirements.in` con `pip-tools`) y monitorizadas semanalmente por GitHub Dependabot (`.github/dependabot.yml`).
- **Gestión de secretos:** Prohibido almacenar credenciales reales en el repositorio; detección automática en `pre-commit` y GitHub Secret Scanning.
- **Plazos máximos de remediación por severidad:**
  - **Crítica:** $\le 48\text{ horas}$ (parche urgente y bloqueo de despliegue).
  - **Alta:** $\le 7\text{ días}$ (como la vulnerabilidad CWE-89 registrada en borrador privado en GitHub Security).
  - **Media:** $\le 30\text{ días}$ (planificada en el siguiente sprint/sesión).
  - **Baja:** $\le 90\text{ días}$ o aceptada explícitamente si no es explotable.

## 9. Despliegue y gestión de cambios  ·  Lab 4
*(Se completará en el Lab 4.)*

## 10. Observabilidad e incidentes  ·  Lab 5
*(Se completará en el Lab 5.)*

## 11. Fiabilidad y resiliencia  ·  Lab 5
*(Se completará en el Lab 5.)*

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5

## 12. Métricas e informes  ·  Lab 2 (línea base y cierre) y Lab 5

Evolución de métricas de calidad sobre `main` entre la línea base (`commit 490adf2`, `E4`/`E5`) y el cierre del Lab 2 (`commit a287e44`, `E15`):

| Métrica | Línea base (`E4`/`E5`) | Cierre Lab 2 (`E15`) | Umbral objetivo | Estado |
| :--- | :---: | :---: | :---: | :---: |
| **Tamaño productivo (`ncloc`)** | `628` | `363` | — | Reducido (-42 %) |
| **Vulnerabilidades abiertas** | `9` (rating `E`) | `0` (rating `A`) | `0` | Cumplido |
| **Security Hotspots** | `0` | `0` | `0` | Cumplido |
| **Deuda técnica (`sqale_index`)** | `36 min` (`0.2 %`) | `0 min` (`0.0 %`) | $\le 5 \%$ | Cumplido |
| **Líneas duplicadas** | `0.0 %` | `0.0 %` | $\le 3 \%$ | Cumplido |
| **Cobertura de pruebas** | No medida en CI | `97.3 %` | $\ge 80 \%$ | Cumplido |
| **Complejidad máx. $V(G)$** | `13` (`reservar`) | $\le 10$ en todos los módulos | $\le 10$ | Cumplido |
| **Contratos hexagonales** | Monolito acoplado (`230`) | `2 kept, 0 broken` (`lint-imports`) | `0` violaciones | Cumplido |

## 13. Riesgos  ·  Lab 2

| Riesgo | Probabilidad | Impacto | Mitigación |
| :--- | :---: | :---: | :--- |
| **R1 · Exfiltración de datos clínicos por inyección SQL (`CWE-89`)** | Alta | Crítico | Corregir `historial` con consultas parametrizadas tras blindar con pruebas de caracterización y bloquear concatenaciones SQL con Semgrep/SonarQube. |
| **R2 · Regresiones funcionales al desacoplar `servicio_citas.py`** | Media | Alto | Crear primero una suite de caracterización ($\ge 12$ pruebas EP/BVA) sobre la API actual y migrar gradualmente manteniendo el contrato HTTP. |
| **R3 · Pérdida de conocimiento por bus factor (80 % en una autora)** | Alta | Alto | Documentar decisiones clave mediante ADR, repartir la lógica en capas pequeñas ($V(G) \le 10$) y exigir revisión por PR. |
| **R4 · Dependencias transitivas vulnerables en el entorno Python** | Media | Medio | Activar Dependabot, revisar alertas de seguridad y actualizar paquetes afectados mediante `pip-compile`. |

## 14. Mejora continua y revisión  ·  Lab 2

- **Frecuencia de revisión:** Al cierre de cada laboratorio (o ante cambios arquitectónicos significativos) y tras cualquier incidente de seguridad.
- **Aprobación e historial:** Toda actualización del Plan de ACS se propone mediante Pull Request siguiendo el flujo estándar del repositorio, queda registrada en la tabla de versiones de este documento y se respalda con los ADR en `docs/adr/`.
