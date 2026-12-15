He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E004

<!--
Si usáis IA: borrad la línea «No he usado IA.» y copiad el bloque de abajo una vez por cada uso,
numerando las entradas (## Entrada 1, ## Entrada 2…). La entrada de ejemplo sin tocar no cuenta.
Los siete campos son obligatorios; si fue solo como tutor o para la ortografía, escribid
«no aplica» en «Código recibido» y en «Evidencia de ejecución».
-->

## Entrada 1

- **Herramienta:** Gemini
- **Prompt (literal, copiado tal cual):** ¿Cómo monto las pruebas de caracterización sobre la API actual y cómo arreglo la inyección SQL de historial y el fallo de solapamiento de citas sin romper lo que ya funciona?
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/caracterizacion/test_citas_caracterizacion.py` y los arreglos aplicados en `src/citas_api/`
- **Dónde lo usé (parte, archivo o pregunta):** Partes D y E (pruebas de caracterización, inyección SQL y bug de solapamiento).
- **Propósito (para qué lo necesitaba):** Quería asegurar primero cómo respondía la API antes de tocar nada, y luego corregir los dos fallos de seguridad y negocio comprobando que todos los tests seguían pasando.
- **Qué hace (con mis palabras; línea a línea si es corto):** Primero lanza peticiones reales contra los endpoints para guardar el comportamiento esperado (códigos HTTP, errores de validación y correos en Mailpit). Después sustituye la concatenación de texto en la consulta SQL por parámetros seguros (`%s`) y ajusta la comprobación de horas para que no se pisen dos citas con el mismo médico.
- **Evidencia de ejecución:** `docs/evidencias/lab2/E6_20261214T124646Z.txt`, `docs/evidencias/lab2/E7_20261214T124813Z.txt` y `docs/evidencias/lab2/E8_20261214T131809Z.txt`

## Entrada 2

- **Herramienta:** Gemini
- **Prompt (literal, copiado tal cual):** Ayúdame a separar `servicio_citas.py` en arquitectura hexagonal con dominio, aplicación y adaptadores, y a hacer tests unitarios rápidos sin tener que levantar Docker.
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `src/citas_api/dominio/modelos.py`, `src/citas_api/aplicacion/puertos.py`, `src/citas_api/aplicacion/casos_uso.py`, `src/citas_api/adaptadores/repositorio_pg.py`, `src/citas_api/adaptadores/notificador_smtp.py`, `tests/unit/dobles.py` y `tests/unit/test_citas_unitario.py`
- **Dónde lo usé (parte, archivo o pregunta):** Partes F y G (refactorización a arquitectura hexagonal y pruebas unitarias aisladas).
- **Propósito (para qué lo necesitaba):** Tenía toda la lógica mezclada con las consultas de PostgreSQL y el envío de correos en un mismo archivo y quería separarlo por capas para poder probar las reglas de negocio en pocos milisegundos.
- **Qué hace (con mis palabras; línea a línea si es corto):** Saca las reglas puras (horarios, duración según especialidad, antelación de 24 h para cancelar y solapamientos) al paquete `dominio`, define las interfaces en `puertos.py` y deja PostgreSQL y SMTP en `adaptadores`. En `tests/unit/` usa diccionarios y listas en memoria (`dobles.py`) para probar los casos de uso sin base de datos real.
- **Evidencia de ejecución:** `docs/evidencias/lab2/E9_20261214T133654Z.txt`, `docs/evidencias/lab2/E10_20261214T133659Z.txt` y `docs/evidencias/lab2/E10a_20261214T133512Z.txt`

## Entrada 3

- **Herramienta:** Gemini
- **Prompt (literal, copiado tal cual):** ¿Cómo configuro pre-commit y el workflow de GitHub Actions con Ruff, import-linter, Semgrep, Trivy y SonarQube Cloud, y cómo resuelvo los avisos de credenciales y dependencias?
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `.pre-commit-config.yaml`, `.github/workflows/calidad.yml`, `sonar-project.properties`, `.semgrep/sql_parametrizado.yml` y `pyproject.toml`
- **Dónde lo usé (parte, archivo o pregunta):** Parte H (Quality Gates G0–G3 y cierre en verde de CI/CD).
- **Propósito (para qué lo necesitaba):** Necesitaba automatizar las comprobaciones de estilo, arquitectura, tests y seguridad tanto en local antes de cada commit como en los Pull Requests hacia `main`, y solucionar los avisos que saltaron en SonarQube y Trivy.
- **Qué hace (con mis palabras; línea a línea si es corto):** Ejecuta los hooks de revisión en local al hacer commit y lanza en GitHub Actions cuatro trabajos paralelos que verifican el estilo con Ruff, los contratos de capas con `lint-imports`, el análisis estático con Semgrep y SonarQube Cloud, y las vulnerabilidades en dependencias con Trivy y Dependabot.
- **Evidencia de ejecución:** `docs/evidencias/lab2/E11_20261214T134814Z.txt`, `docs/evidencias/lab2/E12_20261214T134815Z.txt`, `docs/evidencias/lab2/E13_20261214T143003Z.txt` y `docs/evidencias/lab2/E15_20261214T143004Z.txt`
