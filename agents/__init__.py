"""Registre dels agents especialitzats.

Aquí es llisten tots els agents que l'orquestrador pot fer servir.
Per afegir un agent nou: crea el seu fitxer a agents/ i afegeix-lo a
AVAILABLE_AGENTS.
"""

from agents import corrector, diagrams, examiner, tutor

# Cada entrada és un mòdul d'agent (amb INFO i create()).
# L'ordre és el que es mostrarà a la interfície.
AVAILABLE_AGENTS = {
    module.INFO.key: module
    for module in (tutor, examiner, diagrams, corrector)
}
