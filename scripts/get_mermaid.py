"""Descarrega la biblioteca Mermaid (per dibuixar diagrames) a static/.

Només cal executar-ho una vegada, amb connexió a internet:
    python -m scripts.get_mermaid

Després, els diagrames es dibuixen sense internet: la interfície fa servir
aquest fitxer local. És l'únic pas del programa que necessita internet.
"""

from pathlib import Path

import requests

URL = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"
DESTINATION = Path("static/mermaid.min.js")


def main() -> None:
    if DESTINATION.exists():
        print(f"Mermaid ja està descarregat ({DESTINATION}).")
        return
    print("Descarregant Mermaid...")
    response = requests.get(URL, timeout=60)
    response.raise_for_status()
    DESTINATION.parent.mkdir(exist_ok=True)
    DESTINATION.write_text(response.text, encoding="utf-8")
    print(f"Fet: {DESTINATION} ({len(response.text) // 1024} KB)")


if __name__ == "__main__":
    main()
