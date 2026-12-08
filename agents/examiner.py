"""Examinador.

Crea preguntes per practicar (tipus test i obertes) i corregeix les respostes.

Per què no ho fa tot el model: a les proves, el model va donar per correcta
una resposta tipus test equivocada. Per això la feina es reparteix així:
  1. GENERAR: el model crea les preguntes en JSON (amb un esquema fix).
     De les preguntes tipus test hi indica la lletra correcta; de les
     obertes, els punts clau que hauria de tenir una bona resposta.
     Python ho guarda i comprova que no hi hagi preguntes repetides.
  2. CORREGIR:
     - Tipus test: Python compara les lletres. El model no hi intervé.
     - Obertes: no es poden corregir comparant lletres, així que les
       corregeix el model a partir dels punts clau. Aquesta correcció es
       marca com a ORIENTATIVA.
  3. EXPLICAR: el model explica les preguntes tipus test fallades, sabent
     ja quina és la resposta correcta.

Limitació: la resposta correcta la decideix el model en crear la pregunta.
Si s'equivoca en aquell moment, l'error es manté.
"""

# --- Importacions ---
import re
import unicodedata
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

import config
from core import languages, ollama_client
from core.agent import Agent, AgentInfo
from core.documents import Document

# --- 1. Identitat ---
INFO = AgentInfo(
    key="examiner",
    name="Examinador",
    icon="quiz",         # Material Symbols
    color="#188038",     # verd
    description="Crea preguntes (tipus test i obertes) i corregeix les respostes.",
)

# Lletres de les opcions de cada pregunta tipus test.
LETTERS = ["a", "b", "c", "d"]

# Temperatura baixa per corregir: volem un criteri estable, no creativitat.
GRADING_OPTIONS = {"temperature": 0.2}


# =====================================================================
# 2. FORMAT DE LES PREGUNTES (JSON)
# =====================================================================
# Igual que a l'orquestrador: Pydantic defineix l'estructura, Ollama obliga
# el model a seguir-la i després Pydantic comprova que la compleix.
# Les preguntes tipus test i les obertes van en dues llistes separades,
# perquè cada tipus té camps diferents.
class TestQuestion(BaseModel):
    question: str = Field(description="Enunciat de la pregunta, en català")
    options: list[str] = Field(
        min_length=4, max_length=4,
        description="Les quatre opcions, en ordre a, b, c, d, sense la lletra al davant",
    )
    correct: Literal["a", "b", "c", "d"] = Field(description="Lletra de l'opció correcta")


class OpenQuestion(BaseModel):
    kind: Literal["curta", "desenvolupament"] = Field(
        description="curta: es respon en 1-2 frases; desenvolupament: en un paràgraf"
    )
    question: str = Field(description="Enunciat de la pregunta oberta, en català")
    key_points: str = Field(description="Punts clau que ha de contenir una bona resposta (1-3 frases)")


# Com s'anomena cada tipus de pregunta oberta a les instruccions per al model.
OPEN_KIND_LABELS = {"curta": "resposta curta", "desenvolupament": "desenvolupament"}


class Quiz(BaseModel):
    test_questions: list[TestQuestion] = Field(max_length=10)
    open_questions: list[OpenQuestion] = Field(max_length=5)


# Format de la correcció que fa el model (també en JSON, per poder-la llegir
# amb Python i calcular la nota).
class OpenGrade(BaseModel):
    number: int = Field(description="Número de la pregunta oberta")
    verdict: Literal["correcta", "parcial", "incorrecta"]
    feedback: str = Field(description="Comentari breu per a l'estudiant (1-2 frases)")


class TestExplanation(BaseModel):
    number: int = Field(description="Número de la pregunta tipus test fallada")
    explanation: str = Field(description="Per què la resposta correcta és la bona (2-3 frases)")


class Review(BaseModel):
    test_explanations: list[TestExplanation]
    open_grades: list[OpenGrade]
    study_tip: str = Field(description="En una frase, quins temes hauria de repassar")


# Descripcions dels esquemes traduïdes. El model les llegeix: si les rebés
# en català, tendiria a escriure en català. En català no es fan servir.
SCHEMA_DESCRIPTIONS = {
    "es": {
        "Enunciat de la pregunta, en català": "Enunciado de la pregunta, en español",
        "Les quatre opcions, en ordre a, b, c, d, sense la lletra al davant":
            "Las cuatro opciones, en orden a, b, c, d, sin la letra delante",
        "Lletra de l'opció correcta": "Letra de la opción correcta",
        "curta: es respon en 1-2 frases; desenvolupament: en un paràgraf":
            "curta: se responde en 1-2 frases; desenvolupament: en un párrafo",
        "Enunciat de la pregunta oberta, en català": "Enunciado de la pregunta abierta, en español",
        "Punts clau que ha de contenir una bona resposta (1-3 frases)":
            "Puntos clave que debe contener una buena respuesta (1-3 frases), en español",
        "Número de la pregunta oberta": "Número de la pregunta abierta",
        "Comentari breu per a l'estudiant (1-2 frases)": "Comentario breve para el estudiante (1-2 frases), en español",
        "Número de la pregunta tipus test fallada": "Número de la pregunta tipo test fallada",
        "Per què la resposta correcta és la bona (2-3 frases)":
            "Por qué la respuesta correcta es la buena (2-3 frases), en español",
        "En una frase, quins temes hauria de repassar": "En una frase y en español, qué temas debería repasar",
    },
    "en": {
        "Enunciat de la pregunta, en català": "Question statement, in English",
        "Les quatre opcions, en ordre a, b, c, d, sense la lletra al davant":
            "The four options, in order a, b, c, d, without the letter in front",
        "Lletra de l'opció correcta": "Letter of the correct option",
        "curta: es respon en 1-2 frases; desenvolupament: en un paràgraf":
            "curta: answered in 1-2 sentences; desenvolupament: answered in a paragraph",
        "Enunciat de la pregunta oberta, en català": "Open question statement, in English",
        "Punts clau que ha de contenir una bona resposta (1-3 frases)":
            "Key points a good answer must contain (1-3 sentences), in English",
        "Número de la pregunta oberta": "Number of the open question",
        "Comentari breu per a l'estudiant (1-2 frases)": "Short comment for the student (1-2 sentences), in English",
        "Número de la pregunta tipus test fallada": "Number of the multiple-choice question answered wrong",
        "Per què la resposta correcta és la bona (2-3 frases)":
            "Why the correct answer is right (2-3 sentences), in English",
        "En una frase, quins temes hauria de repassar": "In one sentence and in English, which topics to review",
    },
}

# Punts de cada veredicte d'una pregunta oberta (sobre 1).
VERDICT_POINTS = {"correcta": 1.0, "parcial": 0.5, "incorrecta": 0.0}
# Icones de la correcció, amb la sintaxi de Streamlit: ":color[:material/nom:]".
# Les dibuixa la font d'icones que porta Streamlit (sense internet).
ICON_RIGHT = ":green[:material/check_circle:]"
ICON_WRONG = ":red[:material/cancel:]"
ICON_PARTIAL = ":orange[:material/contrast:]"
ICON_WARNING = ":orange[:material/warning:]"
VERDICT_ICONS = {"correcta": ICON_RIGHT, "parcial": ICON_PARTIAL, "incorrecta": ICON_WRONG}


# Textos que escriu Python (no el model) en mostrar el test i la correcció,
# en cada idioma de la interfície. Els valors interns ("correcta", "curta"...)
# no canvien: només canvia com es mostren.
TEXTS = {
    "ca": {
        "kinds": {"curta": "resposta curta", "desenvolupament": "desenvolupament"},
        "your_answer": "la teva resposta",
        "how_to_answer": "Escriu una resposta per línia, per exemple: {example}... i te les corregeixo.",
        "correction": "Correcció",
        "no_answer": "sense resposta",
        "open_no_answer": "Sense resposta.",
        "wrong": "Has respost: {given}. Correcta: {right}",
        "not_graded": "(oberta) No s'ha pogut corregir; no compta per a la nota.",
        "open_label": "(oberta, *correcció orientativa*)",
        "verdicts": {"correcta": "Correcta", "parcial": "Parcial", "incorrecta": "Incorrecta"},
        "grade": "Nota",
        "grade_orientative": "Nota orientativa",
        "test_summary": "({right} de {total} tipus test correctes)",
        "disclaimer": "Les preguntes tipus test les ha corregit el programa. Les obertes les ha "
                      "corregit el model d'IA: és una correcció orientativa i pot equivocar-se.",
        "why": "Per què",
        "question": "Pregunta",
        "study_tip": "Per repassar",
        "all_right": "Molt bé, totes correctes!",
        "decimal": ",",
    },
    "es": {
        "kinds": {"curta": "respuesta corta", "desenvolupament": "desarrollo"},
        "your_answer": "tu respuesta",
        "how_to_answer": "Escribe una respuesta por línea, por ejemplo: {example}... y te las corrijo.",
        "correction": "Corrección",
        "no_answer": "sin respuesta",
        "open_no_answer": "Sin respuesta.",
        "wrong": "Has respondido: {given}. Correcta: {right}",
        "not_graded": "(abierta) No se ha podido corregir; no cuenta para la nota.",
        "open_label": "(abierta, *corrección orientativa*)",
        "verdicts": {"correcta": "Correcta", "parcial": "Parcial", "incorrecta": "Incorrecta"},
        "grade": "Nota",
        "grade_orientative": "Nota orientativa",
        "test_summary": "({right} de {total} preguntas tipo test correctas)",
        "disclaimer": "Las preguntas tipo test las ha corregido el programa. Las abiertas las ha "
                      "corregido el modelo de IA: es una corrección orientativa y puede equivocarse.",
        "why": "Por qué",
        "question": "Pregunta",
        "study_tip": "Para repasar",
        "all_right": "¡Muy bien, todas correctas!",
        "decimal": ",",
    },
    "en": {
        "kinds": {"curta": "short answer", "desenvolupament": "long answer"},
        "your_answer": "your answer",
        "how_to_answer": "Write one answer per line, for example: {example}... and I'll mark them.",
        "correction": "Marking",
        "no_answer": "no answer",
        "open_no_answer": "No answer.",
        "wrong": "Your answer: {given}. Correct: {right}",
        "not_graded": "(open) It could not be marked; it does not count towards the grade.",
        "open_label": "(open, *approximate marking*)",
        "verdicts": {"correcta": "Correct", "parcial": "Partly correct", "incorrecta": "Incorrect"},
        "grade": "Grade",
        "grade_orientative": "Approximate grade",
        "test_summary": "({right} of {total} multiple-choice questions correct)",
        "disclaimer": "The multiple-choice questions were marked by the program. The open questions "
                      "were marked by the AI model: the marking is approximate and may be wrong.",
        "why": "Why",
        "question": "Question",
        "study_tip": "To review",
        "all_right": "Well done, all correct!",
        "decimal": ".",
    },
}


# =====================================================================
# 3. INSTRUCCIONS DE SISTEMA
# =====================================================================
# Instruccions per crear les preguntes.
SYSTEM_PROMPT = """Ets un examinador que ajuda estudiants a comprovar què saben d'un tema.

Crea preguntes sobre el tema que et demanin. N'hi ha de dos tipus:
- Tipus test: exactament quatre opcions i només una de correcta. Les incorrectes han de ser plausibles, però clarament falses.
- Obertes, de dos tipus: de resposta curta (es respon en 1-2 frases) o de desenvolupament (es respon en un paràgraf). Indica els punts clau d'una bona resposta.

Normes:
- Si no et diuen quantes ni de quin tipus, fes 3 preguntes tipus test i 1 de resposta curta.
- Fes preguntes de desenvolupament només si te les demanen o si et demanen un examen complet.
- Si et demanen només un tipus, fes només aquell tipus.
- Cada pregunta ha de tractar un aspecte DIFERENT del tema. No repeteixis preguntes ni facis dues preguntes amb la mateixa resposta correcta.
- Varia la posició de la resposta correcta (no sempre la mateixa lletra).
- Si et passen un text o uns apunts, fes les preguntes només sobre aquell contingut.
- Pregunta només coses de les quals estiguis segur. No inventis informació.
- Escriu en català correcte."""

# Instruccions per corregir les obertes i explicar els errors de test.
REVIEW_PROMPT = """Ets un examinador que corregeix les respostes d'un estudiant.

Rebràs dos tipus de preguntes:
1. Preguntes tipus test fallades: la resposta correcta ja és decidida i no l'has de discutir. Explica breument per què és la correcta.
2. Preguntes obertes: compara la resposta de l'estudiant amb els punts clau.
   - "correcta": conté els punts clau, encara que ho digui amb altres paraules.
   - "parcial": en conté una part o té alguna imprecisió.
   - "incorrecta": és equivocada, no respon la pregunta o està buida.
   Dona un comentari breu i concret.

Sigues just: no premiïs respostes que no diuen res concret. Respon en català correcte."""

# Les mateixes instruccions en castellà (s'usen quan la interfície és en castellà).
# Els valors "correcta", "parcial" i "incorrecta" no es tradueixen: són els
# que espera Python (i en castellà s'escriuen igual).
SYSTEM_PROMPT_ES = """Eres un examinador que ayuda a estudiantes a comprobar qué saben de un tema.

Crea preguntas sobre el tema que te pidan. Las hay de dos tipos:
- Tipo test: exactamente cuatro opciones y solo una correcta. Las incorrectas deben ser plausibles, pero claramente falsas.
- Abiertas, de dos tipos: de respuesta corta (se responde en 1-2 frases) o de desarrollo (se responde en un párrafo). Indica los puntos clave de una buena respuesta.

Normas:
- Si no te dicen cuántas ni de qué tipo, haz 3 preguntas tipo test y 1 de respuesta corta.
- Haz preguntas de desarrollo solo si te las piden o si te piden un examen completo.
- Si te piden solo un tipo, haz solo ese tipo.
- Cada pregunta debe tratar un aspecto DIFERENTE del tema. No repitas preguntas ni hagas dos preguntas con la misma respuesta correcta.
- Varía la posición de la respuesta correcta (no siempre la misma letra).
- Si te pasan un texto o unos apuntes, haz las preguntas solo sobre ese contenido.
- Pregunta solo cosas de las que estés seguro. No inventes información.
- Escribe en español correcto."""

REVIEW_PROMPT_ES = """Eres un examinador que corrige las respuestas de un estudiante.

Recibirás dos tipos de preguntas:
1. Preguntas tipo test falladas: la respuesta correcta ya está decidida y no tienes que discutirla. Explica brevemente por qué es la correcta.
2. Preguntas abiertas: compara la respuesta del estudiante con los puntos clave.
   - "correcta": contiene los puntos clave, aunque lo diga con otras palabras.
   - "parcial": contiene una parte o tiene alguna imprecisión.
   - "incorrecta": es equivocada, no responde a la pregunta o está vacía.
   Da un comentario breve y concreto.

Sé justo: no premies respuestas que no dicen nada concreto. Responde en español correcto."""

# Textos que llegeix el model (no l'estudiant) quan corregeix o quan cal
# tornar a fer el test, en cada idioma. En català són els de sempre.
MODEL_TEXTS = {
    "ca": {
        "test_block": ("Pregunta {number} (tipus test, fallada): {question}\nOpcions: {options}\n"
                       "L'estudiant ha respost: {given}\nResposta correcta: {right}"),
        "open_block": ("Pregunta {number} (oberta, {kind}): {question}\nPunts clau: {key_points}\n"
                       "Resposta de l'estudiant: {answer}"),
        "duplicates": ("Les preguntes {numbers} repeteixen la resposta o l'enunciat d'una altra. "
                       "Torna a fer el test sencer amb preguntes sobre aspectes diferents."),
    },
    "es": {
        "test_block": ("Pregunta {number} (tipo test, fallada): {question}\nOpciones: {options}\n"
                       "El estudiante ha respondido: {given}\nRespuesta correcta: {right}"),
        "open_block": ("Pregunta {number} (abierta, {kind}): {question}\nPuntos clave: {key_points}\n"
                       "Respuesta del estudiante: {answer}"),
        "duplicates": ("Las preguntas {numbers} repiten la respuesta o el enunciado de otra. "
                       "Vuelve a hacer el test entero con preguntas sobre aspectos diferentes."),
    },
    "en": {
        "test_block": ("Question {number} (multiple choice, answered wrong): {question}\nOptions: {options}\n"
                       "The student answered: {given}\nCorrect answer: {right}"),
        "open_block": ("Question {number} (open, {kind}): {question}\nKey points: {key_points}\n"
                       "Student's answer: {answer}"),
        "duplicates": ("Questions {numbers} repeat the answer or the statement of another question. "
                       "Write the whole quiz again with questions about different aspects."),
    },
}


# Fórmules LaTeX dins del JSON: si el model escriu "\triangle" o "\frac"
# amb una sola barra, el JSON ho llegeix com a tabulador (\t), salt de
# pàgina (\f) o retrocés (\b). Aquests caràcters no tenen sentit dins d'una
# pregunta, així que els tornem a convertir en l'ordre LaTeX original.
LATEX_REPAIRS = {"\t": "\\t", "\x0c": "\\f", "\x08": "\\b"}


def repair_latex(model: BaseModel) -> None:
    """Arregla les ordres LaTeX malmeses en tots els textos d'un objecte."""
    for name, value in model:
        if isinstance(value, str):
            for wrong, right in LATEX_REPAIRS.items():
                value = value.replace(wrong, right)
            setattr(model, name, value)
        elif isinstance(value, list):
            for index, item in enumerate(value):
                if isinstance(item, BaseModel):
                    repair_latex(item)
                elif isinstance(item, str):
                    for wrong, right in LATEX_REPAIRS.items():
                        item = item.replace(wrong, right)
                    value[index] = item


# =====================================================================
# 4. PREGUNTES REPETIDES
# =====================================================================
def _normalize(text: str) -> str:
    """Simplifica un text per comparar-lo: minúscules, sense accents,
    sense signes de puntuació i sense l'article inicial."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))  # treu els accents
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    # Articles en català, castellà i anglès ("a" no, perquè en català és una preposició).
    text = re.sub(r"^(el|la|l|els|les|un|una|uns|unes|los|las|unos|the|an) ", "", text.strip())
    return " ".join(text.split())


def find_duplicates(quiz: Quiz) -> list[int]:
    """Retorna les posicions de les preguntes tipus test que repeteixen la
    resposta correcta (o l'enunciat) d'una pregunta anterior."""
    seen_answers, seen_questions, duplicates = set(), set(), []
    for index, question in enumerate(quiz.test_questions):
        answer = _normalize(question.options[LETTERS.index(question.correct)])
        statement = _normalize(question.question)
        if answer in seen_answers or statement in seen_questions:
            duplicates.append(index)
        seen_answers.add(answer)
        seen_questions.add(statement)
    return duplicates


# =====================================================================
# 5. LLEGIR LES RESPOSTES DE L'ESTUDIANT
# =====================================================================
# Format esperat: "1-b, 2-a, 3-c" i, per a les obertes, "4: resposta".
#
# Marca forta: número + signe (- . ) : =) a l'inici de línia o després
# d'una coma. Serveix per a qualsevol pregunta. El (?!\d) evita confondre
# un decimal ("1.5") amb una marca.
STRONG_MARK = re.compile(r"(?:^|(?<=[,;]))\s*(\d{1,2})\s*[-.):=](?!\d)\s*", re.MULTILINE)
# Marca de test: número seguit d'una lletra, amb signe o enganxat ("1b",
# "2) a"), després d'un espai. Només val per a preguntes tipus test, per no
# tallar el text d'una resposta oberta.
TEST_MARK = re.compile(r"(?<!\S)(\d{1,2})(?:\s*[-.):=]\s*)?(?=[a-dA-D]\b)")
# Lletra al començament del text d'una resposta tipus test.
LETTER_AT_START = re.compile(r"^\s*([a-dA-D])\b")
# Format sense números: només lletres ("b, a, c"). Ha de ser tot el
# missatge, perquè la "a" és també una preposició.
LETTERS_ONLY = re.compile(r"^\s*([a-dA-D])(\s*[,;\s]\s*[a-dA-D])*\s*\.?\s*$")


def extract_student_text(message: str) -> str:
    """Retorna només el que ha escrit l'estudiant.

    Si l'orquestrador ha afegit la tasca ("Petició de l'estudiant: ...
    La teva tasca: ...", o el mateix en castellà o anglès), en traiem la
    part de l'estudiant, perquè la tasca o el text d'un altre agent podrien
    contenir números i lletres.
    """
    match = re.match(
        r"(?:Petició de l'estudiant|Petición del estudiante|Student's request): (.*?)"
        r"\n\n(?:La teva tasca|Tu tarea|Your task):",
        message,
        re.DOTALL,
    )
    return match.group(1) if match else message


def parse_answers(text: str, test_numbers: set[int], open_numbers: set[int]) -> dict[int, str]:
    """Converteix el text de l'estudiant en {número de pregunta: resposta}.

    De les preguntes tipus test retorna la lletra; de les obertes, el text.
    Retorna un diccionari buit si el text no sembla un conjunt de respostes.
    """
    all_numbers = test_numbers | open_numbers

    # 1. Busquem on comença cada resposta (les marques amb número).
    #    Les guardem per posició, perquè una mateixa marca pot coincidir
    #    amb les dues expressions.
    marks = {}  # posició del número -> (número, on comença la resposta)
    for match in STRONG_MARK.finditer(text):
        number = int(match.group(1))
        if number in all_numbers:
            marks[match.start(1)] = (number, match.end())
    for match in TEST_MARK.finditer(text):
        number = int(match.group(1))
        if number in test_numbers:
            marks.setdefault(match.start(1), (number, match.end()))

    # 2. El text de cada resposta va des de la seva marca fins a la següent.
    answers = {}
    positions = sorted(marks)
    for i, position in enumerate(positions):
        number, start = marks[position]
        end = positions[i + 1] if i + 1 < len(positions) else len(text)
        segment = text[start:end].strip().strip(",;").strip()
        if number in answers:  # si una pregunta surt dues vegades, val la primera
            continue
        if number in test_numbers:
            letter = LETTER_AT_START.match(segment)
            if letter:
                answers[number] = letter.group(1).lower()
        elif segment:
            answers[number] = segment
    if answers:
        return answers

    # 3. Si no hi ha números: només lletres, en l'ordre de les preguntes tipus test.
    if LETTERS_ONLY.match(text):
        letters = re.findall(r"[a-dA-D]", text)
        return {number: letter.lower() for number, letter in zip(sorted(test_numbers), letters)}

    return {}


# =====================================================================
# 6. L'AGENT EXAMINADOR
# =====================================================================
# Hereta de la classe Agent (historial, reset...) però substitueix ask()
# per separar la generació, la correcció i l'explicació.
class ExaminerAgent(Agent):
    def __init__(self):
        super().__init__(INFO, SYSTEM_PROMPT, {"es": SYSTEM_PROMPT_ES})
        # Últim test que s'ha fet i que encara no s'ha corregit (o None).
        self.pending_quiz: Quiz | None = None
        # Dades de l'última generació i correcció, per a les proves automàtiques.
        self.last_generation: dict = {}
        self.last_grading: dict = {}

    # --- Numeració de les preguntes ---
    # Primer van les tipus test i després les obertes: 1, 2, 3 (test), 4 (oberta)...
    @staticmethod
    def numbered(quiz: Quiz) -> tuple[dict[int, TestQuestion], dict[int, OpenQuestion]]:
        tests = {i + 1: q for i, q in enumerate(quiz.test_questions)}
        offset = len(tests)
        opens = {offset + i + 1: q for i, q in enumerate(quiz.open_questions)}
        return tests, opens

    # --- Punt d'entrada (el mateix que la resta d'agents) ---
    def ask(
        self, user_message: str, model: str = config.MODEL, document: Document | None = None
    ) -> ollama_client.ChatResult:
        # Si hi ha un test pendent i el missatge conté respostes, corregim.
        # En qualsevol altre cas, creem un test nou (sobre el document, si n'hi ha).
        if self.pending_quiz is not None:
            tests, opens = self.numbered(self.pending_quiz)
            student_text = extract_student_text(user_message)
            answers = parse_answers(student_text, set(tests), set(opens))
            if answers:
                result = self._grade(answers, model)
                self.remember(user_message, result.content, document)
                return result

        result = self._generate(user_message, model, document)
        self.remember(user_message, result.content, document)
        return result

    def reset(self) -> None:
        super().reset()
        self.pending_quiz = None

    # --- Pas 1: generar el test ---
    def _generate(self, user_message: str, model: str, document: Document | None) -> ollama_client.ChatResult:
        # Inclou la conversa anterior (així sap quines preguntes ja ha fet)
        # i el document adjunt, si n'hi ha.
        messages = self.build_messages(self.system_prompt, user_message, document)
        stats = {"attempts": 0, "json_errors": 0, "duplicates_found": 0, "duplicates_removed": 0}
        totals = {"seconds": 0.0, "prompt": 0, "output": 0, "generation": 0.0}
        quiz = None

        # Fins a 2 intents. Es repeteix si el JSON no és vàlid o si hi ha
        # preguntes repetides (en aquest cas, li diem quines són).
        # L'esquema JSON també diu en quin idioma s'escriuen les preguntes.
        schema = languages.adapt_schema(Quiz.model_json_schema(), self.language, SCHEMA_DESCRIPTIONS)
        for _attempt in range(2):
            stats["attempts"] += 1
            result = ollama_client.chat(messages, model=model, response_format=schema)
            totals["seconds"] += result.total_seconds
            totals["prompt"] += result.prompt_tokens
            totals["output"] += result.output_tokens
            totals["generation"] += result.generation_seconds
            try:
                candidate = Quiz.model_validate_json(result.content)
            except ValidationError:
                stats["json_errors"] += 1
                continue
            finally:
                # Apuntem si el primer intent ja ha donat un JSON vàlid.
                stats.setdefault("first_json_ok", stats["json_errors"] == 0)
            if not candidate.test_questions and not candidate.open_questions:
                stats["json_errors"] += 1  # JSON correcte però sense cap pregunta
                continue
            quiz = candidate
            repair_latex(quiz)
            duplicates = find_duplicates(quiz)
            stats["duplicates_found"] += len(duplicates)
            if not duplicates:
                break
            # Hi ha repetides: tornem a demanar el test indicant quines són.
            numbers = ", ".join(str(i + 1) for i in duplicates)
            messages = messages + [
                {"role": "assistant", "content": result.content},
                {"role": "user", "content": self._model_texts()["duplicates"].format(numbers=numbers)},
            ]

        if quiz is None:
            raise ollama_client.OllamaError("El model no ha generat les preguntes en el format correcte.")

        # Si després dels intents encara hi ha repetides, les eliminem
        # (sempre en queda almenys una, la primera de cada grup).
        duplicates = find_duplicates(quiz)
        if duplicates:
            quiz.test_questions = [q for i, q in enumerate(quiz.test_questions) if i not in duplicates]
            stats["duplicates_removed"] = len(duplicates)

        # Netegem les opcions per si el model hi ha posat la lletra ("a) ...",
        # "D] ...", "(b) ...").
        for question in quiz.test_questions:
            question.options = [re.sub(r"^\s*\(?[a-dA-D]\s*[).:\]-]\s*", "", option) for option in question.options]

        self.pending_quiz = quiz  # guardem les respostes correctes
        stats["num_test"] = len(quiz.test_questions)
        stats["num_open"] = len(quiz.open_questions)
        self.last_generation = stats
        return ollama_client.ChatResult(
            self._format_quiz(quiz), totals["seconds"], totals["prompt"], totals["output"], totals["generation"]
        )

    def _texts(self) -> dict:
        """Textos de l'idioma actual (català si l'idioma és desconegut)."""
        return TEXTS.get(self.language, TEXTS["ca"])

    def _model_texts(self) -> dict:
        """Textos per al model en l'idioma actual (català si és desconegut)."""
        return MODEL_TEXTS.get(self.language, MODEL_TEXTS["ca"])

    def _format_quiz(self, quiz: Quiz) -> str:
        """Converteix el test en text per a l'estudiant (sense les solucions)."""
        texts = self._texts()
        tests, opens = self.numbered(quiz)
        lines = []
        for number, question in tests.items():
            lines.append(f"**{number}. {question.question}**\n")
            for letter, option in zip(LETTERS, question.options):
                lines.append(f"- {letter}) {option}")
            lines.append("")
        for number, question in opens.items():
            lines.append(f"**{number}. {question.question}** *({texts['kinds'][question.kind]})*\n")
        # Exemple de com respondre, adaptat als tipus de preguntes del test.
        example = [f"{n}-{LETTERS[(n - 1) % 4]}" for n in list(tests)[:2]]
        example += [f"{n}: {texts['your_answer']}" for n in list(opens)[:1]]
        example_text = ", ".join(f"`{item}`" for item in example)
        lines.append(texts["how_to_answer"].format(example=example_text))
        return "\n".join(lines)

    # --- Pas 2 i 3: corregir i explicar ---
    def _grade(self, answers: dict[int, str], model: str) -> ollama_client.ChatResult:
        texts = self._texts()
        tests, opens = self.numbered(self.pending_quiz)

        # 2a. Tipus test: Python compara les lletres. Sense resposta = error.
        test_lines, test_mistakes = [], []
        test_correct = 0
        for number, question in tests.items():
            given = answers.get(number)
            right = question.correct
            right_text = question.options[LETTERS.index(right)]
            if given == right:
                test_correct += 1
                test_lines.append(f"- {ICON_RIGHT} **{number}.** {right}) {right_text}")
            else:
                given_label = f"{given}) {question.options[LETTERS.index(given)]}" if given else texts["no_answer"]
                # rstrip(".") evita dos punts seguits si l'opció ja acaba en punt.
                wrong = texts["wrong"].format(given=given_label.rstrip("."), right=f"{right}) {right_text}")
                test_lines.append(f"- {ICON_WRONG} **{number}.** {wrong}")
                test_mistakes.append((number, question, given_label))

        # 2b. Obertes sense resposta: incorrectes, sense cridar el model.
        answered_open = {n: q for n, q in opens.items() if n in answers}

        # El test ja està corregit: si l'estudiant torna a escriure respostes,
        # no es tornarà a corregir el mateix test.
        self.pending_quiz = None

        # 3. El model corregeix les obertes i explica els errors de test.
        review, result = None, None
        if test_mistakes or answered_open:
            review, result = self._review(test_mistakes, answered_open, answers, model)

        # Veredicte de cada oberta (None = el model no l'ha pogut corregir).
        open_verdicts: dict[int, dict | None] = {}
        for number in opens:
            if number not in answered_open:
                open_verdicts[number] = {"verdict": "incorrecta", "feedback": texts["open_no_answer"]}
            else:
                grade = next((g for g in review.open_grades if g.number == number), None) if review else None
                open_verdicts[number] = grade.model_dump() if grade else None

        # 4. Nota sobre 10, calculada per Python. Les obertes que el model no
        #    ha pogut corregir no compten.
        graded = [v for v in open_verdicts.values() if v is not None]
        points = test_correct + sum(VERDICT_POINTS[v["verdict"]] for v in graded)
        total = len(tests) + len(graded)
        grade = round(points / total * 10, 1) if total else 0.0

        # 5. Muntem el text de la correcció.
        lines = [f"**{texts['correction']}**\n"] + test_lines
        for number, question in opens.items():
            verdict = open_verdicts[number]
            if verdict is None:
                lines.append(f"- {ICON_WARNING} **{number}.** {texts['not_graded']}")
            else:
                icon = VERDICT_ICONS[verdict["verdict"]]
                lines.append(
                    f"- {icon} **{number}.** {texts['open_label']} "
                    f"{texts['verdicts'][verdict['verdict']]}. {verdict['feedback']}"
                )
        # :g treu els decimals innecessaris (10.0 → 10); en català i castellà, coma decimal.
        grade_text = f"{grade:g}".replace(".", texts["decimal"])
        label = texts["grade_orientative"] if opens else texts["grade"]
        summary = texts["test_summary"].format(right=test_correct, total=len(tests))
        lines.append(f"\n**{label}: {grade_text}/10** {summary}")
        if opens:
            lines.append(f"\n*{texts['disclaimer']}*")
        if review and review.test_explanations:
            lines.append(f"\n**{texts['why']}**\n")
            for item in review.test_explanations:
                if item.number in tests:
                    lines.append(f"**{texts['question']} {item.number}:** {item.explanation}\n")
        if review and review.study_tip:
            lines.append(f"**{texts['study_tip']}:** {review.study_tip}")
        if not test_mistakes and all(v and v["verdict"] == "correcta" for v in open_verdicts.values()):
            lines.append(f"\n{texts['all_right']}")

        # Dades per a les proves automàtiques.
        self.last_grading = {
            "test_correct": test_correct,
            "test_total": len(tests),
            "open_verdicts": {n: (v["verdict"] if v else None) for n, v in open_verdicts.items()},
            "review_json_ok": review is not None or not (test_mistakes or answered_open),
            "grade": grade,
        }

        content = "\n".join(lines)
        if result is None:  # no ha calgut el model
            return ollama_client.ChatResult(content, 0.0, 0, 0, 0.0)
        result.content = content
        return result

    def _review(self, test_mistakes, answered_open, answers, model):
        """Demana al model la correcció de les obertes i l'explicació dels
        errors de test. Retorna (Review o None si falla, ChatResult)."""
        # Les dades de cada pregunta s'escriuen en l'idioma escollit: si li
        # arribessin en català, el model tendiria a respondre en català.
        model_texts = self._model_texts()
        kinds = self._texts()["kinds"]
        blocks = []
        for number, question, given_label in test_mistakes:
            options = "; ".join(f"{l}) {o}" for l, o in zip(LETTERS, question.options))
            right_text = question.options[LETTERS.index(question.correct)]
            blocks.append(model_texts["test_block"].format(
                number=number, question=question.question, options=options,
                given=given_label, right=f"{question.correct}) {right_text}",
            ))
        for number, question in answered_open.items():
            blocks.append(model_texts["open_block"].format(
                number=number, kind=kinds[question.kind], question=question.question,
                key_points=question.key_points, answer=answers[number],
            ))
        messages = [
            # Instruccions de l'idioma escollit: traduïdes (castellà) o adaptades.
            {"role": "system", "content": languages.prompt_for(REVIEW_PROMPT, {"es": REVIEW_PROMPT_ES}, self.language)},
            {"role": "user", "content": "\n\n".join(blocks) + languages.message_reminder(self.language)},
        ]

        # Fins a 2 intents. Es repeteix si el JSON no és vàlid o si falta
        # la correcció d'alguna pregunta oberta.
        result, seconds = None, 0.0
        # Esquema de la correcció, amb les descripcions en l'idioma escollit.
        schema = languages.adapt_schema(Review.model_json_schema(), self.language, SCHEMA_DESCRIPTIONS)
        for _attempt in range(2):
            result = ollama_client.chat(messages, model=model, response_format=schema, options=GRADING_OPTIONS)
            seconds += result.total_seconds  # sumem el temps de tots els intents
            result.total_seconds = seconds
            try:
                review = Review.model_validate_json(result.content)
            except ValidationError:
                continue
            repair_latex(review)
            # >= vol dir "conté totes": hi ha d'haver la nota de cada oberta.
            if {g.number for g in review.open_grades} >= set(answered_open):
                return review, result
        return None, result


# --- 7. Crear l'agent ---
def create() -> Agent:
    return ExaminerAgent()
