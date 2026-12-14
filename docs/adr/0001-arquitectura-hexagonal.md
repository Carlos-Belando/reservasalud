# ADR-0001: Adopción de arquitectura hexagonal (puertos y adaptadores) para citas-api

- **Estado:** aceptada
- **Fecha:** 2026-12-09
- **Decisores:** Equipo de arquitectura y calidad de ReservaSalud (`E004`)

## Contexto
El diagnóstico de la versión heredada `0.9.0` (evidencias `E4` y `E5`) muestra que toda la lógica de negocio, el acceso a PostgreSQL, el envío de correos SMTP y la lectura del reloj del sistema (`datetime.now()`) están concentrados en una única clase monolítica (`src/citas_api/servicio_citas.py`). Este archivo concentra `10` de los `15` commits históricos con una suma de complejidad ciclomática $V(G) = 23$ (`reservar` alcanza $V(G) = 13$), generando una puntuación de hotspot de `230` (más de 15 veces superior a `main.py`) y un bus factor del `80 %`. Además, resulta imposible ejecutar pruebas unitarias rápidas sobre las reglas de negocio sin levantar contenedores Docker ni controlar el reloj del sistema.

## Opciones consideradas
1. **Arquitectura Hexagonal (Puertos y Adaptadores) en cuatro paquetes (`dominio`, `aplicacion`, `adaptadores`, `api`):** Aislar las entidades, objetos valor y reglas puras en `dominio` (sin dependencias externas), orquestar los casos de uso en `aplicacion` mediante puertos (`Protocol`) inyectados (repositorio, notificador, reloj) e implementar los detalles técnicos (PostgreSQL/SQLAlchemy, SMTP, FastAPI) en `adaptadores` y `api`.
2. **Monolito modular en capas tradicionales (`api` → `servicios` → `repositorio`):** Separar únicamente el acceso a datos manteniendo dependencias directas hacia SQLAlchemy, `smtplib` y `datetime.now()` desde los servicios de negocio.
3. **No hacer nada:** Mantener `ServicioCitas` tal como está y limitarse a corregir la inyección SQL puntual en `historial`.

## Decisión
Elegimos la **opción 1 (Arquitectura Hexagonal / Puertos y Adaptadores)** porque elimina las dependencias directas del núcleo de negocio respecto a la base de datos, el servidor SMTP y el reloj del sistema, permite verificar automáticamente la dirección de las dependencias mediante `import-linter` y habilita pruebas unitarias deterministas en milisegundos con dobles en memoria.

## Consecuencias
- **Positivas:**
  - Las reglas de validación, cálculo de fin de cita, solapamientos y antelación de 24 h se prueban de forma unitaria y determinista inyectando el reloj.
  - Se reduce la complejidad ciclomática de cada unidad por debajo de $V(G) \le 10$ y se facilita el mantenimiento repartiendo responsabilidades cohesionadas.
  - Los contratos de arquitectura se verifican automáticamente en CI con `import-linter`.
- **Negativas (lo que aceptamos pagar):**
  - Mayor número de ficheros, interfaces (`Protocol`) y mapeos entre modelos de dominio y filas SQL frente al archivo único heredado.
  - Esfuerzo inicial para construir una suite de caracterización que garantice la ausencia de regresiones durante la migración.
- **Cómo sabremos si nos equivocamos (indicador y umbral):**
  - Si `lint-imports` detecta importaciones prohibidas desde `dominio` hacia `adaptadores`, `api` o librerías de infraestructura (`sqlalchemy`, `fastapi`, `smtplib`).
  - Si alguna función o método supera $V(G) > 10$ en Ruff (`C901`) o la cobertura unitaria de `dominio` cae por debajo del `80 %`.
