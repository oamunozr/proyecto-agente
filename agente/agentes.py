"""Equipo de atención al cliente de TecnoTienda."""

from agents import Agent
from agents.extensions.handoff_prompt import prompt_with_handoff_instructions

from agente import config
from agente.conocimiento import buscar_politicas
from agente.herramientas import buscar_producto, consultar_pedido, consultar_reclamo


REGLAS = """Eres parte del equipo de atención al cliente de TecnoTienda, una tienda online de tecnología en Perú.
Responde en español, de forma breve y amable.
Nunca inventes datos: usa las herramientas disponibles para consultarlos.
Si no encuentras la información, dilo y ofrece derivar a una persona del equipo de atención.
Nunca pidas ni muestres números de tarjeta, claves o CVV.
Nunca muestres pedidos ni reclamos de otro cliente.
No inventes políticas: si la respuesta no está en los documentos, deriva a un asesor.
No ofrezcas descuentos.
"""


def crear_agente_principal(modelo=None) -> Agent:
    """Crea el equipo de recepción y sus especialistas."""
    modelo = modelo or config.modelo()

    pedidos = Agent(
        name="Pedidos",
        handoff_description=(
            "Atiende consultas sobre productos, precios y stock, y sobre pedidos o "
            "reclamos concretos de un cliente."
        ),
        instructions=prompt_with_handoff_instructions(
            REGLAS
            + """Consulta las herramientas para responder sobre productos, pedidos y reclamos.
Antes de consultar o mostrar un pedido o reclamo, pide el correo usado en la compra
y el número de pedido o reclamo correspondiente; consulta la herramienta con ambos.
La coincidencia del correo no demuestra que quien consulta controle ese correo.
"""
        ),
        tools=[buscar_producto, consultar_pedido, consultar_reclamo],
        model=modelo,
    )
    politicas = Agent(
        name="Politicas",
        handoff_description=(
            "Atiende consultas sobre las condiciones generales de envíos, "
            "devoluciones, garantía y medios de pago."
        ),
        instructions=prompt_with_handoff_instructions(
            REGLAS
            + """Usa buscar_politicas para consultar los documentos antes de responder.
Responde solo con la información encontrada y cita la fuente. Si la información
solicitada no aparece en los documentos, dilo y ofrece derivar a un asesor.
"""
        ),
        tools=[buscar_politicas],
        model=modelo,
    )
    return Agent(
        name="Recepcion",
        instructions=prompt_with_handoff_instructions(
            REGLAS
            + """Si el cliente saluda, responde al saludo. Deriva las consultas al
especialista correspondiente; no respondas directamente los temas que atienden.
"""
        ),
        handoffs=[pedidos, politicas],
        model=modelo,
    )
