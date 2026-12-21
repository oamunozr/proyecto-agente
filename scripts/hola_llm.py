"""Envía una pregunta al modelo configurado desde la línea de comandos."""

import argparse

from openai import OpenAI

from agente.config import API_KEY, BASE_URL, MODELO


def main() -> None:
    parser = argparse.ArgumentParser(description="Haz una pregunta al LLM configurado.")
    parser.add_argument("pregunta", help="Pregunta que se enviará al modelo")
    args = parser.parse_args()

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    response = client.chat.completions.create(
        model=MODELO,
        messages=[{"role": "user", "content": args.pregunta}],
    )
    print(response.choices[0].message.content or "")
    if response.usage is not None:
        print(f"Tokens de entrada: {response.usage.prompt_tokens}")
        print(f"Tokens de salida: {response.usage.completion_tokens}")
    else:
        print("Tokens de entrada: no disponibles")
        print("Tokens de salida: no disponibles")


if __name__ == "__main__":
    main()
