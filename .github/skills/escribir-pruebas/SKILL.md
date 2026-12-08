---
name: escribir-pruebas
description: Escribe y revisa pruebas pytest para este proyecto (modelos, repositorios, servicios, herramientas y agente). Úsala cuando se pida agregar, corregir o revisar pruebas, o cuando se cambie código que debe quedar cubierto por pruebas.
---

# Cómo escribir pruebas en este proyecto

Sigue estas reglas cada vez que escribas o revises una prueba.

## Dónde y cómo se nombran

- Las pruebas viven en `tests/`, un archivo por módulo: `tests/test_<módulo>.py`.
- El nombre de cada prueba dice qué ocurre: `test_stock_insuficiente_devuelve_error_y_no_crea_pedido`.
- Cada prueba tiene tres partes, en este orden: preparar, actuar, comprobar.

## Qué usar

- Usa las fixtures de `tests/conftest.py`: `config` (configuración de prueba, no lee el `.env`), `repo_memoria` (un repositorio vacío en memoria) y `catalogo` (tres productos de ejemplo en `repo_memoria`: `cable`, `audifonos` y `agotado`).
- Los servicios, las herramientas y el agente se prueban siempre con `repo_memoria`, nunca con Postgres.
- Los repositorios se prueban con **pruebas de contrato**: una sola prueba que recibe la fixture `repo` y se ejecuta contra memoria y contra Postgres.
- Para probar al agente usa `ClienteFalso`, `texto` y `pide` de `tests/falsos.py`. Nunca llames a Groq real.
- Si varias entradas comparten la misma comprobación, usa `@pytest.mark.parametrize` en lugar de copiar la prueba.

## Qué comprobar

- Comprueba el comportamiento: qué devolvió la herramienta, qué quedó guardado en el repositorio, qué error volvió al modelo.
- No compares frases completas que escribe el modelo.
- El dinero se compara contra `Decimal("...")`, nunca contra un `float`.
- Incluye siempre el caso feliz, los casos que deben fallar y los bordes (por ejemplo, el máximo permitido y uno más).
- Comprueba también lo que el modelo **no** puede hacer: elegir el `cliente_id`, poner un precio o fijar el total.

## Pruebas con Postgres

- Solo las pruebas de contrato de los repositorios usan Postgres, y solo crean datos con sku `TEST-...` y cliente `test:...`.
- Nunca borres ni cambies datos que no empiecen con esos prefijos.

## Antes de terminar

1. Ejecuta `uv run pytest` y confirma que todo pasa.
2. Rompe a propósito una línea del código de `asistente_ventas/` y confirma que alguna prueba falla. Deshaz el cambio después.
3. No modifiques el código de `asistente_ventas/` al escribir pruebas, salvo que se te pida.