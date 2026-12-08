"""Idiomes de l'aplicació.

L'aplicació es pot fer servir en català (per defecte), castellà o anglès.
Aquí hi ha la llista d'idiomes, la norma que s'afegeix a les instruccions
dels agents i el recordatori que s'afegeix al missatge, perquè responguin
en l'idioma escollit.

Les instruccions dels agents estan escrites en català. Quan l'idioma és el
català no s'hi afegeix res: així el funcionament per defecte no canvia gens.
"""

import json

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


def prompt_for(prompt: str, translations: dict[str, str], language: str) -> str:
    """Tria les instruccions d'un agent per a l'idioma escollit.

    Si l'agent té les instruccions traduïdes a aquell idioma (per exemple,
    al castellà), es fan servir. Si no, s'adapten les catalanes (adapt_prompt).
    En català sempre es retornen les originals.
    """
    if language in translations:
        return translations[language]
    return adapt_prompt(prompt, language)


def adapt_schema(schema: dict, language: str, descriptions: dict[str, dict[str, str]] | None = None) -> dict:
    """Adapta a l'idioma escollit les descripcions d'un esquema JSON (Pydantic).

    El model també llegeix les descripcions de l'esquema (per exemple,
    «Enunciat de la pregunta, en català»): si són en català, tendeix a
    respondre en català. Per això:
      - si hi ha traduccions (descriptions = {idioma: {català: traducció}}),
        es canvia cada descripció per la seva traducció;
      - si no, només es canvia «en català» per l'idioma escollit.
    En català l'esquema no canvia.
    """
    name = _LANGUAGE_NAMES.get(language)
    if name is None:
        return schema
    translations = (descriptions or {}).get(language, {})

    def translate(node):
        """Recorre l'esquema (diccionaris i llistes) i tradueix les descripcions."""
        if isinstance(node, dict):
            return {
                key: (translations.get(value, value.replace("en català", f"en {name}"))
                      if key == "description" and isinstance(value, str) else translate(value))
                for key, value in node.items()
            }
        if isinstance(node, list):
            return [translate(item) for item in node]
        return node

    return translate(json.loads(json.dumps(schema)))  # còpia, per no tocar l'original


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
