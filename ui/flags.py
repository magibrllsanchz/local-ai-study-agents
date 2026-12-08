"""Banderes del selector d'idioma, dibuixades en SVG.

No fem servir emojis de banderes perquè Windows no els dibuixa (mostra
lletres, com "ES") i la senyera no té emoji. Els SVG són dins del codi, així
que no es descarrega res d'internet.
"""

import base64

# --- 1. Dibuixos ---
FLAGS_SVG = {
    # Senyera: nou franges iguals, cinc grogues i quatre vermelles.
    "ca": (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 27 18">'
        '<rect width="27" height="18" fill="#FCDD09"/>'
        '<path d="M0 3h27M0 7h27M0 11h27M0 15h27" stroke="#DA121A" stroke-width="2"/></svg>'
    ),
    # Espanya: vermell, groc (el doble d'ample) i vermell. Sense l'escut, que
    # a aquesta mida no es veuria.
    "es": (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 3 2">'
        '<rect width="3" height="2" fill="#AA151B"/>'
        '<rect y="0.5" width="3" height="1" fill="#F1BF00"/></svg>'
    ),
    # Regne Unit (Union Jack), per a l'anglès.
    "en": (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 60 30">'
        '<clipPath id="s"><path d="M0,0 v30 h60 v-30 z"/></clipPath>'
        '<clipPath id="t"><path d="M30,15 h30 v15 z v15 h-30 z h-30 v-15 z v-15 h30 z"/></clipPath>'
        '<g clip-path="url(#s)">'
        '<path d="M0,0 v30 h60 v-30 z" fill="#012169"/>'
        '<path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" stroke-width="6"/>'
        '<path d="M0,0 L60,30 M60,0 L0,30" clip-path="url(#t)" stroke="#C8102E" stroke-width="4"/>'
        '<path d="M30,0 v30 M0,15 h60" stroke="#fff" stroke-width="10"/>'
        '<path d="M30,0 v30 M0,15 h60" stroke="#C8102E" stroke-width="6"/></g></svg>'
    ),
}


# --- 2. Per fer-los servir des del CSS ---
def flag_url(language: str) -> str:
    """Retorna la bandera com a adreça "data:" (la imatge va dins del text),
    a punt per posar-la a un background-image del CSS."""
    encoded = base64.b64encode(FLAGS_SVG[language].encode("utf-8")).decode("ascii")
    return f"url('data:image/svg+xml;base64,{encoded}')"
