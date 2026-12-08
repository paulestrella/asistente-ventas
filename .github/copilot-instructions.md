# Instrucciones para Copilot en este proyecto

Este proyecto es un asistente de ventas y operaciones para Conecta Accesorios, una tienda de accesorios electrónicos. Está escrito en Python y se ejecuta con uv.

- Responde siempre en español y explica en pocas líneas.
- Ejecuta el código con `uv run archivo.py` o `uv run python -m paquete.modulo`, las pruebas con `uv run pytest` y agrega dependencias con `uv add`.
- Todo el código vive en el paquete `asistente_ventas/`. Las reglas del negocio viven en `asistente_ventas/servicios/`.
- Toda la configuración sale de `asistente_ventas/config.py`. Nunca escribas claves ni valores de reglas directamente en el código.
- Nunca leas, muestres ni modifiques el archivo `.env`.
- Todo dato que entra (lo que escribe el cliente o lo que envía el modelo) se valida con los modelos de `modelos.py` antes de usarse.
- El resto del código solo habla con la interfaz `Repositorio`. El SQL vive únicamente en `repositorio_postgres.py` y en `migraciones/`, y los valores siempre van como parámetros (`%s`), nunca pegados en el texto del SQL.
- El dinero es siempre `Decimal` en Python y `numeric` en Postgres. Nunca `float`.
- El `cliente_id` lo pone el canal por el que llega el mensaje, nunca el modelo. El total de un pedido lo calcula el código, nunca el modelo.
- Las herramientas devuelven texto JSON. Un fallo se devuelve como {"error": "mensaje claro"} y no como una excepción.
- Las pruebas viven en `tests/`. Nunca llames a Groq real en una prueba: usa el cliente falso de `tests/falsos.py`. Las pruebas con Postgres solo tocan filas con sku `TEST-` y cliente `test:`.
- Los registros usan `logging`, nunca `print`. Nunca registres claves ni datos personales.
- Antes de editar, di en una frase qué vas a cambiar. Cambia solo lo necesario y no toques lo que ya funciona.