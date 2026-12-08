"""Proves automatitzades de l'examinador.

Per a cada tema de la llista:
  1. Demana un examen al sistema complet (orquestrador + examinador).
  2. Simula un estudiant que respon: encerta les preguntes tipus test
     senars i falla les parells. A les obertes, en els temes parells hi
     posa una bona resposta (els punts clau) i en els senars una de dolenta.
     Així sabem quin resultat hauria de sortir.
  3. Guarda les dades a un CSV (temps, notes, errors, si el JSON ha
     sortit vàlid...) i el text complet a un TXT, per revisar a mà si les
     preguntes i les correccions són correctes.

Executa-ho des de la carpeta principal del projecte (tarda uns 10-15 min):
    python -m scripts.run_exam_tests
    python -m scripts.run_exam_tests gemma3:4b      (amb un altre model)
"""

# --- Importacions ---
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

import config
from agents.examiner import LETTERS
from core import ollama_client
from core.orchestrator import Orchestrator

# --- 1. Configuració de les proves ---
# Cinc temes de matèries diferents.
TOPICS = [
    "la fotosíntesi",
    "la Revolució Francesa",
    "les equacions de segon grau",
    "les lleis de Newton",
    "el Modernisme català",
]

# Resposta dolenta per a les preguntes obertes (el model l'hauria de marcar
# com a incorrecta).
BAD_OPEN_ANSWER = "No ho recordo, però crec que no té res a veure amb aquest tema."

# Carpeta on es guarden els resultats (dins del projecte, per poder-los
# pujar a GitHub i fer-los servir a la memòria).
RESULTS_DIR = Path("proves")


# --- 2. Funcions auxiliars ---
def decimal(value: float) -> str:
    """Número amb coma decimal, perquè Excel en català el llegeixi bé."""
    return f"{value:.1f}".replace(".", ",")


def wrong_letter(correct: str) -> str:
    """Retorna una lletra diferent de la correcta (per fallar a posta)."""
    return LETTERS[(LETTERS.index(correct) + 1) % 4]


def simulate_student(examiner, good_open: bool) -> tuple[str, int, str]:
    """Escriu les respostes d'un estudiant simulat.

    Retorna (text de les respostes, tipus test correctes esperades,
    veredicte esperat de les obertes).
    """
    tests, opens = examiner.numbered(examiner.pending_quiz)
    lines, expected_correct = [], 0
    for number, question in tests.items():
        if number % 2 == 1:  # senars: correcta
            lines.append(f"{number}-{question.correct}")
            expected_correct += 1
        else:                # parells: incorrecta
            lines.append(f"{number}-{wrong_letter(question.correct)}")
    for number, question in opens.items():
        lines.append(f"{number}: {question.key_points if good_open else BAD_OPEN_ANSWER}")
    expected_open = ("correcta" if good_open else "incorrecta") if opens else ""
    return "\n".join(lines), expected_correct, expected_open


# --- 3. Prova d'un tema ---
def run_topic(orchestrator: Orchestrator, index: int, topic: str, transcript: list[str]) -> dict:
    """Fa la prova completa d'un tema i retorna una fila per al CSV."""
    orchestrator.reset()  # cada tema comença amb una conversa nova
    examiner = orchestrator.agents["examiner"]
    examiner.last_generation, examiner.last_grading = {}, {}
    row = {"tema": topic, "errors": ""}
    start = time.perf_counter()

    # 3.1 Demanar l'examen
    # En els temes 2 i 4 es demana també una pregunta de desenvolupament;
    # en la resta, el format per defecte (test + resposta curta).
    if index in (1, 3):
        request = f"Fes-me un examen sobre {topic} amb preguntes tipus test i una de desenvolupament"
    else:
        request = f"Fes-me un examen sobre {topic}"
    result = orchestrator.run(request)
    row["agents_peticio"] = "+".join(s.agent for s in result.steps)
    row["decisio_1_s"] = decimal(result.planning_seconds)
    row["generacio_s"] = decimal(sum(s.seconds for s in result.steps))
    transcript += [f"\n{'=' * 70}\nTEMA {index + 1}: {topic}\n{'=' * 70}", f"> {request}", result.final_text()]

    errors = [s.error for s in result.steps if s.error]
    if examiner.pending_quiz is None:
        errors.append("no s'ha generat cap test")
        row["errors"] = " | ".join(errors)
        row["total_s"] = decimal(time.perf_counter() - start)
        return row

    stats = examiner.last_generation
    row["intents_json"] = stats["attempts"]
    row["json_valid_1r_intent"] = "sí" if stats.get("first_json_ok") else "no"
    row["errors_json"] = stats["json_errors"]
    row["repetides_detectades"] = stats["duplicates_found"]
    row["repetides_eliminades"] = stats["duplicates_removed"]
    row["preguntes_test"] = stats["num_test"]
    row["preguntes_obertes"] = stats["num_open"]
    row["tipus_obertes"] = ", ".join(q.kind for q in examiner.pending_quiz.open_questions)

    # Solucions guardades (per revisar a mà al TXT).
    tests, opens = examiner.numbered(examiner.pending_quiz)
    transcript.append("[Solucions guardades] " + ", ".join(f"{n}-{q.correct}" for n, q in tests.items()))
    for n, q in opens.items():
        transcript.append(f"[Punts clau {n}] {q.key_points}")

    # 3.2 Respondre com un estudiant
    good_open = index % 2 == 0
    answers, expected_correct, expected_open = simulate_student(examiner, good_open)
    result = orchestrator.run(answers)
    row["agents_resposta"] = "+".join(s.agent for s in result.steps)
    row["decisio_2_s"] = decimal(result.planning_seconds)
    row["correccio_s"] = decimal(sum(s.seconds for s in result.steps))
    transcript += [f"> {answers}", result.final_text()]
    errors += [s.error for s in result.steps if s.error]

    # 3.3 Comparar amb el resultat esperat
    grading = examiner.last_grading
    row["test_correctes_esperades"] = expected_correct
    if grading:
        row["test_correctes"] = grading["test_correct"]
        row["test_total"] = grading["test_total"]
        verdicts = [v or "sense corregir" for v in grading["open_verdicts"].values()]
        row["oberta_esperat"] = expected_open
        row["oberta_model"] = ", ".join(verdicts)
        row["oberta_encert"] = "" if not verdicts else ("sí" if all(v == expected_open for v in verdicts) else "no")
        row["json_correccio_valid"] = "sí" if grading["review_json_ok"] else "no"
        row["nota"] = decimal(grading["grade"])
        if grading["test_correct"] != expected_correct:
            errors.append("la correcció tipus test no coincideix amb l'esperada")
    else:
        errors.append(f"no s'ha corregit (agents triats: {row['agents_resposta']})")

    row["errors"] = " | ".join(errors)
    row["total_s"] = decimal(time.perf_counter() - start)
    return row


# --- 4. Programa principal ---
COLUMNS = [
    "tema", "agents_peticio", "decisio_1_s", "generacio_s", "intents_json", "json_valid_1r_intent",
    "errors_json", "repetides_detectades", "repetides_eliminades", "preguntes_test", "preguntes_obertes", "tipus_obertes",
    "agents_resposta", "decisio_2_s", "correccio_s", "test_correctes_esperades", "test_correctes",
    "test_total", "oberta_esperat", "oberta_model", "oberta_encert", "json_correccio_valid", "nota",
    "total_s", "errors",
]


def main() -> None:
    model = sys.argv[1] if len(sys.argv) > 1 else config.MODEL
    if not ollama_client.is_available():
        print("No es pot connectar amb Ollama. Obre l'aplicació i torna-ho a provar.")
        return

    # Noms dels fitxers amb la data i l'hora, per no sobreescriure proves anteriors.
    RESULTS_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    safe_model = model.replace(":", "-").replace("/", "-")
    csv_path = RESULTS_DIR / f"examinador_{safe_model}_{stamp}.csv"
    txt_path = RESULTS_DIR / f"examinador_{safe_model}_{stamp}.txt"

    orchestrator = Orchestrator(model=model)
    transcript = [f"Proves de l'examinador · model {model} · {stamp}"]
    rows = []
    for index, topic in enumerate(TOPICS):
        print(f"[{index + 1}/{len(TOPICS)}] {topic}...", flush=True)
        try:
            row = run_topic(orchestrator, index, topic, transcript)
        except Exception as error:  # una prova que peta no atura les altres
            row = {"tema": topic, "errors": f"{type(error).__name__}: {error}"}
        rows.append(row)
        print(f"    nota {row.get('nota', '-')} · {row.get('total_s', '-')} s · errors: {row['errors'] or 'cap'}")

    # utf-8-sig i ";" perquè Excel l'obri bé amb els accents i la coma decimal.
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    txt_path.write_text("\n".join(transcript), encoding="utf-8")
    print(f"\nResultats: {csv_path}\nText complet: {txt_path}")


if __name__ == "__main__":
    main()
