"""Peces de la interfície que es reutilitzen.

Separem aquí el "com es mostra" perquè app.py quedi curt i fàcil de llegir.
Les icones de l'HTML propi són SVG en línia (ui/icons.py) i cada agent fa
servir el seu color (AgentInfo.color) a tot arreu: barra lateral, progrés
i respostes. Els textos surten de ui/texts.py, en l'idioma escollit.
"""

import html
from functools import lru_cache
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from agents import AVAILABLE_AGENTS, diagrams
from core.languages import LANGUAGES
from ui.flags import flag_url
from ui.icons import svg
from ui.texts import agent_description, agent_name, current_language, t

# Fitxer local de Mermaid (la biblioteca que dibuixa els diagrames).
# Es descarrega una sola vegada amb: python -m scripts.get_mermaid
MERMAID_JS = Path("static/mermaid.min.js")

# Color de l'orquestrador (neutre: no és un especialista).
ORCHESTRATOR_COLOR = "#5f6368"


# --- 1. Peces petites ---
def agent_icon(icon: str, color: str, size: int = 20) -> str:
    """Icona d'un agent dins d'un quadrat arrodonit amb el seu color suau."""
    return f'<span class="agent-icon" style="--agent:{color}">{svg(icon, size)}</span>'


def html_block(markup: str) -> None:
    """Mostra HTML propi. Traiem els salts de línia perquè Markdown no
    confongui les línies sagnades amb blocs de codi."""
    st.markdown(" ".join(line.strip() for line in markup.splitlines()), unsafe_allow_html=True)


# --- 2. Barra lateral ---
def brand() -> None:
    """Logotip i nom de l'aplicació."""
    html_block(f"""
        <div class="brand">
            <span class="logo">{svg("hub", 22)}</span>
            <span class="title">{t("app_name")}</span>
        </div>""")


def _choose_language(language: str) -> None:
    """S'executa en clicar un idioma: el desa i tanca el menú."""
    st.session_state.language = language
    st.session_state.language_menu = False  # False = menú tancat


def language_styles() -> None:
    """CSS de les banderes del selector d'idioma.

    Es genera amb Python perquè depèn de l'idioma actual (la bandera del
    botó). La resta d'estils del selector són a ui/styles.py.
    """
    current = current_language()
    rules = [f".st-key-language_menu button {{ background-image: {flag_url(current)}; }}"]
    for code in LANGUAGES:
        rules.append(f".st-key-language_{code} button::before {{ background-image: {flag_url(code)}; }}")
    # L'idioma actual es marca amb el color d'accent.
    rules.append(f".st-key-language_{current} button[kind] {{ color: var(--accent); background: #e8f0fe; font-weight: 600; }}")
    st.markdown(f"<style>{' '.join(rules)}</style>", unsafe_allow_html=True)


def language_menu() -> None:
    """Selector d'idioma: una bandera petita que, en clicar-la, obre un menú
    amb els tres idiomes.

    És un st.popover (botó que obre una finestreta). El text del botó
    s'amaga i, en lloc seu, el CSS hi posa la bandera de l'idioma actual
    (vegeu language_styles). Les opcions del menú també porten la bandera.
    Amb on_change="rerun" es pot tancar el menú des de Python (_choose_language).
    """
    current = current_language()
    with st.popover(LANGUAGES[current], key="language_menu", help=t("language"), on_change="rerun"):
        for code, name in LANGUAGES.items():
            st.button(
                name,
                key=f"language_{code}",
                type="tertiary",
                width="stretch",
                on_click=_choose_language,
                args=(code,),
            )


def section_title(text: str) -> None:
    html_block(f'<div class="section-title">{html.escape(text)}</div>')


def agent_card(key: str) -> None:
    """Targeta d'un agent: icona amb el seu color, nom i descripció."""
    info = AVAILABLE_AGENTS[key].INFO
    html_block(f"""
        <div class="agent-card" style="--agent:{info.color}">
            {agent_icon(info.icon, info.color)}
            <div><div class="name">{agent_name(key)}</div>
                 <div class="desc">{agent_description(key)}</div></div>
        </div>""")


def connection_status(text: str, color: str) -> None:
    """Punt de color + text (estat de la connexió amb Ollama)."""
    html_block(f'<div class="connection"><span class="dot" style="background:{color}"></span>{text}</div>')


def page_title(icon: str, title: str, subtitle: str) -> None:
    html_block(f"""
        <div class="page-title"><span style="color:var(--accent)">{svg(icon, 26)}</span>
        <div class="title-text">{html.escape(title)}</div></div>
        <div class="page-subtitle">{html.escape(subtitle)}</div>""")


# --- 3. Pantalla d'inici ---
def welcome() -> None:
    html_block(f"""
        <div class="welcome">
            <div class="logo">{svg("hub", 34)}</div>
            <div class="welcome-title">{t("welcome_title")}</div>
            <p>{t("welcome_text")}</p>
        </div>""")


# --- 4. Progrés mentre treballen els agents ---
# Estats possibles de cada fila i la seva icona (el text surt de ui/texts.py).
STATE_ICONS = {
    "waiting": "schedule",
    "working": "progress_activity",
    "done": "check_circle",
    "error": "error",
}


def render_progress(placeholder, rows: list[dict]) -> None:
    """Dibuixa (o redibuixa) la llista d'agents amb el seu estat.

    rows: [{"icon": ..., "color": ..., "label": ..., "state": "waiting"}, ...]
    Es crida cada vegada que l'orquestrador avisa d'un canvi.
    """
    parts = []
    for row in rows:
        state_icon, state_text = STATE_ICONS[row["state"]], t(f"state_{row['state']}")
        spin = "spin" if row["state"] == "working" else ""
        parts.append(f"""
            <div class="progress-row {row['state']}" style="--agent:{row['color']}">
                {agent_icon(row['icon'], row['color'], 18)}
                <span class="label">{html.escape(row['label'])}</span>
                <span class="state {row['state']}">{svg(state_icon, 16, css_class=spin)}{state_text}</span>
            </div>""")
    with placeholder.container():
        html_block(f'<div class="progress">{"".join(parts)}</div>')


# --- 5. Missatge de l'usuari (amb document adjunt, si n'hi ha) ---
def document_summary(document) -> dict | None:
    """Dades del document que cal guardar per tornar a mostrar el missatge.
    No guardem el text sencer: només el nom i si s'ha retallat."""
    if document is None:
        return None
    return {
        "name": document.name,
        "truncated": document.truncated,
        "kept_percent": document.kept_percent,
    }


def render_user_message(message: dict) -> None:
    """Mostra la petició de l'usuari i, a sota, el document adjunt."""
    st.markdown(message["content"])
    doc = message.get("document")
    if doc:
        html_block(f'<span class="attachment">{svg("description", 16)}{html.escape(doc["name"])}</span>')
        if doc["truncated"]:
            # Avís visible: l'agent no ha llegit el document sencer.
            st.warning(t("document_truncated", percent=doc["kept_percent"]), icon=":material/warning:")


# --- 6. Diagrames ---
@lru_cache(maxsize=1)
def _mermaid_source() -> str | None:
    """Llegeix la biblioteca Mermaid una sola vegada (lru_cache la guarda)."""
    if MERMAID_JS.exists():
        return MERMAID_JS.read_text(encoding="utf-8")
    return None


def render_mermaid(code: str) -> None:
    """Dibuixa un diagrama Mermaid sense connectar-se a internet."""
    source = _mermaid_source()
    if source is None:
        # Si encara no s'ha descarregat Mermaid, mostrem el codi.
        st.code(code, language="text")
        st.caption(t("mermaid_missing"))
        return
    # html.escape evita que caràcters com < o > trenquin la pàgina;
    # Mermaid llegeix el text ja descodificat.
    components.html(
        f"""
        <div class="mermaid" style="font-family: 'Segoe UI', Roboto, sans-serif;">{html.escape(code)}</div>
        <script>{source}</script>
        <script>mermaid.initialize({{ startOnLoad: true, theme: "neutral" }});</script>
        """,
        height=480,
        scrolling=True,
    )


# --- 7. Resposta dels agents ---
def render_step(step: dict) -> None:
    """Mostra la resposta d'un agent, amb la seva icona i el seu color."""
    info = AVAILABLE_AGENTS[step["agent"]].INFO
    html_block(f"""
        <div class="agent-label" style="--agent:{info.color}">
            {agent_icon(info.icon, info.color, 16)}{agent_name(step["agent"])}
        </div>""")

    if step.get("error"):
        st.error(t("agent_failed", error=step["error"]), icon=":material/error:")
        return

    content = step["content"]
    if step["agent"] == "diagrams":
        code = diagrams.extract_mermaid(content)
        # Mostrem el text sense el bloc de codi i, a sota, el dibuix.
        text = diagrams.MERMAID_BLOCK.sub("", content).strip()
        if text:
            st.markdown(text)
        if code:
            render_mermaid(code)
        else:
            st.warning(t("invalid_diagram"), icon=":material/warning:")
            st.code(content, language="text")
    else:
        st.markdown(content)


def render_assistant_message(message: dict) -> None:
    """Mostra un missatge complet del sistema (un o diversos agents)."""
    steps = message["steps"]
    for index, step in enumerate(steps):
        if index > 0:
            html_block('<hr class="step-divider">')
        render_step(step)

    # Peu: qui hi ha intervingut (amb el seu color) i quant ha tardat.
    chips = []
    for step in steps:
        info = AVAILABLE_AGENTS[step["agent"]].INFO
        state_icon = "error" if step.get("error") else "check_circle"
        chips.append(f'<span class="chip" style="--agent:{info.color}">{svg(state_icon, 14)}{agent_name(step["agent"])}</span>')
    html_block(f"""
        <div class="answer-footer">{"".join(chips)}
            <span class="time">{message["total_seconds"]:.0f} s</span>
        </div>""")
