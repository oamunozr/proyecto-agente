"""Acceso SQLite a los datos sintéticos de TecnoTienda, sin IA."""

import os
import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(os.environ.get("NEGOCIO_DB") or Path(__file__).resolve().parent.parent / "data" / "negocio.db")


def _conectar() -> sqlite3.Connection:
    conexion = sqlite3.connect(DB)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def buscar_producto(texto: str) -> list[dict]:
    """Busca productos por nombre o categoría."""
    with closing(_conectar()) as conexion:
        filas = conexion.execute(
            """SELECT id, nombre, categoria, precio, stock FROM productos
               WHERE nombre LIKE ? OR categoria LIKE ?""",
            ("%" + texto + "%", "%" + texto + "%"),
        ).fetchall()
    return [dict(fila) for fila in filas]


def consultar_pedido(pedido_id: int, email: str) -> dict | None:
    """Devuelve el pedido únicamente si corresponde al correo indicado."""
    with closing(_conectar()) as conexion:
        fila = conexion.execute(
            "SELECT * FROM pedidos WHERE id = ? AND email = ? COLLATE NOCASE",
            (pedido_id, email),
        ).fetchone()
    return dict(fila) if fila is not None else None


def consultar_reclamo(reclamo_id: int, email: str) -> dict | None:
    """Devuelve el reclamo solo si su pedido corresponde al correo."""
    with closing(_conectar()) as conexion:
        fila = conexion.execute(
            """SELECT r.* FROM reclamos AS r
               JOIN pedidos AS p ON p.id = r.pedido_id
               WHERE r.id = ? AND p.email = ? COLLATE NOCASE""",
            (reclamo_id, email),
        ).fetchone()
    return dict(fila) if fila is not None else None


def crear_reclamo(pedido_id: int, email: str, motivo: str) -> int:
    """Inserta un reclamo para el pedido y correo indicados.

    La API debe validar el motivo y la aprobación humana antes de llamar.
    """
    with closing(_conectar()) as conexion, conexion:
        cursor = conexion.execute(
            """INSERT INTO reclamos (pedido_id, motivo)
               SELECT id, ? FROM pedidos
               WHERE id = ? AND email = ? COLLATE NOCASE""",
            (motivo, pedido_id, email),
        )
        if cursor.rowcount != 1:
            raise ValueError("El pedido no existe o no corresponde al correo indicado")
        return cursor.lastrowid
