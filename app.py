"""Interfície gràfica de l'aplicació (Streamlit).

Executa-la des de la carpeta principal del projecte:
    streamlit run app.py
(o fes doble clic a iniciar.bat)

S'obre al navegador (http://localhost:8501). Tot funciona a l'ordinador:
no s'envia cap dada a internet.

Com funciona Streamlit: cada vegada que l'usuari fa alguna cosa (escriure,
prémer un botó), el fitxer s'executa de dalt a baix una altra vegada. Per
no perdre la conversa ni els agents, els guardem a st.session_state, que
es conserva entre execucions.

Els textos de la pantalla són a ui/texts.py, en català, castellà i anglès.
"""

import streamlit as st

from agents import AVAILABLE_AGENTS
from core import activity_log, documents, ollama_client
from core.orchestrator import Orchestrator
from ui import components
from ui.styles import CSS
from ui.texts import agent_name, current_language, suggestions, t

# =====================================================================
# 1. CONFIGURACIÓ DE LA PÀGINA
# =====================================================================
# La icona de la pestanya és un PNG local: amb la sintaxi :material/...:
# Streamlit la descarregaria d'internet.
st.set_page_config(page_title="Agents d'estudi", page_icon="ui/favicon.png", layout="centered")
st.markdown(CSS, unsafe_allow_html=True)
components.language_styles()  # banderes del selector d'idioma

# =====================================================================
# 2. ESTAT (es conserva entre execucions)
# =====================================================================
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = Orchestrator()
if "messages" not in st.session_state:
    # Llista de missatges: {"role": "user", "content": ..., "document": ...}
    # o {"role": "assistant", "steps": [...], "total_seconds": ...}
    st.session_state.messages = []

# Els agents responen en l'idioma triat a la interfície (per defecte, català).
st.session_state.orchestrator.set_language(current_language())

# =====================================================================
# 3. BARRA LATERAL
# =====================================================================
with st.sidebar:
    # Logotip a l'esquerra i bandera de l'idioma a la dreta, en una sola fila.
    with st.container(horizontal=True, vertical_alignment="center", key="brand_row"):
        components.brand()
        components.language_menu()
    # Les opcions són claus internes ("chat", "log"); format_func posa el text visible.
    page = st.radio(
        t("section"),
        ["chat", "log"],
        format_func=lambda name: {
            "chat": f":material/chat: {t('page_chat')}",
            "log": f":material/history: {t('page_log')}",
        }[name],
        label_visibility="collapsed",
    )
    if st.button(t("new_chat"), icon=":material/add:", width="stretch"):
        st.session_state.orchestrator.reset()
        st.session_state.messages = []
        st.rerun()

    components.section_title(t("specialists"))
    for key in AVAILABLE_AGENTS:
        components.agent_card(key)

    # Estat de la connexió amb Ollama i selector de model
    components.section_title(t("model"))
    if ollama_client.is_available():
        models = ollama_client.list_models()
        orchestrator = st.session_state.orchestrator
        if models:
            # Si el model per defecte no hi és, triem el primer instal·lat.
            current = orchestrator.model if orchestrator.model in models else models[0]
            chosen = st.selectbox(
                "Model local",
                models,
                index=models.index(current),
                label_visibility="collapsed",
                help=t("model_help"),
            )
            if chosen != orchestrator.model:
                orchestrator.set_model(chosen)
                st.session_state.messages = []
                st.rerun()
            components.connection_status(t("ollama_ok"), "#188038")
        else:
            components.connection_status(t("ollama_no_models"), "#f9ab00")
    else:
        components.connection_status(t("ollama_closed"), "#d93025")

# =====================================================================
# 4. PÀGINA: REGISTRE D'ACTIVITAT
# =====================================================================
if page == "log":
    components.page_title("history", t("page_log"), t("log_subtitle"))
    entries = list(reversed(activity_log.read_entries()))  # més recents primer
    if not entries:
        st.info(t("log_empty"), icon=":material/info:")
    else:
        rows = [
            {
                t("col_date"): e["timestamp"].replace("T", " "),
                t("col_request"): e["request"][:80],
                t("col_document"): (e.get("document") or {}).get("name", ""),
                t("col_model"): e.get("model", ""),
                t("col_agents"): ", ".join(agent_name(s["agent"]) for s in e["steps"]),
                t("col_planning"): e["planning_seconds"],
                t("col_total"): e["total_seconds"],
                t("col_fallback"): t("yes") if e["fallback"] else "",
                t("col_errors"): sum(1 for s in e["steps"] if s["error"]),
            }
            for e in entries
        ]
        st.dataframe(rows, width="stretch", hide_index=True)
    st.stop()  # no mostrem la conversa en aquesta pàgina

# =====================================================================
# 5. PÀGINA: CONVERSA
# =====================================================================
# 5.1 Llegim primer si hi ha una petició nova: escrita a la caixa de text o
# un suggeriment clicat. La caixa de text sempre surt a baix de tot, encara
# que es cridi aquí; la llegim abans perquè, si l'usuari acaba d'escriure,
# no s'ha de mostrar la pantalla d'inici a sobre de la conversa.
submission = st.chat_input(
    t("chat_placeholder"),
    accept_file=True,
    file_type=documents.ACCEPTED_TYPES,
)
# En clicar un suggeriment, on_click en desa el text a "pending_request" i
# Streamlit torna a executar el fitxer.
suggestion = st.session_state.pop("pending_request", None)

# 5.2 Pantalla d'inici amb suggeriments (només si encara no hi ha conversa
# ni cap petició nova).
if not st.session_state.messages and suggestion is None and not submission:
    components.welcome()
    columns = st.columns(2, gap="small")
    for index, (key, text) in enumerate(suggestions()):
        info = AVAILABLE_AGENTS[key].INFO
        # La clau "suggestion_<agent>" permet donar a cada botó el color del seu agent (CSS).
        columns[index % 2].button(
            text,
            icon=f":material/{info.icon}:",
            key=f"suggestion_{key}",
            width="stretch",  # tots els suggeriments igual d'amples
            on_click=st.session_state.update,
            kwargs={"pending_request": text},
        )

# 5.3 Mostrem els missatges anteriors
for message in st.session_state.messages:
    if message["role"] == "user":
        with st.chat_message("user", avatar=":material/person:"):
            components.render_user_message(message)
    else:
        with st.chat_message("assistant", avatar=":material/hub:"):
            components.render_assistant_message(message)

# 5.4 Nova petició: escrita (amb un document opcional) o un suggeriment clicat
request, document = None, None
if submission:
    request = submission.text.strip()
    if submission.files:
        uploaded = submission.files[0]
        try:
            document = documents.load_document(uploaded.name, uploaded.getvalue())
        except documents.DocumentError as error:
            st.error(str(error), icon=":material/error:")
            st.stop()
        # Si només s'adjunta el fitxer, sense text, posem una petició genèrica.
        if not request:
            request = t("default_document_request")
elif suggestion:
    request = suggestion

if request:
    # Mostrem la petició de l'usuari (i el document, si n'hi ha)
    user_message = {"role": "user", "content": request, "document": components.document_summary(document)}
    st.session_state.messages.append(user_message)
    with st.chat_message("user", avatar=":material/person:"):
        components.render_user_message(user_message)

    with st.chat_message("assistant", avatar=":material/hub:"):
        if not ollama_client.is_available():
            st.error(t("ollama_unreachable"), icon=":material/error:")
            st.stop()

        # Progrés en directe: una fila per a l'orquestrador i una per a cada
        # agent escollit, amb el seu estat (en espera, treballant, fet, error).
        placeholder = st.empty()
        rows = [{"key": "orchestrator", "icon": "hub", "color": components.ORCHESTRATOR_COLOR,
                 "label": t("choosing_agents"), "state": "working"}]
        components.render_progress(placeholder, rows)

        def on_event(name: str, data: dict) -> None:
            """Rep els avisos de l'orquestrador i actualitza el progrés."""
            if name == "plan":
                rows[0]["state"] = "done"
                for step in data["steps"]:
                    info = AVAILABLE_AGENTS[step["agent"]].INFO
                    rows.append({"key": step["agent"], "icon": info.icon, "color": info.color,
                                 "label": agent_name(step["agent"]), "state": "waiting"})
            elif name in ("agent_start", "agent_done", "agent_error"):
                state = {"agent_start": "working", "agent_done": "done", "agent_error": "error"}[name]
                for row in rows:
                    if row["key"] == data["agent"]:
                        row["state"] = state
            components.render_progress(placeholder, rows)

        result = st.session_state.orchestrator.run(request, on_event=on_event, document=document)
        placeholder.empty()  # en acabar, el progrés deixa lloc a la resposta

        # Guardem la resposta i la mostrem
        message = {
            "role": "assistant",
            "steps": [vars(step) for step in result.steps],
            "total_seconds": result.total_seconds,
        }
        st.session_state.messages.append(message)
        components.render_assistant_message(message)
