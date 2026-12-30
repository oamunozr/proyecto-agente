# Arquitectura del agente de TecnoTienda — v1

## 1. Resumen

TecnoTienda contará con un agente de atención para consultas de productos, pedidos, políticas y reclamos. Un equipo de agentes con OpenAI Agents SDK atenderá al cliente; LangGraph controlará el proceso de reclamos y su pausa para aprobación humana. La solución se propone para datos sintéticos y deberá evaluarse antes de su uso real.

## 2. Alcance

**Hace**

- Busca productos y comunica precio y stock; consulta pedidos y reclamos cuando el correo indicado coincide con el del pedido.
- Responde sobre envíos, devoluciones, garantía y pagos a partir de documentos mediante RAG. Deriva a un asesor si no encuentra información suficiente.
- Recoge y clasifica reclamos, verifica sus datos y solicita aprobación humana para pedidos superiores a S/ 500. Para pedidos de hasta S/ 500 no se requiere esa aprobación.
- Mantiene el contexto de la conversación y el estado de los reclamos que esperan una decisión.

**No hace**

- Pide ni muestra números de tarjeta, claves o CVV; tampoco ofrece descuentos ni inventa políticas.
- Muestra datos de pedidos o reclamos cuando no coincide el correo indicado con el del pedido.
- Registra reclamos sujetos a aprobación sin la aprobación del asesor. La coincidencia de correo no demuestra que el usuario controle esa dirección.
- Procesa pagos ni decide por sí mismo la aprobación humana.

## 3. Diagrama

```mermaid
flowchart LR
    U[Usuario] --> C
    A[Asesor humano] --> AP
    subgraph CA[Contenedor agente]
        C[Chat] --> AA[API del agente]
        AA --> G[Guardrails de entrada y salida]
        G --> E[Equipo de agentes]
        E --> S[Sesión de conversación]
        E --> R[RAG de políticas]
        R --> DOC[Documentos de políticas]
        E --> F[Flujo de reclamos LangGraph]
        F --> EP[Estado persistente del flujo]
        F --> AP[Aprobación del asesor]
        AP --> F
        E --> H[Herramientas]
        F --> H
        H --> M[Servidor MCP]
        E --> L[LLM]
        E --> T[Trazas]
        F --> T
    end
    M --> AN
    subgraph CN[Contenedor api-negocio]
        AN[API de negocio] --> BD[Base de datos]
    end
```

El asesor aprueba o rechaza los reclamos de pedidos superiores a S/ 500 mediante una consola o `/asesor/reclamos`. El flujo espera esa decisión antes de registrar; el mecanismo concreto de comunicación y almacenamiento está pendiente. El diagrama representa una arquitectura propuesta, no servicios ya implementados.

## 4. Componentes

La columna «Sesión» indica cómo participa cada elemento en la conversación o en la persistencia del proceso. Se señala lo implementado; los demás componentes y tecnologías son propuestas.

| Elemento del diagrama | Responsabilidad | Tecnología propuesta | Sesión |
|---|---|---|---|
| Usuario | Consulta o proporciona datos para un reclamo. | Cliente del chat. | Inicia y usa una conversación. |
| Asesor humano | Aprueba o rechaza reclamos que superan el umbral. | Consola o `/asesor/reclamos`, por definir. | Actúa sobre un reclamo pendiente, incluso después de la conversación inicial. |
| Contenedor agente | Agrupa los servicios de atención y coordinación. | Docker. | Aloja la gestión de sesiones y del flujo; no implica que el estado sobreviva por sí solo a un reinicio. |
| Chat | Presenta mensajes y recibe solicitudes del cliente. | `chat.py` implementa una interfaz de terminal. | Usa el identificador de conversación `terminal`. |
| API del agente | Recibe mensajes del chat y entrega respuestas. | API HTTP; framework por definir. | Asocia mensajes con su sesión. |
| Guardrails de entrada y salida | Ayudan a detectar datos sensibles y respuestas fuera de las reglas, como descuentos. | Guardrails del SDK y validaciones adicionales por definir. | Revisan cada intercambio; no sustituyen las validaciones de la API de negocio. |
| Equipo de agentes | Recepcion saluda y deriva mediante handoffs a Pedidos o Politicas; Pedidos consulta productos, pedidos y reclamos, y Politicas responde con RAG. | OpenAI Agents SDK, implementado en `agente/agentes.py`. | Comparte el contexto necesario de la conversación. |
| Sesión de conversación | Conserva el contexto necesario para atender varios turnos. | `SQLiteSession` del SDK en `data/conversaciones.db` para el chat de terminal. | La terminal usa la sesión `terminal`; la gestión por usuario está por definir. |
| RAG de políticas | Recupera fragmentos y su fuente para fundamentar respuestas; el especialista ofrece derivar si falta información. | `agente/conocimiento.py` y Chroma persistente en `data/chroma` por defecto. | Usa la consulta del especialista. |
| Documentos de políticas | Fuente de las políticas de envíos, devoluciones, garantía y pagos. | Markdown sintético en `docs/politicas/`; se reindexa con `uv run python -m scripts.indexar` tras cada cambio. | Fuente compartida; no es una sesión. |
| Flujo de reclamos LangGraph | Verifica el pedido y el correo, clasifica el motivo, solicita aprobación cuando corresponde y continúa hacia el registro solo cuando procede. | LangGraph. | Un estado identificable por proceso de reclamo. |
| Estado persistente del flujo | Guarda el punto de espera y los datos necesarios para reanudar el reclamo. | Persistencia o checkpoint de LangGraph; almacén por definir. | Persiste independientemente de la sesión de chat. |
| Aprobación del asesor | Presenta la decisión humana al flujo y permite reanudarlo tras aprobar o rechazar. | Consola o endpoint `/asesor/reclamos`; diseño por definir. | Vincula la decisión con el reclamo pendiente. |
| Herramientas | Exponen consultas de productos, pedidos, reclamos y políticas; el registro de reclamos está pendiente. | Herramientas del SDK con acceso SQL directo y búsqueda en Chroma implementadas; cliente MCP propuesto. | Se ejecutan en el contexto de una solicitud o proceso. |
| Servidor MCP | Expone las herramientas y traduce sus llamadas a la API de negocio. | MCP; implementación por definir. | Atiende llamadas asociadas a una solicitud; no es fuente de verdad. |
| LLM | Interpreta consultas y ayuda a generar respuestas y clasificar reclamos. | Modelo configurable en `agente/config.py`; proveedor y modelo por definir. | Recibe solo el contexto necesario para cada llamada. |
| Trazas | Permiten investigar ejecuciones y medir resultados y costos sin registrar datos sensibles. | Trazas del SDK y registro complementario por definir. | Correlacionan conversación y flujo sin depender de su almacenamiento. |
| Contenedor api-negocio | Agrupa la API responsable de las reglas y el acceso a datos. | Docker. | Atiende solicitudes del agente y procesos; no guarda por sí solo la sesión. |
| API de negocio | Consulta datos y valida la propiedad por correo, el motivo y las condiciones de registro. | API HTTP; framework por definir. | No depende de la sesión de chat para aplicar las reglas. |
| Base de datos | Almacena productos, pedidos y reclamos. | SQLite en `data/negocio.db`. | Datos de negocio compartidos, separados del contexto de conversación. |

## 5. Decisiones

| Decisión | Elección y motivo | Alternativas y sus desventajas |
|---|---|---|
| **D1. Coordinación** | OpenAI Agents SDK para el equipo y LangGraph para el flujo de reclamos. El flujo explícito permite esperar una aprobación y continuar después. | Solo SDK reduce piezas, pero exige diseñar la pausa y reanudación; solo LangGraph concentra la coordinación, pero también tendría que asumir el equipo de agentes. |
| **D2. Acceso al negocio** | Herramientas mediante MCP → API de negocio → base de datos. Se separan las operaciones del agente y las reglas del negocio. | Herramientas directas a la API simplifican la solución, pero acoplan más las herramientas; acceso directo a la base dispersa las validaciones. |
| **D3. Políticas** | RAG implementado con Chroma sobre secciones de `docs/politicas/`; Politicas cita la fuente y ofrece derivar si falta información. El índice se reconstruye con `uv run python -m scripts.indexar` tras cambiar los documentos. Facilita mantener las políticas y fundamentar respuestas. | Incluir todas las políticas en instrucciones es simple con pocos documentos, pero consume contexto y dificulta su mantenimiento; respuestas fijas cubren peor las distintas preguntas. |
| **D4. Contexto y continuidad** | El chat de terminal usa `SQLiteSession` del SDK, persistida en `data/conversaciones.db` con identificador `terminal`. Se propone además estado persistente para reclamos pendientes, aún no implementado, para reanudar la espera de aprobación. | Solo memoria pierde el estado al reiniciar; sin contexto el cliente debe repetir información. |
| **D5. Aprobación humana** | Un asesor aprueba o rechaza reclamos de pedidos superiores a S/ 500 antes del registro. Mantiene el control exigido por el caso. | La aprobación automática no cumple la regla; derivar todo fuera del agente pierde continuidad y aumenta el trabajo manual. |
| **D6. Protección y reglas** | Guardrails de entrada y salida más validaciones en la API. Cada capa cubre riesgos distintos de comunicación y datos. | Solo guardrails deja reglas de datos en manos del agente; solo API no controla todo lo que se comunica en el chat. |
| **D7. Ejecución y supervisión** | Dos contenedores, `agente` y `api-negocio`, y trazas sin datos sensibles. Facilita separar servicios e investigar fallos. | Un contenedor acopla los servicios; más contenedores añaden operación para esta v1. |

## 6. Datos e integraciones

| Recurso | En el caso sintético | Equivalente posible en una empresa real |
|---|---|---|
| Productos | Tabla `productos`: identificador, nombre, categoría, precio y stock; ocho productos, dos agotados. | Catálogo y sistema de inventario con precios y disponibilidad vigentes. |
| Pedidos | Tabla `pedidos`: identificador, correo, producto, cantidad, estado y fechas; cinco pedidos de clientes inventados. | Sistema de gestión de pedidos y, posiblemente, integración con operadores de envío. |
| Reclamos | Tabla `reclamos`: identificador, pedido, motivo y fecha de creación; contiene dos reclamos sintéticos iniciales. | Sistema de atención o gestión de casos con sus estados y responsables. |
| Políticas | Cuatro documentos sintéticos Markdown de envíos, devoluciones, garantía y pagos. | Documentación oficial, vigente y controlada por los responsables del negocio. |
| Herramientas | Implementadas: `buscar_producto(texto)`, `consultar_pedido(pedido_id, email)` y `consultar_reclamo(reclamo_id, email)`, mediante acceso SQL directo a `data/negocio.db`. El registro mediante herramienta queda pendiente. | Integraciones autorizadas con catálogo, pedidos y gestión de casos. |
| API de negocio | Propuesta: `POST /reclamos` verificará que exista el pedido, que corresponda al correo y que el motivo tenga entre 5 y 500 caracteres. La aprobación humana corresponde a pedidos superiores a S/ 500. La API aún no está implementada. | API empresarial que haga cumplir las reglas y controle la identidad y autorización con mecanismos apropiados. |
| Sesión de chat | `chat.py` usa `SQLiteSession` del SDK con el identificador `terminal` y almacena la conversación en `data/conversaciones.db`. | Almacenamiento de sesiones por usuario con acceso y retención controlados. |
| Modelo de lenguaje | LLM configurable centralmente en `agente/config.py`; variables cargadas desde `.env`. | Servicio de modelos aprobado por la empresa y sujeto a sus condiciones de tratamiento de datos. |
| Aprobación | Un asesor decide mediante consola o `/asesor/reclamos`; la implementación está por definir. | Bandeja de trabajo integrada con la identidad y los permisos de los asesores. |
| Trazas | Registro propuesto para revisar ejecuciones, evaluación y costo, sin datos sensibles. | Plataforma de observabilidad con controles de acceso y retención definidos por la empresa. |

La coincidencia entre correo y pedido se comprueba en la consulta de datos, pero no autentica al cliente. Antes de un despliegue real se deberá definir una verificación de identidad apropiada. El diseño también debe asegurar que la regla de aprobación no pueda eludirse al invocar directamente la API; el mecanismo concreto está pendiente.

## 7. Pendiente

Pendiente.

## 8. Pendiente

Pendiente.

## 9. Pendiente

Pendiente.

## 10. Preguntas abiertas

1. ¿Qué interfaz de chat y frameworks se usarán para las API?
2. ¿Dónde se alojarán la base de datos, las sesiones y los checkpoints de LangGraph, y cuánto tiempo se conservarán?
3. ¿Cómo se identificará y autorizará al asesor, y cómo se asociará su decisión con el reclamo pendiente?
4. ¿Cómo verificará la API que existe una aprobación válida para un pedido superior a S/ 500, incluso si recibe una llamada directa?
5. ¿Qué ocurrirá si un asesor rechaza un reclamo o no responde, y cómo se notificará al cliente?
6. ¿Qué criterio de suficiencia se usará para RAG y cómo se evaluará la calidad de la recuperación?
7. ¿Qué modelo y configuración permitirán cumplir el objetivo de menos de US$ 0,01 por conversación?
8. ¿Qué datos incluirán las trazas, cómo se protegerán y cuánto tiempo se conservarán?
9. ¿Qué mecanismo de identidad se adoptaría para clientes reales, más allá de la coincidencia del correo?
10. ¿Cómo se ejecutarán las 12 evaluaciones, se medirá el mínimo de 80 % de aprobación y se verificará que las pruebas de ataque no expongan datos ajenos?
