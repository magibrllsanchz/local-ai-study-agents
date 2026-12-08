"""Prova del sistema complet (orquestrador + agents) des de la terminal.

Executa-ho des de la carpeta principal del projecte:
    python -m scripts.chat                 (et deixa triar el model)
    python -m scripts.chat gemma3:4b       (fa servir directament aquest model)

Funciona amb qualsevol model instal·lat a Ollama. Si no n'indiques cap,
mostra la llista de models instal·lats i en pots triar un (prement Enter
s'agafa el de config.py, si està instal·lat).

Ordres:
    /nou    comença una conversa nova
    /sortir tanca el programa
"""

import re
import sys

import config
from agents import AVAILABLE_AGENTS
from core import ollama_client
from core.orchestrator import Orchestrator


# --- 1. Text per a la terminal ---
# Les respostes porten icones amb la sintaxi de Streamlit (per exemple
# ":green[:material/check_circle:]"), que la terminal no sap dibuixar.
# Les canviem per símbols de text senzills.
TERMINAL_SYMBOLS = {
    "check_circle": "[✓]",
    "cancel": "[✗]",
    "contrast": "[~]",
    "warning": "[!]",
}


def to_terminal(text: str) -> str:
    """Treu la sintaxi d'icones i colors de Streamlit d'un text."""
    text = re.sub(r":material/([a-z_]+):", lambda m: TERMINAL_SYMBOLS.get(m.group(1), ""), text)
    # ":green[text]" → "text"
    text = re.sub(r":(?:red|green|orange|blue|violet|gray|grey|rainbow|primary)\[(.*?)\]", r"\1", text)
    return text


# --- 2. Missatges d'estat ---
# L'orquestrador avisa d'aquests esdeveniments; aquí els mostrem a la terminal.
def show_event(name: str, data: dict) -> None:
    if name == "planning":
        print("· L'orquestrador està decidint...")
    elif name == "plan":
        agents = ", ".join(AVAILABLE_AGENTS[s["agent"]].INFO.name for s in data["steps"])
        note = " (decisió per defecte)" if data["fallback"] else ""
        print(f"· Agents escollits: {agents}{note}")
        print(f"  Motiu: {data['reason']}")
    elif name == "agent_start":
        info = AVAILABLE_AGENTS[data["agent"]].INFO
        print(f"· {info.name} treballant... ({data['task']})")
    elif name == "agent_done":
        print(f"  fet en {data['seconds']:.1f} s")
    elif name == "agent_error":
        print(f"  error: {data['error']}")


# --- 3. Triar el model ---
def choose_model(installed: list[str]) -> str | None:
    """Retorna el model que farà servir el xat (o None si no n'hi ha cap)."""
    # a) Model indicat a la línia d'ordres.
    if len(sys.argv) > 1:
        model = sys.argv[1]
        if model not in installed:
            print(f"El model '{model}' no està instal·lat. Executa: ollama pull {model}")
            return None
        return model

    if not installed:
        print("Ollama no té cap model instal·lat. Executa, per exemple: ollama pull qwen3.5:4b")
        return None

    # b) Si només n'hi ha un, no cal preguntar.
    default = config.MODEL if config.MODEL in installed else installed[0]
    if len(installed) == 1:
        return default

    # c) Llista numerada; Enter = model per defecte.
    print("Models instal·lats:")
    for number, model in enumerate(installed, start=1):
        mark = "  (per defecte)" if model == default else ""
        print(f"  {number}. {model}{mark}")
    while True:
        answer = input("Tria un número (Enter = per defecte): ").strip()
        if not answer:
            return default
        if answer.isdigit() and 1 <= int(answer) <= len(installed):
            return installed[int(answer) - 1]
        print("Número no vàlid.")


def main() -> None:
    # --- 4. Comprovacions inicials ---
    if not ollama_client.is_available():
        print("No es pot connectar amb Ollama. Obre l'aplicació i torna-ho a provar.")
        return
    model = choose_model(ollama_client.list_models())
    if model is None:
        return

    # --- 5. Creem l'orquestrador (que crea els agents) amb el model triat ---
    orchestrator = Orchestrator(model=model)
    print(f"\nSistema multiagent ({model})")
    print("Escriu la teva petició. /nou per començar de nou, /sortir per acabar.\n")

    # --- 6. Bucle de conversa ---
    while True:
        request = input("Tu: ").strip()
        if not request:
            continue
        if request == "/sortir":
            break
        if request == "/nou":
            orchestrator.reset()
            print("(conversa nova)\n")
            continue

        result = orchestrator.run(request, on_event=show_event)
        print("\n" + to_terminal(result.final_text()))
        print(f"\n[Total: {result.total_seconds:.1f} s · decisió: {result.planning_seconds:.1f} s]\n")


if __name__ == "__main__":
    main()
