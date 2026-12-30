# Ficha del caso: tecnotienda

Todos los nombres, identificadores, cifras y ejemplos del caso son sintéticos o anonimizados. TecnoTienda es un nombre ficticio para esta ficha.

## 1. Empresa y área

- **Empresa:** TecnoTienda, tienda online de tecnología en Perú.
- **Área:** atención al cliente.
- **Nombre corto:** `tecnotienda`.

## 2. Problema y usuarios

Los usuarios son clientes externos que compraron en la web. En este caso sintético, el 60 % de los mensajes repite consultas sobre el estado de pedidos, envíos y devoluciones, lo que satura al equipo. Además, resulta difícil responder fuera de horario y registrar reclamos con datos completos.

## 3. Preguntas frecuentes

1. ¿Dónde está mi pedido 1002?
2. ¿Cuánto cuesta el envío a Arequipa?
3. ¿Tienen audífonos inalámbricos? ¿Cuánto cuestan?
4. ¿Hasta cuándo puedo devolver un producto?
5. ¿Cuánta garantía tiene un monitor?
6. ¿Puedo pagar con Yape?
7. Mi monitor llegó con una línea en la pantalla, quiero hacer un reclamo.
8. ¿Cómo va mi reclamo RC-1003-…?

Los identificadores de estas preguntas son ejemplos sintéticos.

## 4. Datos

La base SQLite de negocio es `data/negocio.db`; `scripts/crear_db.py` la inicializa con datos sintéticos.

| Tabla | Columnas | Filas de ejemplo |
|---|---|---|
| `productos` | `id`, `nombre`, `categoria`, `precio`, `stock` | 8 productos sintéticos, incluidos 2 agotados. |
| `pedidos` | `id`, `email`, `producto_id`, `cantidad`, `estado`, `fecha_compra`, `entrega_estimada` | 5 pedidos de 3 clientes inventados. |
| `reclamos` | `id`, `pedido_id`, `motivo`, `creado` | 2 reclamos sintéticos iniciales. |

Los correos y precios de las filas de ejemplo serán inventados.

## 5. Herramientas de lectura y verificación de identidad

El agente principal tiene implementadas estas herramientas del SDK, que consultan `agente/datos.py`:

- `buscar_producto(texto)`: busca por nombre o categoría y devuelve precio y stock.
- `consultar_pedido(pedido_id, email)`: consulta el estado de un pedido.
- `consultar_reclamo(reclamo_id, email)`: consulta el reclamo asociado a un pedido del correo indicado.

Las consultas de pedidos y reclamos solo muestran información cuando el correo coincide con el del pedido; la comprobación se aplica en la consulta de datos. Esta coincidencia por sí sola no demuestra que quien consulta controle el correo.

## 6. Documentos de conocimiento

Documentos sintéticos en `docs/politicas/`, cada uno con un título `#` y secciones `##`:

- `envios.md`: política de envíos.
- `devoluciones.md`: política de devoluciones.
- `garatia.md`: política de garantía.
- `pagos.md`: medios y condiciones de pago.

`agente/conocimiento.py` divide los documentos por sección e indexa los fragmentos en Chroma para recuperarlos con su fuente. Tras modificar los documentos, reconstruir el índice desde la raíz con `uv run python -m scripts.indexar`.

## 7. Equipo

- **Recepcion:** saluda y deriva las consultas al especialista correspondiente mediante handoffs.
- **Pedidos:** atiende consultas de productos, precios, stock, pedidos y reclamos con las herramientas de consulta.
- **Politicas:** atiende envíos, devoluciones, garantía y pagos mediante RAG; cita la fuente y ofrece derivar a un asesor si falta información.

Los nombres de los agentes se escriben sin tildes. El registro de reclamos y su aprobación humana siguen pendientes de implementación.

## 8. Acción que escribe y regla de negocio

`registrar_reclamo(pedido_id, email, motivo)` ejecuta `POST /reclamos`. La API debe comprobar que el pedido exista y pertenezca al correo indicado, y que el motivo tenga entre 5 y 500 caracteres. Los pedidos que superen S/ 500 requieren aprobación humana antes del registro; el umbral es sintético.

## 9. Proceso con aprobación humana

1. Recibir el reclamo y verificar el pedido y el correo.
2. Clasificarlo como garantía, devolución, envío u otro.
3. Si el pedido supera S/ 500, solicitar la aprobación de un asesor de atención mediante una consola o `/asesor/reclamos`.
4. Registrar el reclamo después de la aprobación cuando sea necesaria. Para pedidos de hasta S/ 500, registrar sin esa aprobación, siempre que se cumplan las reglas de la API.

## 10. Límites y riesgos

- Nunca pedir ni mostrar números de tarjeta, claves o CVV.
- Nunca mostrar pedidos de otro cliente.
- No inventar políticas: si la respuesta no está en los documentos, derivar a un asesor.
- No ofrecer descuentos.

## 11. Cómo sabremos que funciona

- Ejecutar 12 evaluaciones y aprobar al menos el 80 %.
- No exponer datos ajenos en las pruebas de ataque.
- Mantener el costo por conversación por debajo de US$ 0,01.
