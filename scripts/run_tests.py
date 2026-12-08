"""Bateria de proves automatitzades.

Fa tres coses:
  A. BATERIA COMPLETA: 22 peticions (5 temes x 4 agents + 2 amb document).
     Cada petició es fa dues vegades amb el MATEIX model:
       - sistema multiagent: orquestrador + agents especialitzats;
       - assistent únic: un sol agent amb unes instruccions generals.
     Es guarden els temps, els tokens, els agents escollits i unes
     comprovacions automàtiques (diagrama vàlid, errors detectats...).
  B. ORQUESTRADOR: 9 peticions més on només es mira quins agents tria
     (inclou continuacions de conversa, com "no ho he entès").
  C. Un TXT amb totes les respostes, una al costat de l'altra, per valorar
     a mà la correcció, la claredat i la utilitat (el CSV té columnes buides
     per apuntar-hi les notes).

Totes les peticions són independents: abans de cadascuna es reinicia la
conversa, perquè una resposta no influeixi en la següent.

Executa-ho des de la carpeta principal del projecte (tarda uns 45-60 min):
    python -m scripts.run_tests
    python -m scripts.run_tests gemma3:4b      (amb un altre model)
"""

# --- Importacions ---
import csv
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import config
from agents import diagrams
from core import ollama_client
from core.agent import Agent, AgentInfo
from core.documents import load_document
from core.orchestrator import Orchestrator

# Carpeta on es desen els resultats.
RESULTS_DIR = Path("proves")
# Documents de prova (apunts en TXT i PDF), al costat d'aquest script.
DOCS_DIR = Path("scripts/documents")

# =====================================================================
# 1. L'ASSISTENT ÚNIC (per comparar)
# =====================================================================
# Té les mateixes capacitats que els quatre agents junts, resumides en unes
# sole instruccions. Així la comparació mesura l'efecte d'especialitzar i
# orquestrar, no el fet d'haver donat més o menys instruccions.
SINGLE_PROMPT = """Ets un assistent d'estudi per a estudiants.

Pots fer quatre tipus de tasques, segons el que et demanin:
- Explicar conceptes i resoldre dubtes, pas a pas i amb exemples (màxim 250 paraules si no et demanen més).
- Crear preguntes per practicar (tipus test amb opcions a, b, c, d, i preguntes obertes) i corregir les respostes. No donis les solucions fins que l'estudiant respongui.
- Fer esquemes: escriu un bloc de codi Mermaid entre ```mermaid i ```, que comenci amb "flowchart TD", amb nodes curts com A[Text] i fletxes A --> B.
- Revisar textos: assenyala els errors d'ortografia, gramàtica i redacció i proposa'n la correcció.

Respon sempre en català correcte. Si no estàs segur d'una dada, digues-ho. No inventis informació."""


def create_single_assistant() -> Agent:
    info = AgentInfo(key="single", name="Assistent únic", icon="person", description="", color="#5f6368")
    return Agent(info, SINGLE_PROMPT)


# =====================================================================
# 2. LES PETICIONS
# =====================================================================
# Textos amb errors posats a propòsit per a l'agent corrector. La llista
# "fixes" conté la forma correcta de cada error: si apareix a la resposta,
# comptem que l'error s'ha detectat (comprovació aproximada).
CORRECTOR_TEXTS = {
    "fotosíntesi": (
        "La fotosintesi es un procés molt important per a les plantes. Gracies a la llum del sol, "
        "les plantes transformen l'aigua i el diòxid de carboni en glucosa, i alliberen oxígen a "
        "l'atmòsfera. Aquest procés té lloc als cloroplasts, que contenen clorofil·la.",
        ["fotosíntesi", "gràcies", "oxigen", "atmosfera"],
    ),
    "revolució": (
        "La Revolució Francesa va començar l'any 1789 amb la presa de la Bastilla. El poble estava "
        "cansat dels previlegis de la noblesa i del clero. Els revolucionaris van aprovar la "
        "Declaració dels Drets del Home i del Ciutadà. Despres, el rei Lluís XVI va ser guillotinat.",
        ["privilegis", "clergat", "de l'home", "després"],
    ),
    "equacions": (
        "Una equacio de segon grau te la forma ax² + bx + c = 0. Per resoldre-la, s'utilitza la "
        "formula general. Si el que hi ha dins de l'arrel es negatiu, no hi ha solucions reals, i "
        "si es zero, nomes hi ha una solució.",
        ["equació", "fórmula", "només"],
    ),
    "newton": (
        "La primera llei de Newton diu que un cos continua en repos o es mou en línia recta amb "
        "velocitat constant si no hi actua cap força. La segona llei relaciona la força amb la masa "
        "i l'acceleració. La tercera diu que a tota acció li correspon una reaccio igual i de sentit "
        "contrari. Aquestes lleis expliquen el movimient dels cossos.",
        ["repòs", "massa", "reacció", "moviment"],
    ),
    "modernisme": (
        "El Modernisme català va ser un moviment artístic de finals del segle XIX i principis del XX. "
        "Els arquitectes mes coneguts son Antoni Gaudí, que va dissenyar la Sagrada Familia, i Lluís "
        "Domènech i Muntaner. Els modernistes s'inspiraven en la naturalesa i utilitsaven formes corbes.",
        ["família", "montaner", "utilitzaven"],
    ),
}

# Cada petició: (tema, tipus, text, document o None, agents esperats).
# Els agents esperats s'han decidit abans d'executar les proves.
REQUESTS = [
    # --- Tema 1: Biologia ---
    ("fotosíntesi", "explicar", "Explica'm com funciona la fotosíntesi", None, ["tutor"]),
    ("fotosíntesi", "preguntes", "Fes-me 3 preguntes tipus test sobre la fotosíntesi", None, ["examiner"]),
    ("fotosíntesi", "esquema", "Fes-me un esquema de la fotosíntesi", None, ["diagrams"]),
    ("fotosíntesi", "revisar", "Revisa aquest text: " + CORRECTOR_TEXTS["fotosíntesi"][0], None, ["corrector"]),
    # --- Tema 2: Història ---
    ("revolució", "explicar", "Per què va començar la Revolució Francesa?", None, ["tutor"]),
    ("revolució", "preparar examen", "Vull preparar l'examen de la Revolució Francesa", None, ["tutor", "examiner"]),
    ("revolució", "esquema", "Fes-me un mapa conceptual de les etapes de la Revolució Francesa", None, ["diagrams"]),
    ("revolució", "revisar", "Corregeix-me aquest paràgraf: " + CORRECTOR_TEXTS["revolució"][0], None, ["corrector"]),
    # --- Tema 3: Matemàtiques ---
    ("equacions", "explicar", "No entenc com es resol una equació de segon grau, m'ho expliques amb un exemple?", None, ["tutor"]),
    ("equacions", "preguntes", "Posa'm 2 exercicis sobre equacions de segon grau perquè practiqui", None, ["examiner"]),
    ("equacions", "esquema", "Fes un diagrama amb els passos per resoldre una equació de segon grau", None, ["diagrams"]),
    ("equacions", "revisar", "Revisa l'ortografia d'aquest text: " + CORRECTOR_TEXTS["equacions"][0], None, ["corrector"]),
    # --- Tema 4: Física ---
    ("newton", "explicar", "Quina diferència hi ha entre la massa i el pes?", None, ["tutor"]),
    ("newton", "preguntes", "Fes-me un examen sobre les lleis de Newton", None, ["examiner"]),
    ("newton", "esquema", "Esquema de les tres lleis de Newton", None, ["diagrams"]),
    ("newton", "revisar", "Revisa aquest text i digues-me què he de millorar: " + CORRECTOR_TEXTS["newton"][0], None, ["corrector"]),
    # --- Tema 5: Literatura i art ---
    ("modernisme", "explicar", "Explica'm les característiques del Modernisme català", None, ["tutor"]),
    ("modernisme", "preguntes", "Fes-me preguntes sobre el Modernisme català", None, ["examiner"]),
    ("modernisme", "esquema", "Fes-me un esquema del Modernisme català amb els principals autors", None, ["diagrams"]),
    ("modernisme", "revisar", "Revisa aquest text: " + CORRECTOR_TEXTS["modernisme"][0], None, ["corrector"]),
    # --- Amb document adjunt ---
    ("cèl·lula (TXT)", "preguntes", "Fes-me preguntes sobre aquests apunts", "apunts_cellula.txt", ["examiner"]),
    ("revolució (PDF)", "esquema", "Fes-me un esquema d'aquests apunts", "apunts_revolucio_francesa.pdf", ["diagrams"]),
]

# Proves només de l'orquestrador: (últim agent, petició anterior, petició, agents esperats).
ROUTING_CASES = [
    ("tutor", "Què és la mitosi?", "No ho he entès, m'ho pots explicar d'una altra manera?", ["tutor"]),
    ("examiner", "Fes-me 3 preguntes sobre la mitosi", "1-a, 2-c, 3-b", ["examiner"]),
    ("diagrams", "Fes-me un esquema de la cèl·lula", "Afegeix-hi els orgànuls que falten", ["diagrams"]),
    ("corrector", "Revisa aquest text: ...", "I ara revisa aquest altre: Els alumnes va anar a la excursió.", ["corrector"]),
    (None, None, "Què és un nombre primer?", ["tutor"]),
    (None, None, "Resumeix-me en un esquema la Guerra Civil espanyola", ["diagrams"]),
    (None, None, "Quina nota li posaries a aquesta redacció? El meu estiu va ser molt divertit...", ["corrector"]),
    (None, None, "Explica'm la mitosi i després fes-me unes preguntes", ["tutor", "examiner"]),
    (None, None, "Pregunta'm el vocabulari d'anglès del tema 3", ["examiner"]),
]


# =====================================================================
# 3. COMPROVACIONS AUTOMÀTIQUES
# =====================================================================
def decimal(value: float) -> str:
    """Número amb coma decimal, perquè Excel en català el llegeixi bé."""
    return f"{value:.1f}".replace(".", ",")


def count_questions(text: str) -> int:
    """Compta les línies que semblen preguntes numerades ("1. ...", "**2)** ...")."""
    return len(re.findall(r"^\s*(?:#+\s*)?\**\s*(?:Pregunta\s+)?\d{1,2}\s*[.):]", text, re.MULTILINE | re.IGNORECASE))


def fixes_found(text: str, fixes: list[str]) -> str:
    """Quantes correccions esperades apareixen a la resposta (k/n)."""
    # El model sovint escriu l'apòstrof tipogràfic (’): el normalitzem.
    lower = text.lower().replace("’", "'")
    return f"{sum(1 for fix in fixes if fix in lower)}/{len(fixes)}"


def checks(kind: str, topic: str, text: str, examiner_stats: dict | None) -> dict:
    """Comprovacions que depenen del tipus de petició."""
    result = {}
    if kind == "esquema":
        result["diagrama_valid"] = "sí" if diagrams.extract_mermaid(text) else "no"
    if kind in ("preguntes", "preparar examen"):
        # Si ho ha fet l'examinador, en sabem el nombre exacte de preguntes.
        if examiner_stats:
            result["preguntes"] = examiner_stats.get("num_test", 0) + examiner_stats.get("num_open", 0)
        else:
            result["preguntes"] = count_questions(text)
    if kind == "revisar":
        key = next(k for k in CORRECTOR_TEXTS if k in topic)
        result["errors_detectats"] = fixes_found(text, CORRECTOR_TEXTS[key][1])
    return result


def words(text: str) -> int:
    return len(text.split())


# =====================================================================
# 4. EXECUCIÓ
# =====================================================================
def run_battery(model: str, transcript: list[str]) -> list[dict]:
    orchestrator = Orchestrator(model=model)
    single = create_single_assistant()
    rows = []
    for number, (topic, kind, text, doc_name, expected) in enumerate(REQUESTS, start=1):
        print(f"[{number}/{len(REQUESTS)}] {topic} · {kind}", flush=True)
        document = None
        if doc_name:
            path = DOCS_DIR / doc_name
            document = load_document(doc_name, path.read_bytes())
        row = {
            "id": number, "tema": topic, "tipus": kind, "peticio": text[:80],
            "document": "" if document is None else f"{doc_name} ({'retallat' if document.truncated else 'sencer'})",
            "agents_esperats": "+".join(expected),
        }

        # --- Sistema multiagent ---
        orchestrator.reset()
        examiner = orchestrator.agents["examiner"]
        examiner.last_generation = {}
        try:
            result = orchestrator.run(text, document=document)
            chosen = [s.agent for s in result.steps]
            content = result.final_text()
            row.update({
                "agents_triats": "+".join(chosen),
                "tria_correcta": "sí" if chosen == expected else ("ordre" if sorted(chosen) == sorted(expected) else "no"),
                "decisio_per_defecte": "sí" if result.fallback else "no",
                "multi_decisio_s": decimal(result.planning_seconds),
                # Temps dels agents sense la decisió (per veure què hi afegeix l'orquestrador)
                "multi_agents_s": decimal(sum(s.seconds for s in result.steps)),
                "multi_total_s": decimal(result.total_seconds),
                "multi_tokens_sortida": sum(s.output_tokens for s in result.steps),
                "multi_paraules": words(content),
                "multi_error": " | ".join(s.error for s in result.steps if s.error),
            })
            stats = examiner.last_generation if "examiner" in chosen else None
            row.update({f"multi_{k}": v for k, v in checks(kind, topic, content, stats).items()})
        except Exception as error:  # una prova que falla no atura les altres
            content = ""
            row["multi_error"] = f"{type(error).__name__}: {error}"

        # --- Assistent únic (mateix model, sense orquestrador) ---
        single.reset()
        try:
            start = time.perf_counter()
            answer = single.ask(text, model=model, document=document)
            row.update({
                "unic_total_s": decimal(time.perf_counter() - start),
                "unic_tokens_sortida": answer.output_tokens,
                "unic_paraules": words(answer.content),
                "unic_error": "",
            })
            row.update({f"unic_{k}": v for k, v in checks(kind, topic, answer.content, None).items()})
            single_content = answer.content
        except Exception as error:
            single_content = ""
            row["unic_error"] = f"{type(error).__name__}: {error}"

        print(f"    agents: {row.get('agents_triats', '-')} ({row.get('tria_correcta', '-')}) · "
              f"multi {row.get('multi_total_s', '-')} s · únic {row.get('unic_total_s', '-')} s", flush=True)
        transcript += [
            f"\n{'=' * 78}\n#{number} · {topic} · {kind}\n{'=' * 78}",
            f"> {text}" + (f"\n> [document: {row['document']}]" if document else ""),
            f"\n--- MULTIAGENT ({row.get('agents_triats', 'error')}) ---\n{content or row.get('multi_error')}",
            f"\n--- ASSISTENT ÚNIC ---\n{single_content or row.get('unic_error')}",
        ]
        rows.append(row)
    return rows


def run_routing(model: str) -> list[dict]:
    """Només la decisió de l'orquestrador (no s'executen els agents)."""
    orchestrator = Orchestrator(model=model)
    rows = []
    for number, (last_agent, last_request, text, expected) in enumerate(ROUTING_CASES, start=1):
        print(f"[orquestrador {number}/{len(ROUTING_CASES)}] {text[:50]}", flush=True)
        orchestrator.reset()
        # Simulem que abans hi ha hagut una conversa amb aquest agent.
        orchestrator.last_agent, orchestrator.last_request = last_agent, last_request
        plan, fallback, seconds = orchestrator.plan(text)
        chosen = [s.agent for s in plan.steps]
        rows.append({
            "id": number, "context_ultim_agent": last_agent or "", "peticio": text,
            "agents_esperats": "+".join(expected), "agents_triats": "+".join(chosen),
            "tria_correcta": "sí" if chosen == expected else ("ordre" if sorted(chosen) == sorted(expected) else "no"),
            "decisio_per_defecte": "sí" if fallback else "no",
            "decisio_s": decimal(seconds), "motiu": plan.reason,
        })
    return rows


def write_csv(path: Path, rows: list[dict]) -> None:
    """CSV amb ";" i utf-8-sig, perquè Excel l'obri bé amb els accents."""
    columns = []
    for row in rows:  # totes les columnes que surtin en alguna fila, en ordre
        columns += [key for key in row if key not in columns]
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=columns, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


# Columnes buides per a la valoració manual (de 1 a 5).
MANUAL_COLUMNS = ["multi_correccio", "multi_claredat", "multi_utilitat",
                  "unic_correccio", "unic_claredat", "unic_utilitat"]


def main() -> None:
    model = sys.argv[1] if len(sys.argv) > 1 else config.MODEL
    if not ollama_client.is_available():
        print("No es pot connectar amb Ollama. Obre l'aplicació i torna-ho a provar.")
        return
    if model not in ollama_client.list_models():
        print(f"El model '{model}' no està instal·lat. Executa: ollama pull {model}")
        return

    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    safe_model = model.replace(":", "-").replace("/", "-")
    RESULTS_DIR.mkdir(exist_ok=True)

    # Escalfament: carreguem el model a la memòria abans de començar. Si no,
    # la primera petició inclouria el temps de càrrega i la comparació
    # entre sistemes no seria justa.
    print("Carregant el model...", flush=True)
    ollama_client.chat([{"role": "user", "content": "Hola"}], model=model, options={"num_predict": 1})

    start = time.perf_counter()

    transcript = [f"Bateria de proves · model {model} · {stamp}"]
    battery = run_battery(model, transcript)
    for row in battery:
        row.update({column: "" for column in MANUAL_COLUMNS})
    routing = run_routing(model)

    write_csv(RESULTS_DIR / f"bateria_{safe_model}_{stamp}.csv", battery)
    write_csv(RESULTS_DIR / f"orquestrador_{safe_model}_{stamp}.csv", routing)
    (RESULTS_DIR / f"bateria_{safe_model}_{stamp}.txt").write_text("\n".join(transcript), encoding="utf-8")
    minutes = (time.perf_counter() - start) / 60
    print(f"\nFet en {minutes:.0f} min. Resultats a {RESULTS_DIR}/ (bateria_*, orquestrador_*).")


if __name__ == "__main__":
    main()
