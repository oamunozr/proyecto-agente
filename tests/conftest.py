import pytest

from agente import datos
from scripts import crear_db


@pytest.fixture(autouse=True)
def base_temporal(tmp_path, monkeypatch):
    db = tmp_path / "negocio.db"
    monkeypatch.setattr(crear_db, "DB", db)
    monkeypatch.setattr(datos, "DB", db)
    crear_db.crear()
