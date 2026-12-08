"""Comunicació amb Ollama.

És l'única part del programa que parla amb Ollama. La resta de components
(agents, orquestrador, interfície) passen sempre per aquí. Si algun dia
canviem de motor, només caldrà modificar aquest fitxer.

Ollama funciona com un petit servidor web a l'ordinador (http://localhost:11434).
Per parlar-hi, li enviem peticions HTTP amb la biblioteca `requests`.
"""

# --- Importacions ---
# dataclass: forma ràpida de crear classes que només guarden dades.
from dataclasses import dataclass

# requests: biblioteca per fer peticions HTTP (la instal·lem amb pip).
import requests

# config: el nostre fitxer de configuració (model, límits, etc.).
import config


# --- Error propi ---
# Creem un tipus d'error específic perquè la resta del programa pugui
# distingir "Ollama ha fallat" d'altres errors, i mostrar un missatge clar.
class OllamaError(Exception):
    """Error en la comunicació amb Ollama, amb un missatge comprensible."""


# --- Resultat d'una crida ---
# Agrupa la resposta del model i les dades de rendiment. Aquestes dades
# (temps i tokens) són les que farem servir a les proves de la memòria.
@dataclass
class ChatResult:
    """Resposta del model i dades de rendiment de la crida."""

    content: str               # text de la resposta
    total_seconds: float       # temps total de la crida
    prompt_tokens: int         # tokens que ha llegit (la pregunta + el context)
    output_tokens: int         # tokens que ha escrit (la resposta)
    generation_seconds: float  # temps només d'escriure la resposta

    # @property permet usar-ho com un atribut (result.tokens_per_second)
    # encara que es calcula cada vegada.
    @property
    def tokens_per_second(self) -> float:
        """Velocitat d'escriptura (equival a l'eval rate d'Ollama)."""
        if self.generation_seconds == 0:  # evita dividir per zero
            return 0.0
        return self.output_tokens / self.generation_seconds


# --- Comprovar si Ollama està obert ---
def is_available() -> bool:
    """Retorna True si el servidor d'Ollama respon."""
    try:
        # /api/tags és l'adreça d'Ollama que llista els models.
        # Si respon amb el codi 200 ("tot correcte"), Ollama està en marxa.
        response = requests.get(f"{config.OLLAMA_URL}/api/tags", timeout=5)
        return response.status_code == 200
    except requests.RequestException:
        # Qualsevol error de connexió vol dir que Ollama no està obert.
        return False


# --- Llistar els models instal·lats ---
def list_models() -> list[str]:
    """Retorna els noms dels models instal·lats a Ollama."""
    try:
        response = requests.get(f"{config.OLLAMA_URL}/api/tags", timeout=5)
        response.raise_for_status()  # llança un error si el codi no és 200
    except requests.RequestException as error:
        raise OllamaError(
            "No es pot connectar amb Ollama. Comprova que l'aplicació està oberta."
        ) from error
    # La resposta és un JSON amb una llista "models". Ens quedem amb els noms.
    return [model["name"] for model in response.json().get("models", [])]


# --- Descarregar un model de la memòria ---
def unload_model(model: str) -> None:
    """Treu un model de la RAM. Ollama ho fa si rep keep_alive = 0."""
    try:
        requests.post(
            f"{config.OLLAMA_URL}/api/generate",
            json={"model": model, "keep_alive": 0},
            timeout=30,
        )
    except requests.RequestException:
        pass  # si falla, no és greu: Ollama el descarregarà sol més tard


# --- Enviar una conversa al model ---
def chat(
    messages: list[dict],
    model: str = config.MODEL,
    think: bool = config.THINK,
    response_format: dict | str | None = None,
    options: dict | None = None,
) -> ChatResult:
    """Envia una conversa al model i retorna la resposta.

    messages: llista de missatges amb el format d'Ollama, per exemple
        [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
    response_format: esquema JSON per obligar el model a respondre amb aquell
        format (s'usarà per a l'orquestrador). None = text lliure.
    options: paràmetres de generació que substitueixen els de config
        (per exemple, una temperatura més baixa per a l'orquestrador).
    """
    # 1. Preparem el paquet de dades que enviarem a Ollama.
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,                    # volem la resposta sencera de cop
        "think": think,                     # pensament ocult activat o no
        "keep_alive": config.KEEP_ALIVE,    # quant temps queda el model carregat
        # Partim de les opcions generals i hi afegim les específiques.
        "options": {**config.GENERATION_OPTIONS, **(options or {})},
    }
    if response_format is not None:
        payload["format"] = response_format

    # 2. Enviem la petició i controlem els errors de connexió.
    try:
        response = requests.post(
            f"{config.OLLAMA_URL}/api/chat",
            json=payload,
            timeout=config.REQUEST_TIMEOUT,
        )
    except requests.ConnectionError as error:
        raise OllamaError(
            "No es pot connectar amb Ollama. Comprova que l'aplicació està oberta."
        ) from error
    except requests.Timeout as error:
        raise OllamaError(
            f"El model no ha respost en {config.REQUEST_TIMEOUT} segons."
        ) from error

    # 3. Revisem el codi de resposta. 404 = el model no existeix.
    if response.status_code == 404:
        raise OllamaError(
            f"El model '{model}' no està instal·lat. Executa: ollama pull {model}"
        )
    if response.status_code != 200:
        raise OllamaError(
            f"Ollama ha retornat un error ({response.status_code}): {response.text[:200]}"
        )

    # 4. Llegim la resposta (en format JSON) i n'extraiem el text.
    data = response.json()
    content = data.get("message", {}).get("content", "").strip()
    if not content:
        raise OllamaError("El model ha retornat una resposta buida.")

    # 5. Retornem el text i les dades de rendiment.
    #    Ollama dona els temps en nanosegons: dividim per 1e9 per passar a segons.
    return ChatResult(
        content=content,
        total_seconds=data.get("total_duration", 0) / 1e9,
        prompt_tokens=data.get("prompt_eval_count", 0),
        output_tokens=data.get("eval_count", 0),
        generation_seconds=data.get("eval_duration", 0) / 1e9,
    )
