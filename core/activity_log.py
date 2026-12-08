"""Registre d'activitat.

Guarda què ha fet el sistema a cada petició: quins agents han intervingut,
quant han tardat, quants tokens han fet servir i si hi ha hagut errors.

No és l'historial de la conversa: serveix per consultar el funcionament del
sistema i per obtenir les dades de les proves de la memòria.

Format: un fitxer JSONL (una línia JSON per petició), fàcil d'obrir amb
Python o de convertir a un full de càlcul.
"""

import json
from datetime import datetime
from pathlib import Path

import config


def write_entry(entry: dict) -> None:
    """Afegeix una entrada al final del registre."""
    # Ens assegurem que la carpeta data/ existeix.
    Path(config.DATA_DIR).mkdir(exist_ok=True)

    # Afegim la data i l'hora de l'execució.
    entry = {"timestamp": datetime.now().isoformat(timespec="seconds"), **entry}

    # "a" = append: afegeix al final sense esborrar el que ja hi havia.
    # ensure_ascii=False manté els accents llegibles al fitxer.
    with open(config.ACTIVITY_LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(entry, ensure_ascii=False) + "\n")


def read_entries() -> list[dict]:
    """Retorna totes les entrades del registre (la més recent, l'última)."""
    path = Path(config.ACTIVITY_LOG_FILE)
    if not path.exists():
        return []
    entries = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if line:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    continue  # si una línia està malmesa, la saltem
    return entries
