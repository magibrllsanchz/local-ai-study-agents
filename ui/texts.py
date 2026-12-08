"""Textos de la interfície en cada idioma (català, castellà i anglès).

Tots els textos que es veuen a la pantalla són aquí, i no escampats pel
codi. Per fer-los servir:
    t("new_chat")                     -> "Conversa nova" (si l'idioma és el català)
    t("total_seconds", seconds=12)    -> omple els forats {seconds} del text

L'idioma escollit es guarda a st.session_state.language (el canvia el
selector de la bandera, a la barra lateral).
"""

import streamlit as st

import config
from agents import AVAILABLE_AGENTS

# --- 1. Textos generals ---
# Clau -> {idioma: text}
TEXTS = {
    # Barra lateral
    "app_name": {"ca": "Agents d'estudi", "es": "Agentes de estudio", "en": "Study agents"},
    "section": {"ca": "Secció", "es": "Sección", "en": "Section"},
    "page_chat": {"ca": "Conversa", "es": "Conversación", "en": "Chat"},
    "page_log": {"ca": "Registre d'activitat", "es": "Registro de actividad", "en": "Activity log"},
    "new_chat": {"ca": "Conversa nova", "es": "Nueva conversación", "en": "New chat"},
    "specialists": {"ca": "Especialistes", "es": "Especialistas", "en": "Specialists"},
    "model": {"ca": "Model", "es": "Modelo", "en": "Model"},
    "model_help": {
        "ca": "Tots els agents fan servir aquest model. Canviar-lo reinicia la conversa.",
        "es": "Todos los agentes usan este modelo. Cambiarlo reinicia la conversación.",
        "en": "All agents use this model. Changing it starts a new chat.",
    },
    "ollama_ok": {"ca": "Ollama connectat", "es": "Ollama conectado", "en": "Ollama connected"},
    "ollama_no_models": {
        "ca": "Ollama no té cap model instal·lat",
        "es": "Ollama no tiene ningún modelo instalado",
        "en": "Ollama has no models installed",
    },
    "ollama_closed": {"ca": "Ollama no està obert", "es": "Ollama no está abierto", "en": "Ollama is not running"},
    "language": {"ca": "Idioma", "es": "Idioma", "en": "Language"},

    # Pàgina del registre d'activitat
    "log_subtitle": {
        "ca": "Totes les peticions processades, amb els agents i els temps.",
        "es": "Todas las peticiones procesadas, con los agentes y los tiempos.",
        "en": "Every request processed, with the agents and the times.",
    },
    "log_empty": {
        "ca": "Encara no hi ha cap petició registrada.",
        "es": "Todavía no hay ninguna petición registrada.",
        "en": "No requests have been logged yet.",
    },
    "col_date": {"ca": "Data", "es": "Fecha", "en": "Date"},
    "col_request": {"ca": "Petició", "es": "Petición", "en": "Request"},
    "col_document": {"ca": "Document", "es": "Documento", "en": "Document"},
    "col_model": {"ca": "Model", "es": "Modelo", "en": "Model"},
    "col_agents": {"ca": "Agents", "es": "Agentes", "en": "Agents"},
    "col_planning": {"ca": "Decisió (s)", "es": "Decisión (s)", "en": "Decision (s)"},
    "col_total": {"ca": "Total (s)", "es": "Total (s)", "en": "Total (s)"},
    "col_fallback": {"ca": "Per defecte", "es": "Por defecto", "en": "Fallback"},
    "col_errors": {"ca": "Errors", "es": "Errores", "en": "Errors"},
    "yes": {"ca": "sí", "es": "sí", "en": "yes"},

    # Pantalla d'inici
    "welcome_title": {
        "ca": "Hola! Què vols estudiar avui?",
        "es": "¡Hola! ¿Qué quieres estudiar hoy?",
        "en": "Hi! What do you want to study today?",
    },
    "welcome_text": {
        "ca": "Demana una explicació, preguntes per practicar, un esquema o la revisió d'un text. "
              "També pots adjuntar els teus apunts en TXT o PDF.",
        "es": "Pide una explicación, preguntas para practicar, un esquema o la revisión de un texto. "
              "También puedes adjuntar tus apuntes en TXT o PDF.",
        "en": "Ask for an explanation, practice questions, a diagram or a review of a text. "
              "You can also attach your notes as TXT or PDF.",
    },

    # Caixa de text
    "chat_placeholder": {
        "ca": "Escriu la teva petició o adjunta uns apunts (TXT o PDF)...",
        "es": "Escribe tu petición o adjunta unos apuntes (TXT o PDF)...",
        "en": "Type your request or attach some notes (TXT or PDF)...",
    },
    "default_document_request": {
        "ca": "Ajuda'm a estudiar aquest document.",
        "es": "Ayúdame a estudiar este documento.",
        "en": "Help me study this document.",
    },
    "document_truncated": {
        "ca": "El document és massa llarg per al model: només se n'ha passat el {percent} % inicial.",
        "es": "El documento es demasiado largo para el modelo: solo se ha pasado el {percent} % inicial.",
        "en": "The document is too long for the model: only the first {percent}% was used.",
    },

    # Progrés i respostes
    "choosing_agents": {
        "ca": "Triant els especialistes",
        "es": "Eligiendo a los especialistas",
        "en": "Choosing the specialists",
    },
    "state_waiting": {"ca": "En espera", "es": "En espera", "en": "Waiting"},
    "state_working": {"ca": "Treballant", "es": "Trabajando", "en": "Working"},
    "state_done": {"ca": "Fet", "es": "Hecho", "en": "Done"},
    "state_error": {"ca": "Error", "es": "Error", "en": "Error"},
    "ollama_unreachable": {
        "ca": "No es pot connectar amb Ollama. Obre l'aplicació i torna-ho a provar.",
        "es": "No se puede conectar con Ollama. Abre la aplicación y vuelve a intentarlo.",
        "en": "Cannot connect to Ollama. Open the application and try again.",
    },
    "agent_failed": {
        "ca": "No s'ha pogut completar: {error}",
        "es": "No se ha podido completar: {error}",
        "en": "Could not be completed: {error}",
    },
    "invalid_diagram": {
        "ca": "L'agent no ha generat un diagrama vàlid.",
        "es": "El agente no ha generado un diagrama válido.",
        "en": "The agent did not produce a valid diagram.",
    },
    "mermaid_missing": {
        "ca": "Per veure el diagrama com a imatge, executa: python -m scripts.get_mermaid",
        "es": "Para ver el diagrama como imagen, ejecuta: python -m scripts.get_mermaid",
        "en": "To see the diagram as an image, run: python -m scripts.get_mermaid",
    },
}

# --- 2. Suggeriments de la pantalla d'inici ---
# Un per agent: (clau de l'agent, petició). La frase del corrector té errors a propòsit.
SUGGESTIONS = {
    "ca": [
        ("tutor", "Explica'm la fotosíntesi pas a pas"),
        ("examiner", "Fes-me 3 preguntes sobre la Revolució Francesa"),
        ("diagrams", "Fes-me un esquema de les parts de la cèl·lula"),
        ("corrector", "Revisa aquest text: «Ahir els alumnes va anar a la excursió.»"),
    ],
    "es": [
        ("tutor", "Explícame la fotosíntesis paso a paso"),
        ("examiner", "Hazme 3 preguntas sobre la Revolución Francesa"),
        ("diagrams", "Hazme un esquema de las partes de la célula"),
        ("corrector", "Revisa este texto: «Ayer los alumnos fue de excursion.»"),
    ],
    "en": [
        ("tutor", "Explain photosynthesis to me step by step"),
        ("examiner", "Give me 3 questions about the French Revolution"),
        ("diagrams", "Make me a diagram of the parts of the cell"),
        ("corrector", "Check this text: “Yesterday the students goes on a trip.”"),
    ],
}

# --- 3. Noms i descripcions dels agents ---
# En català es fan servir els de cada agent (AgentInfo), per no tenir-los repetits.
AGENT_TEXTS = {
    "es": {
        "tutor": ("Tutor didáctico", "Explica conceptos y resuelve dudas paso a paso."),
        "examiner": ("Examinador", "Crea preguntas (tipo test y abiertas) y corrige las respuestas."),
        "diagrams": ("Agente de diagramas", "Convierte contenidos en esquemas visuales."),
        "corrector": ("Agente corrector", "Revisa textos y trabajos y propone mejoras."),
    },
    "en": {
        "tutor": ("Tutor", "Explains concepts and answers questions step by step."),
        "examiner": ("Examiner", "Creates questions (multiple choice and open) and marks the answers."),
        "diagrams": ("Diagram agent", "Turns content into visual diagrams."),
        "corrector": ("Proofreader", "Reviews texts and assignments and suggests improvements."),
    },
}


# --- 4. Funcions per obtenir els textos ---
def current_language() -> str:
    """Idioma escollit a la interfície (per defecte, el de config.py)."""
    return st.session_state.get("language", config.LANGUAGE)


def t(key: str, **values) -> str:
    """Text de la clau indicada en l'idioma actual, amb els forats omplerts."""
    text = TEXTS[key][current_language()]
    return text.format(**values) if values else text


def suggestions() -> list[tuple[str, str]]:
    return SUGGESTIONS[current_language()]


def agent_name(key: str) -> str:
    language = current_language()
    if language in AGENT_TEXTS:
        return AGENT_TEXTS[language][key][0]
    return AVAILABLE_AGENTS[key].INFO.name


def agent_description(key: str) -> str:
    language = current_language()
    if language in AGENT_TEXTS:
        return AGENT_TEXTS[language][key][1]
    return AVAILABLE_AGENTS[key].INFO.description
