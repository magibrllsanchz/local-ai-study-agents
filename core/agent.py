"""Classe base dels agents.

Tots els agents (tutor, examinador, diagrames, corrector i orquestrador)
comparteixen el mateix model. El que els diferencia són les instruccions de
sistema (system prompt) i la conversa que recorden.

Cada agent concret (per exemple agents/tutor.py) crea un objecte d'aquesta
classe amb la seva identitat i les seves instruccions.
"""

# --- Importacions ---
from dataclasses import dataclass

import config
from core import languages, ollama_client
from core.documents import Document


# --- Identitat de l'agent ---
# Dades que la interfície farà servir per mostrar qui està treballant.
@dataclass
class AgentInfo:
    """Identitat de l'agent, pensada per mostrar-la a la interfície."""

    key: str          # identificador intern, per exemple "tutor"
    name: str         # nom visible
    icon: str         # nom d'una icona de Material Symbols, per exemple "school"
    description: str  # descripció breu de la seva funció
    color: str        # color propi de l'agent (es fa servir a tota la interfície)


# --- Avís del document adjunt, en cada idioma ---
DOCUMENT_NOTE = {
    "ca": "L'estudiant ha adjuntat el document «{name}». Fes servir aquest contingut:",
    "es": "El estudiante ha adjuntado el documento «{name}». Usa este contenido:",
    "en": 'The student has attached the document "{name}". Use this content:',
}


# --- L'agent ---
class Agent:
    # __init__ s'executa en crear l'agent: guarda la identitat, les
    # instruccions i una conversa buida.
    def __init__(self, info: AgentInfo, system_prompt: str, translations: dict[str, str] | None = None):
        self.info = info
        self.system_prompt = system_prompt  # instruccions en català
        # Instruccions traduïdes: {"es": "..."}. Per als idiomes que no hi són,
        # s'adapten les catalanes (vegeu core/languages.py).
        self.translations = translations or {}
        # La conversa és una llista de missatges:
        # {"role": "user" o "assistant", "content": "text"}
        self.history: list[dict] = []
        # Idioma en què ha de respondre ("ca", "es" o "en"). El canvia
        # l'orquestrador quan l'usuari tria un altre idioma a la interfície.
        self.language = config.LANGUAGE

    # --- Fer una pregunta a l'agent ---
    def ask(
        self, user_message: str, model: str = config.MODEL, document: Document | None = None
    ) -> ollama_client.ChatResult:
        """Envia un missatge a l'agent i guarda la conversa.

        document: fitxer adjunt (opcional). S'envia al model, però a
        l'historial només se'n guarda el nom, per no omplir el context.
        """
        # 1. Muntem el que rep el model: primer les instruccions de sistema,
        #    després la conversa anterior i, al final, el missatge nou.
        #    El model no recorda res per si sol: cada vegada li hem d'enviar
        #    la conversa sencera.
        messages = self.build_messages(self.system_prompt, user_message, document)

        # 2. Enviem la conversa a Ollama, amb el model escollit.
        result = ollama_client.chat(messages, model=model)

        # 3. Si tot ha anat bé, guardem la pregunta i la resposta.
        #    (Si hi ha error, ollama_client llança OllamaError i no es guarda res.)
        self.remember(user_message, result.content, document)
        return result

    # --- Preparar els missatges per al model ---
    def build_messages(self, system_prompt: str, user_message: str, document: Document | None) -> list[dict]:
        """Instruccions + conversa anterior + missatge nou (amb el document)."""
        # Instruccions de l'idioma escollit: les traduïdes, si n'hi ha, o les
        # catalanes adaptades. En català no canvien gens.
        system_prompt = languages.prompt_for(system_prompt, self.translations, self.language)
        content = user_message
        if document is not None:
            note = DOCUMENT_NOTE.get(self.language, DOCUMENT_NOTE["ca"]).format(name=document.name)
            content += f"\n\n{note}\n<<<\n{document.text}\n>>>"
        # Recordatori d'idioma al final (només s'envia; no es desa a l'historial).
        content += languages.message_reminder(self.language)
        history = self._history_that_fits(system_prompt, content)
        return (
            [{"role": "system", "content": system_prompt}]
            + history
            + [{"role": "user", "content": content}]
        )

    def _history_that_fits(self, system_prompt: str, content: str) -> list[dict]:
        """Retorna la part de la conversa anterior que cap a la finestra de context.

        Si les instruccions, la conversa, el missatge nou i la resposta no hi
        caben, Ollama esborraria el principi (les instruccions!) sense avisar.
        Per evitar-ho, traiem els torns més antics, només per a aquesta crida.
        El càlcul és aproximat: caràcters / caràcters per token.
        """
        budget = config.GENERATION_OPTIONS["num_ctx"] - config.RESPONSE_RESERVE_TOKENS

        def tokens(text: str) -> float:
            return len(text) / config.CHARS_PER_TOKEN

        used = tokens(system_prompt) + tokens(content)
        history = list(self.history)
        while history and used + sum(tokens(m["content"]) for m in history) > budget:
            history = history[2:]  # treu el torn més antic (pregunta + resposta)
        return history

    # --- Guardar la conversa ---
    def remember(self, user_message: str, answer: str, document: Document | None = None) -> None:
        """Guarda un torn a l'historial i el retalla si és massa llarg."""
        if document is not None:
            user_message += f"\n\n[Document adjunt: {document.name}]"
        self.history.append({"role": "user", "content": user_message})
        self.history.append({"role": "assistant", "content": answer})
        self._trim_history()

    # --- Començar de nou ---
    def reset(self) -> None:
        """Esborra la conversa i comença de nou."""
        self.history.clear()

    # --- Limitar la memòria ---
    # El guió baix (_) indica que és un mètode intern de la classe.
    def _trim_history(self) -> None:
        """Conserva només els últims torns per limitar el context."""
        # Cada torn són 2 missatges (pregunta + resposta).
        max_messages = config.MAX_HISTORY_TURNS * 2
        if len(self.history) > max_messages:
            # [-N:] agafa els últims N elements de la llista.
            self.history = self.history[-max_messages:]
