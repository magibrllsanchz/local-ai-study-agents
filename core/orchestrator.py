"""Orquestrador.

Funcionament de cada petició:
  1. DECIDIR: el model de llenguatge llegeix la petició i decideix quins
     agents han d'intervenir i quina tasca fa cadascun. Respon en JSON amb
     un format fix (esquema), que Python comprova.
  2. EXECUTAR: Python crida els agents escollits, un darrere l'altre.
     Si un agent necessita el resultat de l'anterior, se li passa un
     fragment (per exemple, l'examinador rep l'explicació del tutor).
  3. INTEGRAR: es reuneixen les respostes en un sol resultat.
  4. REGISTRAR: es guarda tot al registre d'activitat.

Qui decideix és el model; Python només executa, valida i posa límits.

Mecanismes de seguretat:
  - Màxim d'agents per petició (config.MAX_AGENTS_PER_REQUEST).
  - Cada agent s'executa una sola vegada per petició (sense repeticions).
  - Execució seqüencial: mai dos agents alhora (no satura l'ordinador).
  - Si el JSON de la decisió és incorrecte, es torna a intentar una vegada
    i, si torna a fallar, s'usa una decisió per defecte.
  - Si un agent falla, l'error es registra i es continua amb la resta.
"""

import time
from dataclasses import dataclass, field
from typing import Callable, Literal

from pydantic import BaseModel, Field, ValidationError

import config
from agents import AVAILABLE_AGENTS
from core import activity_log, languages, ollama_client
from core.agent import Agent
from core.documents import Document

# Noms interns dels agents que l'orquestrador pot escollir.
AgentKey = Literal["tutor", "examiner", "diagrams", "corrector"]


# =====================================================================
# 1. FORMAT DE LA DECISIÓ
# =====================================================================
# Amb Pydantic definim l'estructura exacta que ha de tenir la resposta del
# model. Ollama rep aquest esquema i obliga el model a seguir-lo; després
# Pydantic comprova que realment el compleix.
class Step(BaseModel):
    agent: AgentKey = Field(description="Agent que ha de fer la tasca")
    task: str = Field(description="Instrucció breu per a l'agent, en català")


class Plan(BaseModel):
    reason: str = Field(description="Motiu de la decisió en una frase curta (màxim 15 paraules), en català")
    steps: list[Step] = Field(description="Agents que intervenen, en ordre")


# =====================================================================
# 2. INSTRUCCIONS DE L'ORQUESTRADOR
# =====================================================================
def _build_system_prompt() -> str:
    """Crea les instruccions amb la llista d'agents disponibles."""
    catalog = "\n".join(
        f"- {key}: {module.INFO.name}. {module.INFO.description}"
        for key, module in AVAILABLE_AGENTS.items()
    )
    return f"""Ets l'orquestrador d'una aplicació d'estudi. No respons a l'usuari: només decideixes quins agents han de treballar.

Agents disponibles:
{catalog}

Normes:
- Escull NOMÉS els agents necessaris. La majoria de peticions en necessiten un.
- Màxim {config.MAX_AGENTS_PER_REQUEST} agents, i cada agent com a molt una vegada.
- L'ordre importa: si un agent necessita el resultat d'un altre, posa'l després.
- Explicar un tema o resoldre un dubte → tutor.
- Preguntes, exercicis, examen, o l'usuari envia respostes per corregir → examiner.
- Esquema, diagrama, mapa conceptual → diagrams.
- Revisar, corregir o puntuar un text o treball de l'usuari → corrector.
- Només quan l'estudiant diu que vol PREPARAR o ESTUDIAR un examen → tutor i després examiner.
- Si demana directament preguntes, exercicis o un examen ("fes-me un examen", "posa'm preguntes"), NOMÉS examiner: no cal cap explicació abans.
- Si l'estudiant adjunta un document, tria l'agent segons el que demana fer-ne (explicar-lo, fer-ne preguntes, un esquema o revisar-lo).
- Si el missatge continua la conversa anterior (respostes a preguntes, "no ho entenc", "més exemples"), envia'l a l'agent que va respondre l'últim.
- La tasca de cada agent ha de ser una frase curta en català.
- El motiu (reason) ha de tenir com a màxim 15 paraules.

Exemples:
Petició: "Què és la fotosíntesi?" → steps: [tutor]
Petició: "Fes-me un esquema de la Revolució Francesa" → steps: [diagrams]
Petició: "Vull preparar l'examen de les cèl·lules" → steps: [tutor, examiner]
Petició: "Fes-me un examen de la Segona Guerra Mundial" → steps: [examiner]
Petició: "Posa'm preguntes sobre aquest document" (amb un document adjunt) → steps: [examiner]
Petició: "Revisa aquest text: ..." → steps: [corrector]
Petició: "1-b, 2-a, 3-c" (després de l'examinador) → steps: [examiner]"""


# Missatge que rep cada agent (petició + tasca), en cada idioma. En català és
# el de sempre. En castellà i anglès no es posa el nom de l'agent anterior,
# perquè els noms dels agents són en català.
AGENT_MESSAGE_TEXTS = {
    "ca": {
        "request": "Petició de l'estudiant: {request}\n\nLa teva tasca: {task}",
        "previous": ("\n\nAbans, el {name} ha explicat a l'estudiant el següent. "
                     "Fes-lo servir com a base, però adreça't a l'estudiant directament i no "
                     "diguis que és un text que ell t'ha proporcionat:\n{fragment}"),
    },
    "es": {
        "request": "Petición del estudiante: {request}\n\nTu tarea: {task}",
        "previous": ("\n\nAntes, otro asistente le ha explicado al estudiante lo siguiente. "
                     "Úsalo como base, pero dirígete directamente al estudiante y no digas "
                     "que es un texto que te ha proporcionado:\n{fragment}"),
    },
    "en": {
        "request": "Student's request: {request}\n\nYour task: {task}",
        "previous": ("\n\nEarlier, another assistant explained the following to the student. "
                     "Use it as a basis, but speak to the student directly and don't say "
                     "it's a text they gave you:\n{fragment}"),
    },
}


# =====================================================================
# 3. RESULTATS
# =====================================================================
@dataclass
class StepResult:
    """Resultat d'un agent dins d'una petició."""

    agent: str
    task: str
    content: str = ""
    seconds: float = 0.0
    prompt_tokens: int = 0
    output_tokens: int = 0
    error: str | None = None


@dataclass
class OrchestratorResult:
    """Resultat complet d'una petició."""

    request: str
    reason: str
    document: Document | None      # document adjunt (o None)
    fallback: bool                 # True si s'ha usat la decisió per defecte
    planning_seconds: float
    steps: list[StepResult] = field(default_factory=list)
    total_seconds: float = 0.0

    def final_text(self) -> str:
        """Integra les respostes en un sol text (un apartat per agent)."""
        if len(self.steps) == 1 and not self.steps[0].error:
            return self.steps[0].content
        parts = []
        for step in self.steps:
            info = AVAILABLE_AGENTS[step.agent].INFO
            body = step.content if not step.error else f"Error: {step.error}"
            parts.append(f"### {info.name}\n\n{body}")
        return "\n\n---\n\n".join(parts)


# Tipus de la funció que avisa la interfície de què està passant.
# Rep el nom de l'esdeveniment i un diccionari amb dades.
EventCallback = Callable[[str, dict], None]


# =====================================================================
# 4. L'ORQUESTRADOR
# =====================================================================
class Orchestrator:
    def __init__(self, model: str = config.MODEL):
        # Model que fan servir l'orquestrador i tots els agents.
        self.model = model
        # Creem una sola vegada cada agent. Així cadascun conserva la seva
        # conversa entre peticions (l'examinador recorda les preguntes).
        self.agents: dict[str, Agent] = {
            key: module.create() for key, module in AVAILABLE_AGENTS.items()
        }
        self.system_prompt = _build_system_prompt()
        self.last_agent: str | None = None    # últim agent que ha respost
        self.last_request: str | None = None  # última petició de l'usuari
        self.language = config.LANGUAGE       # idioma de les respostes

    # ---------- Pas 1: decidir ----------
    def plan(self, request: str, document: Document | None = None) -> tuple[Plan, bool, float]:
        """Demana al model quins agents han d'intervenir.

        Retorna (pla, s'ha usat la decisió per defecte?, segons).
        """
        # Afegim el context mínim de la conversa per detectar continuacions.
        context = ""
        if self.last_agent:
            context = (
                f"Context: l'últim agent que ha respost és '{self.last_agent}' "
                f"i la petició anterior era: \"{self.last_request[:200]}\"\n\n"
            )
        # Si hi ha document, l'orquestrador només en veu el nom i l'inici:
        # per decidir no cal llegir-lo sencer, i així la decisió és ràpida.
        if document is not None:
            context += (
                f"L'estudiant ha adjuntat el document «{document.name}», que comença així: "
                f"\"{document.text[:300]}...\"\n\n"
            )
        # Les instruccions de l'orquestrador són en català i no es tradueixen
        # (l'usuari no veu la decisió). Només es canvia «en català» per
        # l'idioma escollit, perquè la tasca que escriu per a cada agent
        # estigui en aquell idioma. En català no canvia res.
        messages = [
            {"role": "system", "content": languages.adapt_prompt(self.system_prompt, self.language)},
            {"role": "user", "content": f"{context}Petició: \"{request}\""},
        ]
        schema = languages.adapt_schema(Plan.model_json_schema(), self.language)

        start = time.perf_counter()
        # Fins a 2 intents: si el primer JSON no és vàlid, es repeteix una vegada.
        for _attempt in range(2):
            try:
                result = ollama_client.chat(
                    messages,
                    model=self.model,
                    response_format=schema,
                    options=config.ORCHESTRATOR_OPTIONS,
                )
                plan = Plan.model_validate_json(result.content)
                plan.steps = self._clean_steps(plan.steps)
                if plan.steps:
                    return plan, False, time.perf_counter() - start
            except (ValidationError, ValueError):
                continue  # JSON mal format: tornem a provar
        # Si tot falla: decisió per defecte.
        return self._default_plan(request), True, time.perf_counter() - start

    def _clean_steps(self, steps: list[Step]) -> list[Step]:
        """Elimina agents repetits i aplica el màxim permès."""
        seen = set()
        clean = []
        for step in steps:
            if step.agent in seen:
                continue
            seen.add(step.agent)
            clean.append(step)
        return clean[: config.MAX_AGENTS_PER_REQUEST]

    def _default_plan(self, request: str) -> Plan:
        """Decisió de recurs: l'últim agent, o el tutor si és el principi."""
        agent = self.last_agent or "tutor"
        return Plan(
            reason="Decisió per defecte: no s'ha pogut interpretar la resposta de l'orquestrador.",
            steps=[Step(agent=agent, task=request)],
        )

    # ---------- Pas 2 i 3: executar i integrar ----------
    def run(
        self, request: str, on_event: EventCallback | None = None, document: Document | None = None
    ) -> OrchestratorResult:
        """Processa una petició completa.

        document: fitxer adjunt (ja llegit i retallat). Es passa a tots els
        agents escollits.
        """
        notify = on_event or (lambda _name, _data: None)
        total_start = time.perf_counter()

        # Decidir
        notify("planning", {})
        plan, fallback, planning_seconds = self.plan(request, document)
        notify("plan", {"reason": plan.reason, "steps": [s.model_dump() for s in plan.steps], "fallback": fallback})

        result = OrchestratorResult(
            request=request,
            reason=plan.reason,
            document=document,
            fallback=fallback,
            planning_seconds=planning_seconds,
        )

        # Executar els agents un darrere l'altre
        previous: StepResult | None = None
        for step in plan.steps:
            notify("agent_start", {"agent": step.agent, "task": step.task})
            message = self._build_agent_message(request, step, previous)
            step_result = StepResult(agent=step.agent, task=step.task)
            try:
                response = self.agents[step.agent].ask(message, model=self.model, document=document)
                step_result.content = response.content
                step_result.seconds = response.total_seconds
                step_result.prompt_tokens = response.prompt_tokens
                step_result.output_tokens = response.output_tokens
                previous = step_result
                notify("agent_done", {"agent": step.agent, "seconds": response.total_seconds})
            except ollama_client.OllamaError as error:
                step_result.error = str(error)
                notify("agent_error", {"agent": step.agent, "error": str(error)})
            result.steps.append(step_result)

        result.total_seconds = time.perf_counter() - total_start

        # Recordem qui ha respost, per detectar continuacions
        if result.steps:
            self.last_agent = result.steps[-1].agent
        self.last_request = request

        # Registrar
        self._log(result)
        notify("done", {"total_seconds": result.total_seconds})
        return result

    def _build_agent_message(self, request: str, step: Step, previous: StepResult | None) -> str:
        """Prepara el missatge que rep cada agent.

        Cada agent rep només el que necessita: la petició, la seva tasca i,
        si n'hi ha, un fragment del resultat de l'agent anterior.
        """
        # Si l'agent fa exactament el que demana l'usuari, li passem el missatge tal qual
        # (així les converses de seguiment, com corregir respostes, queden naturals).
        if previous is None and len(request) > 0 and step.task.strip() == request.strip():
            return request

        # L'embolcall va en l'idioma escollit: si l'agent el rebés en català,
        # tendiria a respondre en català.
        texts = AGENT_MESSAGE_TEXTS.get(self.language, AGENT_MESSAGE_TEXTS["ca"])
        message = texts["request"].format(request=request, task=step.task)
        if previous is not None and previous.content:
            fragment = previous.content[: config.PREVIOUS_RESULT_MAX_CHARS]
            name = AVAILABLE_AGENTS[previous.agent].INFO.name
            message += texts["previous"].format(name=name, fragment=fragment)
        return message

    # ---------- Pas 4: registrar ----------
    def _log(self, result: OrchestratorResult) -> None:
        activity_log.write_entry({
            "request": result.request,
            "model": self.model,
            "language": self.language,
            "reason": result.reason,
            "fallback": result.fallback,
            "document": None if result.document is None else {
                "name": result.document.name,
                "chars_sent": len(result.document.text),
                "original_chars": result.document.original_chars,
                "truncated": result.document.truncated,
            },
            "planning_seconds": round(result.planning_seconds, 1),
            "total_seconds": round(result.total_seconds, 1),
            "steps": [
                {
                    "agent": s.agent,
                    "task": s.task,
                    "seconds": round(s.seconds, 1),
                    "prompt_tokens": s.prompt_tokens,
                    "output_tokens": s.output_tokens,
                    "error": s.error,
                    "response": s.content,
                }
                for s in result.steps
            ],
        })

    # ---------- Canviar de model ----------
    def set_model(self, model: str) -> None:
        """Canvia el model de tots els agents i allibera la memòria de l'anterior.

        Com que el model anterior pot quedar carregat a la RAM (keep_alive),
        el descarreguem perquè no n'hi hagi dos alhora. La conversa es
        reinicia, perquè barrejar respostes de models diferents confondria
        les proves.
        """
        if model == self.model:
            return
        ollama_client.unload_model(self.model)
        self.model = model
        self.reset()

    # ---------- Canviar d'idioma ----------
    def set_language(self, language: str) -> None:
        """Fa que tots els agents responguin en l'idioma indicat ("ca", "es" o "en").

        No cal reiniciar la conversa: els agents continuen recordant-la i
        simplement responen en l'idioma nou. L'orquestrador continua decidint
        amb les instruccions en català, però escriu les tasques en l'idioma nou.
        """
        self.language = language
        for agent in self.agents.values():
            agent.language = language

    # ---------- Altres ----------
    def reset(self) -> None:
        """Comença una conversa nova amb tots els agents."""
        for agent in self.agents.values():
            agent.reset()
        self.last_agent = None
        self.last_request = None
