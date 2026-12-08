"""Prova del primer agent des de la terminal.

Executa-ho des de la carpeta principal del projecte:
    python -m scripts.chat_tutor

Ordres:
    /nou    comença una conversa nova
    /sortir tanca el programa
"""

import config
from agents import tutor
from core import ollama_client


def main() -> None:
    # --- 1. Comprovacions inicials ---
    # Abans de començar, mirem que Ollama estigui obert...
    if not ollama_client.is_available():
        print("No es pot connectar amb Ollama. Obre l'aplicació i torna-ho a provar.")
        return

    # ...i que el model configurat estigui instal·lat.
    models = ollama_client.list_models()
    if config.MODEL not in models:
        print(f"El model '{config.MODEL}' no està instal·lat.")
        print(f"Models disponibles: {', '.join(models) or 'cap'}")
        return

    # --- 2. Creem l'agent i mostrem la benvinguda ---
    agent = tutor.create()
    print(f"{agent.info.name} ({config.MODEL})")
    print("Escriu la teva pregunta. /nou per començar de nou, /sortir per acabar.\n")

    # --- 3. Bucle de conversa ---
    # while True es repeteix fins que l'usuari escriu /sortir (break).
    while True:
        question = input("Tu: ").strip()  # strip() treu espais sobrants

        # Ordres especials
        if not question:
            continue          # línia buida: tornem a preguntar
        if question == "/sortir":
            break             # sortim del bucle
        if question == "/nou":
            agent.reset()
            print("(conversa nova)\n")
            continue

        # Enviem la pregunta a l'agent. Si falla, mostrem l'error i seguim.
        print("(pensant...)")
        try:
            result = agent.ask(question)
        except ollama_client.OllamaError as error:
            print(f"Error: {error}\n")
            continue

        # Mostrem la resposta i les dades de rendiment.
        # :.1f vol dir "número amb 1 decimal".
        print(f"\n{agent.info.name}: {result.content}")
        print(
            f"[{result.total_seconds:.1f} s · {result.output_tokens} tokens · "
            f"{result.tokens_per_second:.1f} tokens/s]\n"
        )


# Aquesta línia fa que main() s'executi només quan llancem aquest fitxer
# directament, i no quan un altre fitxer l'importa.
if __name__ == "__main__":
    main()
