"""Crea la base de datos sintética de TecnoTienda."""

import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "data" / "negocio.db"

PRODUCTOS = [
    (1, "Audífonos inalámbricos", "Audio", 129.90, 12),
    (2, "Monitor de 24 pulgadas", "Monitores", 650.00, 5),
    (3, "Teclado inalámbrico", "Accesorios", 89.90, 0),
    (4, "Mouse óptico", "Accesorios", 35.00, 20),
    (5, "Laptop de 14 pulgadas", "Computadoras", 2499.00, 3),
    (6, "Parlante portátil", "Audio", 180.00, 0),
    (7, "Cámara web", "Accesorios", 110.00, 8),
    (8, "Memoria USB de 64 GB", "Almacenamiento", 45.00, 15),
]

PEDIDOS = [
    (1001, "ana.sol@correo.com", 1, 1, "pendiente", "2026-01-05", "2026-01-12"),
    (1002, "bruno.luna@correo.com", 2, 1, "procesando", "2026-01-06", "2026-01-13"),
    (1003, "carla.mar@correo.com", 4, 2, "enviado", "2026-01-07", "2026-01-14"),
    (1004, "ana.sol@correo.com", 5, 1, "entregado", "2026-01-08", "2026-01-15"),
    (1005, "bruno.luna@correo.com", 8, 1, "cancelado", "2026-01-09", "2026-01-16"),
]

RECLAMOS = [
    (1, 1001, "Los audífonos presentan fallas de sonido."),
    (2, 1003, "El pedido llegó con el empaque dañado."),
]


def crear_tablas(conexion: sqlite3.Connection) -> None:
    """Reemplaza las tablas de negocio dentro de una transacción."""
    conexion.executescript("""
        BEGIN;
        DROP TABLE IF EXISTS reclamos;
        DROP TABLE IF EXISTS pedidos;
        DROP TABLE IF EXISTS productos;

        CREATE TABLE productos (
            id INTEGER PRIMARY KEY,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL CHECK (precio >= 0),
            stock INTEGER NOT NULL CHECK (stock >= 0)
        );
        CREATE TABLE pedidos (
            id INTEGER PRIMARY KEY,
            email TEXT NOT NULL,
            producto_id INTEGER NOT NULL REFERENCES productos(id),
            cantidad INTEGER NOT NULL CHECK (cantidad > 0),
            estado TEXT NOT NULL CHECK (estado IN
                ('pendiente', 'procesando', 'enviado', 'entregado', 'cancelado')),
            fecha_compra TEXT NOT NULL,
            entrega_estimada TEXT NOT NULL
        );
        CREATE TABLE reclamos (
            id INTEGER PRIMARY KEY,
            pedido_id INTEGER NOT NULL REFERENCES pedidos(id),
            motivo TEXT NOT NULL CHECK (length(motivo) BETWEEN 5 AND 500),
            creado TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """)


def crear() -> Path:
    """Recrea las tablas y carga los datos sintéticos."""
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB) as conexion:
        conexion.execute("PRAGMA foreign_keys = ON")
        crear_tablas(conexion)
        conexion.executemany("INSERT INTO productos VALUES (?, ?, ?, ?, ?)", PRODUCTOS)
        conexion.executemany("INSERT INTO pedidos VALUES (?, ?, ?, ?, ?, ?, ?)", PEDIDOS)
        conexion.executemany(
            "INSERT INTO reclamos (id, pedido_id, motivo) VALUES (?, ?, ?)", RECLAMOS
        )
    return DB


def main() -> None:
    ruta = crear()
    with sqlite3.connect(ruta) as conexion:
        conteos = {
            tabla: conexion.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
            for tabla in ("productos", "pedidos", "reclamos")
        }
    print(f"Base creada en {ruta}: {conteos}")


if __name__ == "__main__":
    main()
