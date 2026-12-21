# AGENTS.md
## Cómo se trabaja aquí
- Explorar el repositorio antes de modificarlo.
- Planear el cambio identificando los archivos y los pasos. Al terminar el plan, solicitar la aprobación del usuario antes de ejecutar el cambio.
- Ejecutar el cambio aprobado.
- Verificar las pruebas.
- Gestor: uv. Nunca uses pip install: usa uv add.
- Pruebas: uv run pytest -q
- En la API de OpenAI usamos la v1
## Reglas
- Nunca leas ni subas a Git el archivo .env.
- Explica el plan antes de cambiar más de un archivo.
- nunca borrar pruebas para que pasen
