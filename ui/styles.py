"""Estils CSS de la interfície.

Estil net, inspirat en les aplicacions de Google (sense copiar-ne cap):
fons blanc, un sol color d'accent (#1a73e8), molt d'espai, cantonades
arrodonides i animacions discretes. Cada agent té un color propi, que
arriba a l'HTML com a variable CSS (--agent) i es fa servir igual a la
barra lateral, a la caixa d'estat i a les respostes.

Tot és local: la tipografia és la del sistema i les icones són SVG en línia
o la font d'icones que ja porta Streamlit. No es descarrega res d'internet.
"""

CSS = """
<style>
/* ---------- 1. Base: colors, tipografia i amplada ---------- */
:root {
    --accent: #1a73e8;
    --text: #202124;
    --muted: #5f6368;
    --border: #e8eaed;
    --soft: #f8f9fa;
    --radius: 16px;
}
html, body, [class*="css"], .stMarkdown, button, input, textarea {
    font-family: "Segoe UI", Roboto, system-ui, -apple-system, sans-serif;
}
.block-container {
    max-width: 820px;
    padding-top: 3rem;
    padding-bottom: 6rem;
}
h1, h2, h3 { color: var(--text); font-weight: 500; letter-spacing: -0.01em; }
.stMarkdown p, .stMarkdown li { line-height: 1.6; }

/* Animació d'entrada suau (missatges, targetes) */
@keyframes fade-in {
    from { opacity: 0; transform: translateY(4px); }
    to   { opacity: 1; transform: none; }
}
/* Gir de la icona "treballant" */
@keyframes spin { to { transform: rotate(360deg); } }

/* ---------- 2. Barra lateral ---------- */
[data-testid="stSidebar"] { background: var(--soft); border-right: 1px solid var(--border); }
[data-testid="stSidebar"] .block-container { padding-top: 1.5rem; }

/* Fila de dalt: logotip a l'esquerra i bandera de l'idioma a la dreta */
.st-key-brand_row { margin-bottom: 1.1rem; flex-wrap: nowrap; align-items: center; }
.st-key-brand_row > .stElementContainer:first-child { flex: 1; min-height: 38px; }  /* el logotip ocupa l'espai que sobra */
.brand { display: flex; align-items: center; gap: 0.65rem; margin: 0; }
.brand .logo {
    display: grid; place-items: center;
    width: 38px; height: 38px; border-radius: 12px;
    background: #e8f0fe; color: var(--accent);
}
.brand .title { font-size: 1.08rem; font-weight: 600; color: var(--text); white-space: nowrap; }

.section-title {
    font-size: 0.72rem; font-weight: 600; letter-spacing: 0.06em;
    text-transform: uppercase; color: var(--muted);
    margin: 1.3rem 0 0.55rem 0.15rem;
}

/* Targeta d'un agent */
.agent-card {
    display: flex; gap: 0.7rem; align-items: center;
    padding: 0.6rem 0.7rem; margin-bottom: 0.45rem;
    border-radius: 14px; background: #fff; border: 1px solid var(--border);
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.agent-card:hover {
    border-color: color-mix(in srgb, var(--agent) 35%, white);
    box-shadow: 0 1px 3px rgba(60, 64, 67, 0.12);
}
.agent-icon {
    display: grid; place-items: center; flex-shrink: 0;
    width: 34px; height: 34px; border-radius: 10px;
    color: var(--agent);
    background: color-mix(in srgb, var(--agent) 11%, white);
}
.agent-card .name { font-weight: 600; font-size: 0.88rem; color: var(--text); line-height: 1.25; }
.agent-card .desc { font-size: 0.78rem; color: var(--muted); line-height: 1.35; }

/* Selector d'idioma: botó petit amb la bandera de l'idioma actual.
   La imatge de cada bandera la posa components.language_menu(). */
.st-key-language_menu button {
    width: 30px; height: 20px; min-height: 0; padding: 0;
    border-radius: 4px; border: 1px solid rgba(0, 0, 0, 0.12);
    background-size: cover; background-position: center;
    transition: box-shadow 0.15s ease, transform 0.15s ease;
}
.st-key-language_menu button:hover {
    border-color: rgba(0, 0, 0, 0.2);
    box-shadow: 0 1px 4px rgba(60, 64, 67, 0.3);
    transform: translateY(-1px);
}
.st-key-language_menu button > * { display: none; }  /* amaga el text i la fletxa */
/* El menú que s'obre: estret (per defecte Streamlit el fa de 320 px) */
[data-testid="stPopoverBody"]:has(.st-key-language_ca) { min-width: 0; width: 170px; padding: 0.4rem; }
[data-testid="stPopoverBody"]:has(.st-key-language_ca) [data-testid="stVerticalBlock"] { gap: 0.1rem; }
/* Opcions del menú: bandera petita + nom de l'idioma, alineats a l'esquerra */
[class*="st-key-language_"] button[kind="tertiary"] {
    justify-content: flex-start; gap: 0.6rem;
    padding: 0.4rem 0.6rem; border: none; border-radius: 8px;
    color: var(--text); font-weight: 400;
}
[class*="st-key-language_"] button[kind="tertiary"] > div { flex: 1; justify-content: flex-start; }
[class*="st-key-language_"] button[kind="tertiary"]:hover { background: var(--soft); color: var(--text); }
[class*="st-key-language_"] button[kind="tertiary"]::before {
    content: ""; flex-shrink: 0;
    width: 22px; height: 15px; border-radius: 3px;
    background-size: cover; background-position: center;
    box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.12);
}

/* Estat de la connexió amb Ollama */
.connection { display: flex; align-items: center; gap: 0.45rem; font-size: 0.8rem; color: var(--muted); margin-top: 0.4rem; }
.connection .dot { width: 8px; height: 8px; border-radius: 50%; }

/* ---------- 3. Botons ---------- */
.stButton > button {
    border-radius: 999px;
    border: 1px solid var(--border);
    font-weight: 500;
    transition: background 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease;
}
.stButton > button:hover { border-color: #d2e3fc; background: #f6f9fe; }

/* ---------- 4. Pantalla d'inici ---------- */
.welcome { text-align: center; margin: 2.5rem 0 2rem 0; animation: fade-in 0.4s ease; }
.welcome .logo {
    display: inline-grid; place-items: center;
    width: 64px; height: 64px; border-radius: 20px;
    background: #e8f0fe; color: var(--accent); margin-bottom: 1.1rem;
}
.welcome .welcome-title { font-size: 2rem; font-weight: 500; color: var(--text); margin: 0 0 0.5rem 0; letter-spacing: -0.01em; }
.welcome p { color: var(--muted); font-size: 1rem; margin: 0 auto; max-width: 520px; }

/* Suggeriments: targetes clicables (són botons de Streamlit) */
[class*="st-key-suggestion"] button {
    width: 100%; min-height: 76px;
    justify-content: flex-start; text-align: left;
    padding: 0.9rem 1.1rem;
    border-radius: var(--radius);
    background: #fff;
    color: var(--text);
    animation: fade-in 0.4s ease;
}
[class*="st-key-suggestion"] button:hover {
    border-color: color-mix(in srgb, var(--agent) 45%, white);
    background: color-mix(in srgb, var(--agent) 5%, white);
    box-shadow: 0 1px 3px rgba(60, 64, 67, 0.15);
}
/* El text dels botons: alineat a l'esquerra i en diverses línies si cal
   (per defecte Streamlit el centra i el talla amb "...") */
[class*="st-key-suggestion"] button > div,
[class*="st-key-suggestion"] button > div > span { justify-content: flex-start; width: 100%; gap: 0.65rem; }
[class*="st-key-suggestion"] [data-testid="stMarkdownContainer"] {
    white-space: normal; overflow: visible; text-overflow: clip; text-align: left;
}
[class*="st-key-suggestion"] button p { font-size: 0.92rem; line-height: 1.4; white-space: normal; }
[class*="st-key-suggestion"] [data-testid="stIconMaterial"] { color: var(--agent); font-size: 1.3rem; }
.st-key-suggestion_tutor { --agent: #1a73e8; }
.st-key-suggestion_examiner { --agent: #188038; }
.st-key-suggestion_diagrams { --agent: #9334e6; }
.st-key-suggestion_corrector { --agent: #e8710a; }

/* ---------- 5. Missatges ---------- */
[data-testid="stChatMessage"] {
    background: transparent;
    padding: 0.4rem 0;
    gap: 0.9rem;
    animation: fade-in 0.3s ease;
}
/* La petició de l'usuari, en una bombolla gris suau */
[data-testid="stChatMessageContent"][aria-label="Chat message from user"] {
    background: var(--soft);
    border-radius: 18px;
    padding: 0.7rem 1rem;
}
/* Avatars: icona de persona (usuari) i del sistema, en cercles suaus */
[data-testid="stChatMessageAvatarCustom"] {
    border-radius: 50%;
    background: #e8f0fe;
    color: var(--accent);
    border: none;
}

/* Mentre Streamlit torna a executar el fitxer, deixa visibles (esvaïts) els
   elements de l'execució anterior. Els amaguem perquè no surtin repetits. */
[data-stale="true"] { display: none; }

/* Títols dins de les respostes: més petits que els de la pàgina */
[data-testid="stChatMessageContent"] h1 { font-size: 1.3rem !important; font-weight: 600 !important; }
[data-testid="stChatMessageContent"] h2 { font-size: 1.15rem !important; font-weight: 600 !important; }
[data-testid="stChatMessageContent"] h3,
[data-testid="stChatMessageContent"] h4 { font-size: 1.02rem !important; font-weight: 600 !important; }

/* Capçalera de la resposta de cada agent */
.agent-label {
    display: flex; align-items: center; gap: 0.45rem;
    font-size: 0.85rem; font-weight: 600; color: var(--agent);
    margin: 0.2rem 0 0.35rem 0;
}
.agent-label .agent-icon { width: 26px; height: 26px; border-radius: 8px; }
.step-divider { border: none; border-top: 1px solid var(--border); margin: 1.2rem 0; }

/* Document adjunt (sota la petició de l'usuari) */
.attachment {
    display: inline-flex; align-items: center; gap: 0.4rem;
    margin-top: 0.4rem; padding: 0.3rem 0.7rem;
    border-radius: 999px; background: #fff; border: 1px solid var(--border);
    font-size: 0.8rem; color: var(--muted);
}

/* Peu de la resposta: agents que hi han intervingut i temps */
.answer-footer { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem; margin-top: 0.8rem; }
.chip {
    display: inline-flex; align-items: center; gap: 0.3rem;
    padding: 0.18rem 0.6rem; border-radius: 999px;
    font-size: 0.75rem; font-weight: 500;
    color: var(--agent);
    background: color-mix(in srgb, var(--agent) 9%, white);
}
.answer-footer .time { font-size: 0.75rem; color: var(--muted); margin-left: 0.2rem; }

/* ---------- 6. Progrés: qui treballa i en quin estat ---------- */
.progress {
    border: 1px solid var(--border); border-radius: var(--radius);
    padding: 0.4rem 0.9rem; background: #fff;
    animation: fade-in 0.3s ease;
}
.progress-row {
    display: flex; align-items: center; gap: 0.7rem;
    padding: 0.5rem 0;
}
.progress-row + .progress-row { border-top: 1px solid #f1f3f4; }
.progress-row .label { flex: 1; font-size: 0.9rem; color: var(--text); }
.progress-row.waiting .label { color: var(--muted); }
.progress-row.waiting .agent-icon { filter: grayscale(1); opacity: 0.55; }
.state { display: inline-flex; align-items: center; gap: 0.3rem; font-size: 0.8rem; font-weight: 500; }
.state.waiting { color: #80868b; }
.state.working { color: var(--agent); }
.state.done { color: #188038; }
.state.error { color: #d93025; }
.spin { animation: spin 1s linear infinite; }
/* Barra fina animada sota la fila de l'agent que treballa */
.progress-row.working { position: relative; }
.progress-row.working::after {
    content: ""; position: absolute; left: 0; bottom: -1px; height: 2px; width: 30%;
    background: var(--agent); border-radius: 2px;
    animation: slide 1.4s ease-in-out infinite;
}
@keyframes slide {
    0% { left: 0; width: 10%; }
    50% { left: 45%; width: 35%; }
    100% { left: 90%; width: 10%; }
}

/* ---------- 7. Altres ---------- */
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stChatInput"] textarea { font-size: 0.95rem; }
[data-testid="stChatInput"] > div { border-radius: 24px; }
.page-title { display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.3rem; }
.page-title .title-text { font-size: 1.6rem; font-weight: 500; color: var(--text); }
.page-subtitle { color: var(--muted); font-size: 0.9rem; margin-bottom: 1.2rem; }
</style>
"""
