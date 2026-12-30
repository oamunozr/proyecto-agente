# AGENTS.md

## Proyecto

Agente de atención al cliente de TecnoTienda, una tienda ficticia de tecnología en Perú.
Atiende consultas sobre productos, pedidos, políticas y reclamos con OpenAI Agents SDK y Docker.

Lee docs/caso.md antes de cualquier tarea

## Cómo se trabaja

- Usa `uv` para gestionar dependencias y entornos. Usa `uv add` para agregar dependencias. Nunca uses `pip`.
- Ejecuta los comandos de Python con `uv run`. Ejecuta los scripts como módulos desde la raíz con `uv run python -m scripts.<nombre>`.
- Centraliza la configuración del LLM en `agente/config.py`. La aplicación carga las variables desde `.env`.
- Ejecuta las pruebas con `uv run pytest -q`; deben pasar antes de terminar una tarea.

## Datos y estructura

- La base de negocio es `data/negocio.db` y contiene datos sintéticos.
- `agente/datos.py`: acceso SQL a los datos, sin IA.
- `agente/herramientas.py`: herramientas de consulta del OpenAI Agents SDK.
- `agente/conocimiento.py`: indexación y búsqueda RAG de políticas con Chroma. Tras cambiar `docs/politicas/`, ejecuta `uv run python -m scripts.indexar` desde la raíz.
- `agente/agentes.py`: instrucciones y función `crear_agente_principal`; el equipo está formado por Recepcion y los especialistas Pedidos y Politicas, conectados mediante handoffs.
- `chat.py`: chat de terminal con memoria de conversación SQLite.

## Reglas

- Nunca leas, muestres ni subas el archivo `.env`.
- Comunícate en español.
- Los nombres de agentes van sin tildes.
- Antes de implementar, presenta al usuario alternativas, evalúa sus ventajas y desventajas y explícalas en lenguaje de negocio.
- Escribe funciones cortas, con una sola responsabilidad.
- Si un cambio toca más de un archivo, explica el plan e indica qué archivos cambiarías. Espera la aprobación del usuario antes de editar.
- Ejecuta las comprobaciones pertinentes e indica cómo probar cada cambio. Nunca elimines pruebas para que pasen.
- Nunca cambies una prueba para que pase.
- Todos los datos del proyecto son sintéticos. Usa datos ficticios en ejemplos, pruebas y registros de prueba.
