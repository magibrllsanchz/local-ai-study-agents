"""Configuració central del programa.

Tots els valors que es poden ajustar (model, límits, temps d'espera) estan aquí,
perquè no calga buscar-los per diferents fitxers.
"""

# --- Connexió amb Ollama ---
OLLAMA_URL = "http://localhost:11434"
MODEL = "qwen3.5:4b"

# Temps màxim d'espera per a una resposta (en segons). En CPU una resposta
# llarga pot tardar més d'un minut, per això el valor és generós.
REQUEST_TIMEOUT = 300

# Temps que Ollama manté el model carregat a la memòria després d'usar-lo.
# Així no es torna a carregar a cada crida.
KEEP_ALIVE = "30m"

# --- Paràmetres de generació ---
# El pensament (raonament ocult) multiplica el temps de resposta per 10 o més
# en aquest ordinador (mesurat: 2 min 11 s amb pensament i 11 s sense).
THINK = False

GENERATION_OPTIONS = {
    "num_ctx": 4096,      # finestra de context en tokens
    "temperature": 0.6,   # 0 = respostes més previsibles, 1 = més variades
}

# --- Límits de conversa ---
# Nombre màxim de torns (pregunta + resposta) que recorda cada agent.
# Limita el context que s'envia al model i evita que la conversa s'alenteixi.
MAX_HISTORY_TURNS = 6

# --- Orquestrador ---
# Nombre màxim d'agents que pot fer intervenir en una sola petició.
# Evita cadenes llargues que tardarien minuts en aquest ordinador.
MAX_AGENTS_PER_REQUEST = 3

# Temperatura baixa perquè la decisió sigui estable i previsible.
ORCHESTRATOR_OPTIONS = {
    "temperature": 0.1,
    "num_predict": 200,  # límit de tokens: la decisió és curta i així no s'allarga
}

# Quan un agent fa servir el resultat d'un altre (per exemple, l'examinador
# després del tutor), només li passem aquest nombre de caràcters, per no
# omplir el context.
PREVIOUS_RESULT_MAX_CHARS = 1500

# --- Documents adjunts (TXT i PDF) ---
# La finestra de context (num_ctx) és de 4096 tokens i l'han de compartir
# les instruccions de l'agent (~400), el document, la conversa anterior i la
# resposta (fins a ~1000). Per això el document es retalla a uns 2000 tokens.
# Mesurat amb qwen3.5:4b: en català, entre 2,7 i 3,3 caràcters per token
# (menys com més "l·l", accents i símbols). Fem servir el valor prudent.
CHARS_PER_TOKEN = 2.8
DOCUMENT_MAX_CHARS = 6000

# Tokens que es reserven per a la resposta quan es comprova si la petició
# cap a la finestra de context (vegeu core/agent.py).
RESPONSE_RESERVE_TOKENS = 1000

# --- Idioma ---
# Idioma per defecte de la interfície i de les respostes (vegeu core/languages.py).
LANGUAGE = "ca"

# --- Registre d'activitat ---
DATA_DIR = "data"
ACTIVITY_LOG_FILE = "data/activity_log.jsonl"
