"""Idiomes de l'aplicació.

L'aplicació es pot fer servir en català (per defecte), castellà o anglès.
Aquí hi ha la llista d'idiomes, la norma que s'afegeix a les instruccions
dels agents i el recordatori que s'afegeix al missatge, perquè responguin
en l'idioma escollit.

Les instruccions dels agents estan escrites en català. Quan l'idioma és el
català no s'hi afegeix res: així el funcionament per defecte no canvia gens.
"""

# --- 1. Idiomes disponibles ---
# Codi de l'idioma -> nom, escrit en el mateix idioma (com als menús de les webs).
LANGUAGES = {
    "ca": "Català",
    "es": "Español",
    "en": "English",
}

# --- 2. Adaptar les instruccions dels agents ---
# Nom de cada llengua tal com s'escriu dins de les instruccions (en català).
_LANGUAGE_NAMES = {
    "es": "castellà (espanyol)",
    "en": "anglès (English)",
}


def adapt_prompt(prompt: str, language: str) -> str:
    """Adapta les instruccions de sistema d'un agent a l'idioma escollit.

    Les instruccions diuen «respon en català», «textos en català»... A les
    proves, afegir només una norma al final no n'hi havia prou: el model
    obeïa la primera ordre i responia en català. Per això:
      1. es canvia cada «en català» per l'idioma escollit (així no hi ha
         cap ordre contradictòria), i
      2. s'afegeix al final una norma d'idioma explícita.
    En català (o amb un codi desconegut) les instruccions no canvien.
    """
    name = _LANGUAGE_NAMES.get(language)
    if name is None:
        return prompt
    return prompt.replace("en català", f"en {name}") + _response_rule(name)


def _response_rule(name: str) -> str:
    """Norma d'idioma que s'afegeix al final de les instruccions."""
    return (
        f"\n\nIDIOMA (norma prioritària): respon sempre en {name}. Aquesta norma substitueix "
        f"qualsevol altra indicació sobre la llengua: les explicacions, les preguntes, els "
        f"comentaris i els textos dels diagrames han d'estar en {name}."
    )


# --- 3. Recordatori al final del missatge ---
# Reforç: a més d'adaptar les instruccions, s'afegeix un recordatori
# curt al final del missatge (el que el model llegeix just abans de respondre),
# escrit en la mateixa llengua en què ha de respondre.
_REMINDERS = {
    "es": "[Responde en español: todo el texto, también los títulos de los apartados.]",
    "en": "[Answer in English: all of the text, including the section headings.]",
}


def message_reminder(language: str) -> str:
    """Recordatori que s'afegeix al missatge que rep el model (no a l'historial).
    En català retorna un text buit."""
    reminder = _REMINDERS.get(language)
    return f"\n\n{reminder}" if reminder else ""
