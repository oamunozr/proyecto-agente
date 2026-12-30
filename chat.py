"""Interfaz de terminal para el asistente de TecnoTienda."""

import asyncio
from pathlib import Path

from agents import Runner, SQLiteSession

from agente.agentes import crear_agente_principal


def mostrar_pasos(resultado):
    """Muestra las herramientas utilizadas y las derivaciones entre agentes."""
    for item in resultado.new_items:
        if item.type == "tool_call_item":
            llamada = item.raw_item
            if isinstance(llamada, dict):
                nombre = llamada.get("name", "desconocida")
                argumentos = llamada.get("arguments", "")
            else:
                nombre = getattr(llamada, "name", "desconocida")
                argumentos = getattr(llamada, "arguments", "")
            print(f"  🔧 {item.agent.name} usa {nombre}({argumentos})")
        elif item.type == "handoff_output_item":
            print(f"  ↪ {item.source_agent.name} deriva a {item.target_agent.name}")


async def main():
    agente = crear_agente_principal()
    Path("data").mkdir(parents=True, exist_ok=True)
    sesion = SQLiteSession("terminal", "data/conversaciones.db")
    print("TecnoTienda · escribe 'salir' para terminar")

    while True:
        texto = input(" Tú: ")
        if texto.strip().lower() in {"salir", "exit"}:
            break
        resultado = await Runner.run(agente, texto, session=sesion, max_turns=8)
        mostrar_pasos(resultado)
        print(f"Agente: {resultado.final_output}")
        uso = resultado.context_wrapper.usage
        print(f"[{uso.requests} llamadas al modelo · {uso.total_tokens} tokens]")


if __name__ == "__main__":
    asyncio.run(main())
