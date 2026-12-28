# AGENTS.md

## Proyecto

Agente de atención al cliente de TecnoTienda, una tienda ficticia de tecnología en Perú.
Atiende consultas sobre productos, pedidos, políticas y reclamos con OpenAI Agents SDK y Docker.

Lee docs/caso.md antes de cualquier tarea

## Cómo se trabaja

- Usa `uv` para gestionar dependencias y entornos. Usa `uv add` para agregar dependencias. Nunca uses `pip`.
- Ejecuta los comandos de Python con `uv run`. Ejecuta los scripts como módulos desde la raíz con `uv run python -m scripts.<nombre>`.
- Centraliza la configuración del LLM en `agente/config.py`. La aplicación carga las variables desde `.env`.

## Reglas

- Nunca leas, muestres ni subas el archivo `.env`.
- Comunícate en español.
- Antes de implementar, presenta al usuario alternativas, evalúa sus ventajas y desventajas y explícalas en lenguaje de negocio.
- Escribe funciones cortas, con una sola responsabilidad.
- Si un cambio toca más de un archivo, explica el plan e indica qué archivos cambiarías. Espera la aprobación del usuario antes de editar.
- Ejecuta las comprobaciones pertinentes e indica cómo probar cada cambio. Nunca elimines pruebas para que pasen.
- Todos los datos del proyecto son sintéticos. Usa datos ficticios en ejemplos, pruebas y registros de prueba.
