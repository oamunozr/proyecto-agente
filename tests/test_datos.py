import sqlite3

from agente import datos


def test_buscar_producto_por_nombre():
    assert datos.buscar_producto("Monitor") == [
        {
            "id": 2,
            "nombre": "Monitor de 24 pulgadas",
            "categoria": "Monitores",
            "precio": 650.0,
            "stock": 5,
        }
    ]


def test_consultar_pedido_del_cliente():
    assert datos.consultar_pedido(1002, "bruno.luna@correo.com") == {
        "id": 1002,
        "email": "bruno.luna@correo.com",
        "producto_id": 2,
        "cantidad": 1,
        "estado": "procesando",
        "fecha_compra": "2026-01-06",
        "entrega_estimada": "2026-01-13",
    }


def test_consultar_reclamo_del_cliente():
    reclamo = datos.consultar_reclamo(1, "ana.sol@correo.com")
    assert reclamo is not None
    assert reclamo["id"] == 1
    assert reclamo["pedido_id"] == 1001
    assert reclamo["motivo"] == "Los audífonos presentan fallas de sonido."
    assert reclamo["creado"]


def test_no_consultar_pedido_de_otra_persona():
    assert datos.consultar_pedido(1002, "ana.sol@correo.com") is None


def test_no_consultar_reclamo_de_otra_persona():
    assert datos.consultar_reclamo(1, "bruno.luna@correo.com") is None


def test_crear_primer_reclamo():
    with sqlite3.connect(datos.DB) as conexion:
        conexion.execute("DELETE FROM reclamos")

    reclamo_id = datos.crear_reclamo(1001, "ana.sol@correo.com", "Producto defectuoso")

    assert reclamo_id == 1
    assert datos.consultar_reclamo(reclamo_id, "ana.sol@correo.com")["motivo"] == (
        "Producto defectuoso"
    )


def test_crear_reclamo_con_datos_iniciales():
    reclamo_id = datos.crear_reclamo(1001, "ana.sol@correo.com", "Producto defectuoso")

    assert reclamo_id == 3
