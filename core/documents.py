"""Lectura de documents (TXT i PDF).

L'usuari pot adjuntar un fitxer a una petició (per exemple, uns apunts).
Aquí n'extraiem el text i, si és massa llarg, el retallem perquè càpiga a
la finestra de context del model (config.GENERATION_OPTIONS["num_ctx"]).
Si no el retalléssim, Ollama esborraria el principi de la conversa sense
avisar, i l'agent perdria les seves instruccions.

No hi ha RAG (cerca per fragments): el document es passa sencer o retallat.
"""

# --- Importacions ---
import io
import re
from dataclasses import dataclass

from pypdf import PdfReader  # llegeix el text dels PDF (biblioteca externa)

import config

# Tipus de fitxer acceptats (es fan servir també a la interfície).
ACCEPTED_TYPES = ["txt", "pdf"]


# --- Error propi ---
class DocumentError(Exception):
    """El document no s'ha pogut llegir. El missatge es mostra a l'usuari."""


# --- Document llegit ---
@dataclass
class Document:
    name: str            # nom del fitxer
    text: str            # text (ja retallat, si calia)
    original_chars: int  # llargada del text original
    truncated: bool      # True si s'ha retallat

    @property
    def kept_percent(self) -> int:
        """Percentatge del document que es passa a l'agent."""
        if self.original_chars == 0:
            return 100
        return round(len(self.text) / self.original_chars * 100)


# --- 1. Extreure el text ---
def _read_txt(data: bytes) -> str:
    """Llegeix un TXT. Provem les codificacions més habituals a Windows."""
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise DocumentError("No s'ha pogut llegir el fitxer de text.")


def _read_pdf(data: bytes) -> str:
    """Extreu el text de totes les pàgines d'un PDF."""
    try:
        reader = PdfReader(io.BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages]
    except Exception as error:  # pypdf pot llançar molts tipus d'error
        raise DocumentError("No s'ha pogut obrir el PDF. Pot estar malmès o protegit.") from error
    return "\n\n".join(pages)


def _clean(text: str) -> str:
    """Treu espais i salts de línia sobrers (estalvia tokens)."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"[ \t]+", " ", text)        # diversos espais → un
    text = re.sub(r"\n\s*\n+", "\n\n", text)   # diverses línies buides → una
    return text.strip()


# --- 2. Retallar ---
def _truncate(text: str, max_chars: int) -> str:
    """Retalla el text sense deixar una frase a mitges, si es pot."""
    if len(text) <= max_chars:
        return text
    cut = text[:max_chars]
    # Busquem l'últim final de paràgraf o de frase dins del tros retallat,
    # sempre que no ens faci perdre més d'un 20 % del text permès.
    for separator in ("\n\n", ". ", "\n"):
        position = cut.rfind(separator)
        if position > max_chars * 0.8:
            return cut[: position + 1].strip()
    return cut.strip()


# --- 3. Funció principal ---
def load_document(name: str, data: bytes, max_chars: int = config.DOCUMENT_MAX_CHARS) -> Document:
    """Llegeix un fitxer TXT o PDF i en retorna el text, retallat si cal."""
    extension = name.rsplit(".", 1)[-1].lower()
    if extension == "txt":
        text = _read_txt(data)
    elif extension == "pdf":
        text = _read_pdf(data)
    else:
        raise DocumentError("Només es poden adjuntar fitxers TXT o PDF.")

    text = _clean(text)
    if not text:
        # Passa amb els PDF escanejats: són imatges i no tenen text.
        raise DocumentError(
            "El document no té text que es pugui llegir. Si és un PDF escanejat, "
            "caldria passar-lo abans per un programa de reconeixement de text (OCR)."
        )
    short = _truncate(text, max_chars)
    return Document(name=name, text=short, original_chars=len(text), truncated=len(short) < len(text))
