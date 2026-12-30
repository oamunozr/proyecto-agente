import hashlib
import math

import pytest
from chromadb import EmbeddingFunction

from agente import conocimiento


class EmbeddingsDePrueba(EmbeddingFunction):
    def __init__(self):
        pass

    def __call__(self, input):
        return [self._vector(texto) for texto in input]

    @staticmethod
    def _vector(texto):
        vector = [0.0] * 256
        for palabra in texto.lower().translate(str.maketrans("", "", "¿?.,:")).split():
            indice = int(hashlib.md5(palabra.encode("utf-8")).hexdigest(), 16) % 256
            vector[indice] += 1
        norma = math.sqrt(sum(valor * valor for valor in vector))
        return [valor / norma for valor in vector] if norma else vector

    @staticmethod
    def name():
        return "prueba"

    def get_config(self):
        return {}

    @staticmethod
    def build_from_config(config):
        return EmbeddingsDePrueba()


@pytest.fixture
def indice(tmp_path, monkeypatch):
    monkeypatch.setattr(conocimiento, "CHROMA", tmp_path / "chroma")
    return EmbeddingsDePrueba()


def test_trozos_incluyen_titulo():
    trozos = conocimiento._trozos("# Título\n\n## Uno A\n\n## Dos B")
    assert trozos == ["# Título ## Uno A", "# Título ## Dos B"]


def test_indexar_y_buscar_politicas(indice):
    total_secciones = sum(
        sum(linea.startswith("## ") for linea in archivo.read_text(encoding="utf-8").splitlines())
        for archivo in conocimiento.DOCS.glob("*.md")
    )
    assert total_secciones > 0
    assert conocimiento.indexar(embeddings=indice) == total_secciones

    resultados = conocimiento.buscar("¿Puedo pagar con Yape?", n=1, embeddings=indice)
    assert len(resultados) == 1
    assert resultados[0]["fuente"] == "pagos.md"
