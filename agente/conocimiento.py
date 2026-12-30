"""Indexación y búsqueda de las políticas de TecnoTienda."""

import os
from pathlib import Path

import chromadb
from agents import function_tool


RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs" / "politicas"
CHROMA = Path(os.environ.get("NEGOCIO_CHROMA", RAIZ / "data" / "chroma"))
COLECCION = "politicas"


def _trozos(texto: str) -> list[str]:
    partes = texto.split("\n## ")
    titulo = partes[0].strip()
    return [f"{titulo} ## {seccion.strip()}" for seccion in partes[1:]]


def _coleccion(crear=False, embeddings=None):
    cliente = chromadb.PersistentClient(path=str(CHROMA))
    if crear and any(c.name == COLECCION for c in cliente.list_collections()):
        cliente.delete_collection(COLECCION)
    if embeddings is None:
        return cliente.get_or_create_collection(COLECCION)
    return cliente.get_or_create_collection(COLECCION, embedding_function=embeddings)


def indexar(embeddings=None) -> int:
    coleccion = _coleccion(crear=True, embeddings=embeddings)
    ids, documentos, metadatos = [], [], []
    for archivo in sorted(DOCS.glob("*.md")):
        for numero, trozo in enumerate(_trozos(archivo.read_text(encoding="utf-8"))):
            ids.append(f"{archivo.name}-{numero}")
            documentos.append(trozo)
            metadatos.append({"fuente": archivo.name})
    if ids:
        coleccion.add(ids=ids, documents=documentos, metadatas=metadatos)
    return len(ids)


def buscar(pregunta, n=3, embeddings=None) -> list[dict]:
    coleccion = _coleccion(embeddings=embeddings)
    if coleccion.count() == 0:
        return []
    resultados = coleccion.query(query_texts=[pregunta], n_results=n)
    return [
        {"texto": texto, "fuente": metadata["fuente"], "distancia": round(distancia, 3)}
        for texto, metadata, distancia in zip(
            resultados["documents"][0],
            resultados["metadatas"][0],
            resultados["distances"][0],
        )
    ]


@function_tool
def buscar_politicas(pregunta: str) -> str:
    """Busca políticas de envíos, devoluciones, garantía y medios de pago.

    Args:
        pregunta: Consulta del cliente, por ejemplo «¿Hasta cuándo puedo devolver un producto?».
    """
    return "\n\n".join(
        f"[{resultado['fuente']}]\n{resultado['texto']}"
        for resultado in buscar(pregunta)
    )
