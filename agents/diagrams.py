"""Agent de diagrames.

Transforma un contingut en un esquema visual. El model no pot dibuixar
directament: escriu el diagrama en llenguatge Mermaid (un format de text que
després es converteix en imatge a la interfície).

Exemple de Mermaid:
    flowchart TD
        A[Fotosíntesi] --> B[Llum solar]
        A --> C[Aigua i CO2]
"""

import re

from core.agent import Agent, AgentInfo

# --- 1. Identitat ---
INFO = AgentInfo(
    key="diagrams",
    name="Agent de diagrames",
    icon="account_tree", # Material Symbols
    color="#9334e6",     # lila
    description="Converteix continguts en esquemes visuals.",
)

# --- 2. Instruccions de sistema ---
# Les instruccions són molt concretes perquè els models petits s'equivoquen
# sovint amb la sintaxi de Mermaid.
SYSTEM_PROMPT = """Ets un agent que crea esquemes visuals per ajudar a estudiar.

Respon SEMPRE amb aquest format:
1. Una frase curta en català que expliqui què mostra l'esquema.
2. Un únic bloc de codi Mermaid, entre ```mermaid i ```.

Normes per al codi Mermaid:
- Comença sempre amb: flowchart TD
- Cada node té un identificador curt sense espais (A, B, C...) i el text entre claudàtors: A[Text]
- Els textos dels nodes han de ser curts (màxim 6 paraules) i en català.
- No facis servir parèntesis, cometes ni dos punts dins dels textos dels nodes.
- Les fletxes s'escriuen així: A --> B
- Màxim 15 nodes.

Exemple correcte:
```mermaid
flowchart TD
    A[La cèl·lula] --> B[Membrana]
    A --> C[Citoplasma]
    A --> D[Nucli]
    D --> E[Material genètic]
```

Respon sempre en català. Si no tens prou informació sobre el tema, fes un esquema simple amb el que sàpigues segur."""


# --- 3. Crear l'agent ---
def create() -> Agent:
    return Agent(INFO, SYSTEM_PROMPT)


# --- 4. Extreure i comprovar el diagrama ---
# La interfície necessita el codi Mermaid separat del text. Aquesta funció
# el busca dins de la resposta i fa una comprovació bàsica.
MERMAID_BLOCK = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL)


def extract_mermaid(text: str) -> str | None:
    """Retorna el codi Mermaid de la resposta, o None si no n'hi ha cap de vàlid."""
    match = MERMAID_BLOCK.search(text)
    if not match:
        return None
    code = match.group(1).strip()
    # Comprovació mínima: ha de començar amb un tipus de diagrama conegut
    # i tenir almenys una fletxa.
    first_line = code.splitlines()[0].strip() if code else ""
    if not first_line.startswith(("flowchart", "graph", "mindmap")):
        return None
    if "-->" not in code and not first_line.startswith("mindmap"):
        return None
    return code
