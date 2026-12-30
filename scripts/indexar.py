"""Reconstruye el índice de políticas y comprueba una búsqueda."""

from agente import conocimiento


def main():
    cantidad = conocimiento.indexar()
    print(f"Índice listo: {cantidad} trozos en {conocimiento.CHROMA}")
    resultado = conocimiento.buscar("¿Puedo pagar con Yape?", n=1)[0]
    print(f"Prueba de búsqueda → {resultado['fuente']} (distancia {resultado['distancia']})")


if __name__ == "__main__":
    main()
