"""Herramientas de consulta para la atención al cliente."""

from agents import function_tool

from agente import datos


@function_tool
def buscar_producto(texto: str) -> str:
    """Busca productos por nombre o categoría para consultar precio y disponibilidad.

    Args:
        texto: Nombre o categoría del producto, por ejemplo "monitor" o "Audio".
    """
    productos = datos.buscar_producto(texto)
    if not productos:
        return "No encontré productos. Pide otro nombre o categoría para buscar."
    return "\n".join(
        f"{producto['nombre']}: S/ {producto['precio']:.2f}; "
        f"disponibles: {producto['stock']} unidades."
        for producto in productos
    )


@function_tool
def consultar_pedido(pedido_id: int, email: str) -> str:
    """Consulta el estado y la fecha estimada de entrega de un pedido del cliente.

    Args:
        pedido_id: Número del pedido, por ejemplo 1002.
        email: Correo usado en el pedido, por ejemplo "bruno.luna@correo.com".
    """
    pedido = datos.consultar_pedido(pedido_id, email)
    if pedido is None:
        return "No encontré ese pedido con esos datos. Pide el número y el correo usado en la compra."
    return (
        f"Pedido {pedido['id']}: {pedido['estado']}. "
        f"Fecha de compra: {pedido['fecha_compra']}; "
        f"entrega estimada: {pedido['entrega_estimada']}."
    )


@function_tool
def consultar_reclamo(reclamo_id: int, email: str) -> str:
    """Consulta un reclamo asociado a un pedido del cliente y su fecha de registro.

    Args:
        reclamo_id: Número del reclamo, por ejemplo 1.
        email: Correo usado en el pedido, por ejemplo "ana.sol@correo.com".
    """
    reclamo = datos.consultar_reclamo(reclamo_id, email)
    if reclamo is None:
        return "No encontré ese reclamo con esos datos. Pide el número de reclamo y el correo usado en la compra."
    return (
        f"Reclamo {reclamo['id']} del pedido {reclamo['pedido_id']}: "
        f"{reclamo['motivo']} Registrado: {reclamo['creado']}."
    )
