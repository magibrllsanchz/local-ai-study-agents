# Agents d'estudi

**Català** · [Español](README.es.md) · [English](README.en.md)

Agents d'IA locals per ajudar a estudiar.

Sistema d'intel·ligència artificial local basat en una arquitectura multiagent, amb diferents agents especialitzats que col·laboren entre si per facilitar i millorar el procés d'estudi dels estudiants. Desenvolupat amb models de llenguatge locals i dissenyat per oferir eines d'aprenentatge de manera privada i personalitzada.

![Pantalla d'inici d'Agents d'estudi](docs/img/inici_ca.png)

## Què fa

Escrius una petició i un **orquestrador** decideix quins especialistes hi han d'intervenir (com a màxim tres, un darrere l'altre):

| Agent | Què fa |
|---|---|
| Tutor didàctic | Explica conceptes i resol dubtes pas a pas. |
| Examinador | Crea preguntes tipus test i obertes, i les corregeix. Les de test les corregeix el programa; les obertes, el model (correcció orientativa). |
| Agent de diagrames | Converteix un contingut en un esquema (Mermaid). |
| Agent corrector | Revisa textos i treballs i proposa millores. |

També pots adjuntar els teus apunts en **TXT o PDF** perquè l'agent treballi a partir d'aquell contingut.

Tot funciona a l'ordinador: les peticions i els documents **no s'envien a internet**. Només cal connexió per instal·lar el programa.

## Captures de pantalla

**Mentre treballa: l'orquestrador ha triat el tutor i es veu l'estat de cada especialista.**

![Mentre treballa: l'orquestrador ha triat el tutor i es veu l'estat de cada especialista.](docs/img/progres_ca.png)

**Resposta del tutor didàctic.**

![Resposta del tutor didàctic.](docs/img/tutor_ca.png)

**L'agent de diagrames dibuixa l'esquema sense connexió a internet.**

![L'agent de diagrames dibuixa l'esquema sense connexió a internet.](docs/img/diagrama_ca.png)

**L'examinador corregeix un test: el programa compara les lletres i el model n'explica els errors.**

![L'examinador corregeix un test: el programa compara les lletres i el model n'explica els errors.](docs/img/examen_ca.png)

**Selector d'idioma: català, castellà i anglès.**

![Selector d'idioma: català, castellà i anglès.](docs/img/idioma.png)

*Captures fetes amb el model `qwen3.5:4b` en un ordinador sense gràfica dedicada; les respostes són reals i poden contenir errors.*

## Requisits

- Windows 10 o 11 (provat a Windows 11). Recomanat: 16 GB de RAM.
- [Python](https://www.python.org/downloads/) 3.10 o més nou. En instal·lar-lo, marca la casella *Add python.exe to PATH*.
- [Ollama](https://ollama.com/download), el programa que executa els models de llenguatge.

## Instal·lació

> **Primera vegada?** Segueix el [tutorial d'instal·lació pas a pas](docs/installacio.md), amb els missatges que veuràs i solucions als problemes habituals. Aquí en tens el resum:

1. Descarrega aquest projecte (botó *Code → Download ZIP* a GitHub) i descomprimeix-lo.
2. Fes doble clic a **`instal·lar.bat`**. Aquest fitxer:
   - comprova que tens Python i Ollama (i, si falta alguna cosa, t'explica què has de fer);
   - crea l'entorn del programa i instal·la les biblioteques;
   - descarrega Mermaid (per dibuixar els diagrames sense internet);
   - si Ollama encara no té cap model, et pregunta quin vols. Prement Enter es baixa `qwen3.5:4b` (uns 3,4 GB), recomanat per a ordinadors de 16 GB. Si ja tens algun model, no en baixa cap.

Només cal fer-ho una vegada.

<details>
<summary>Instal·lació manual (sense el .bat)</summary>

```
ollama pull qwen3.5:4b
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m scripts.get_mermaid
```
</details>

## Com fer-la servir

Fes doble clic a **`iniciar.bat`**. S'obrirà l'aplicació al navegador (http://localhost:8501). No tanquis la finestra negra mentre la facis servir.

- **Escriu la petició** a la part de baix, per exemple: «Explica'm la fotosíntesi», «Fes-me 3 preguntes sobre la Revolució Francesa», «Fes-me un esquema de la cèl·lula» o «Revisa aquest text: ...». A la pantalla d'inici també hi ha quatre suggeriments que pots clicar.
- **Adjuntar apunts:** prem el botó **+** de la caixa de text i tria un fitxer TXT o PDF. Si el document és massa llarg per al model, només se'n passa la primera part i l'aplicació t'ho avisa. Els PDF escanejats (fets d'imatges) no es poden llegir.
- **Mentre treballa**, veuràs quins especialistes ha triat l'orquestrador i en quin estat és cadascun (en espera, treballant, fet). En un ordinador sense gràfica dedicada, una resposta pot tardar entre 30 segons i 3 minuts.
- **Respondre un test:** escriu una resposta per línia, per exemple `1-a`, `2-c` i, per a les preguntes obertes, `4: la teva resposta`.
- **Idioma:** clica la bandera de dalt de la barra lateral i tria català, castellà o anglès. Canvia la interfície i l'idioma de les respostes dels agents. Per defecte és el català.
- **Model:** el programa detecta els models que tens instal·lats a Ollama i, a la barra lateral, hi ha un selector per triar quin fan servir els agents.
- **Conversa nova** (barra lateral) esborra la conversa i comença de zero.
- **Registre d'activitat** (barra lateral) mostra totes les peticions, amb els agents que hi han intervingut i el temps que han tardat. Es guarda a `data/activity_log.jsonl`.

## Com triar un altre model

Tots els agents fan servir el mateix model. Per defecte és `qwen3.5:4b`, el model amb què s'han fet les proves, triat per a un ordinador de 16 GB de RAM sense gràfica dedicada. Però pots fer servir **qualsevol model instal·lat a Ollama**: el programa detecta tots els que tens i els mostra al selector **Model** de la barra lateral. Si en vols un de nou:

1. Baixa'l, per exemple: `ollama pull gemma3:4b` (la llista de models és a https://ollama.com/library).
2. A l'aplicació, tria'l al desplegable **Model** de la barra lateral. Canviar de model reinicia la conversa.

Orientació: un model de 4B paràmetres ocupa uns 3-4 GB i va bé amb 16 GB de RAM. Els models més grans responen millor, però són més lents i necessiten més memòria. L'orquestrador i l'examinador necessiten que el model sàpiga respondre en format JSON: els models molt petits (menys d'1B) poden fallar.

Per canviar el model **per defecte**, edita la línia `MODEL = "qwen3.5:4b"` de `config.py`.

## Des de la terminal

Amb l'entorn activat (`.venv\Scripts\activate`):

```
python -m scripts.chat                 # sistema complet; et deixa triar el model
python -m scripts.chat gemma3:4b       # sistema complet amb un model concret
python -m scripts.chat_tutor           # només el tutor didàctic
```

## Proves

Els scripts de proves desen els resultats (CSV per a Excel i TXT amb totes les respostes) a la carpeta `proves/`, que es crea a l'ordinador i no es publica en aquest repositori:

```
python -m scripts.run_tests [model]        # bateria completa: 5 temes, 4 agents, documents, orquestrador i comparativa amb un assistent únic (~1 h)
python -m scripts.run_exam_tests [model]   # proves de l'examinador: generació i correcció (~20 min)
```

Els documents de prova (apunts en TXT i PDF) són a `scripts/documents/`.

## Estructura

| Carpeta / fitxer | Funció |
|---|---|
| `config.py` | Configuració central: model per defecte, límits i paràmetres de generació |
| `core/ollama_client.py` | Única part que es comunica amb Ollama |
| `core/agent.py` | Classe base comuna a tots els agents (instruccions, historial, document adjunt) |
| `core/orchestrator.py` | Orquestrador: decideix els agents, els executa i integra els resultats |
| `core/documents.py` | Lectura de documents TXT i PDF, retallats a la finestra de context |
| `core/activity_log.py` | Registre d'activitat de cada petició |
| `agents/` | Un fitxer per agent, amb la seva identitat, color i instruccions |
| `app.py` | Interfície gràfica (Streamlit) |
| `ui/` | Estils, components, icones, banderes i textos de la interfície (català, castellà i anglès) |
| `core/languages.py` | Idiomes disponibles i norma perquè els agents responguin en l'idioma triat |
| `scripts/` | Xat per terminal, proves automatitzades i utilitats |
| `instal·lar.bat`, `iniciar.bat` | Instal·lació i arrencada a Windows |

## Limitacions conegudes

- Els models petits cometen errors de català i, de vegades, s'inventen dades. Cal revisar les respostes.
- La correcció de les preguntes obertes la fa el model i és només orientativa.
- Les instruccions dels agents són en català i en castellà; en anglès es fan servir les catalanes amb una norma d'idioma. Les proves de qualitat s'han fet en català.
- No hi ha memòria entre sessions: en tancar l'aplicació, la conversa es perd.
- Els documents llargs es retallen (no hi ha cerca per fragments, RAG).
