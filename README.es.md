# Agentes de estudio

[Català](README.md) · **Español** · [English](README.en.md)

Agentes de IA locales para ayudarte a estudiar.

Sistema de inteligencia artificial local basado en una arquitectura multiagente, con distintos agentes especializados que colaboran entre sí para facilitar y mejorar el proceso de estudio. Funciona con modelos de lenguaje locales y está pensado para ofrecer herramientas de aprendizaje de forma privada y personalizada.

![Pantalla de inicio de Agentes de estudio](docs/img/inici_es.png)

## Qué hace

Escribes una petición y un **orquestador** decide qué especialistas deben intervenir (como máximo tres, uno detrás de otro):

| Agente | Qué hace |
|---|---|
| Tutor didáctico | Explica conceptos y resuelve dudas paso a paso. |
| Examinador | Crea preguntas tipo test y abiertas, y las corrige. Las de test las corrige el programa; las abiertas, el modelo (corrección orientativa). |
| Agente de diagramas | Convierte un contenido en un esquema (Mermaid). |
| Agente corrector | Revisa textos y trabajos y propone mejoras. |

También puedes adjuntar tus apuntes en **TXT o PDF** para que el agente trabaje a partir de ese contenido.

Todo funciona en tu ordenador: las peticiones y los documentos **no se envían a internet**. Solo hace falta conexión para instalar el programa.

## Capturas de pantalla

**Mientras trabaja: el orquestador ha elegido al tutor y se ve el estado de cada especialista.**

![Mientras trabaja: el orquestador ha elegido al tutor y se ve el estado de cada especialista.](docs/img/progres_es.png)

**Respuesta del tutor didáctico.**

![Respuesta del tutor didáctico.](docs/img/tutor_es.png)

**El agente de diagramas dibuja el esquema sin conexión a internet.**

![El agente de diagramas dibuja el esquema sin conexión a internet.](docs/img/diagrama_es.png)

**Selector de idioma: catalán, español e inglés.**

![Selector de idioma: catalán, español e inglés.](docs/img/idioma.png)

*Capturas hechas con el modelo `qwen3.5:4b` en un ordenador sin tarjeta gráfica dedicada; las respuestas son reales y pueden contener errores.*

## Requisitos

- Windows 10 u 11 (probado en Windows 11). Recomendado: 16 GB de RAM.
- [Python](https://www.python.org/downloads/) 3.10 o más reciente. Al instalarlo, marca la casilla *Add python.exe to PATH*.
- [Ollama](https://ollama.com/download), el programa que ejecuta los modelos de lenguaje.

## Instalación

> **¿Primera vez?** Sigue el [tutorial de instalación paso a paso](docs/instalacion.md), con los mensajes que verás y soluciones a los problemas habituales. Aquí tienes el resumen:

1. Descarga este proyecto (botón *Code → Download ZIP* en GitHub) y descomprímelo.
2. Haz doble clic en **`instal·lar.bat`** (los mensajes del instalador están en catalán). Este archivo:
   - comprueba que tienes Python y Ollama (y, si falta algo, te explica qué hacer);
   - crea el entorno del programa e instala las bibliotecas;
   - descarga Mermaid (para dibujar los diagramas sin internet);
   - si Ollama todavía no tiene ningún modelo, te pregunta cuál quieres. Pulsando Enter se descarga `qwen3.5:4b` (unos 3,4 GB), recomendado para ordenadores de 16 GB. Si ya tienes algún modelo, no descarga ninguno.

Solo hay que hacerlo una vez.

<details>
<summary>Instalación manual (sin el .bat)</summary>

```
ollama pull qwen3.5:4b
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m scripts.get_mermaid
```
</details>

## Cómo usarlo

Haz doble clic en **`iniciar.bat`**. La aplicación se abrirá en el navegador (http://localhost:8501). No cierres la ventana negra mientras la uses.

- **Idioma:** haz clic en la bandera de arriba de la barra lateral y elige catalán, español o inglés. Cambia la interfaz y el idioma de las respuestas de los agentes. Por defecto es el catalán.
- **Escribe la petición** en la parte de abajo, por ejemplo: «Explícame la fotosíntesis», «Hazme 3 preguntas sobre la Revolución Francesa», «Hazme un esquema de la célula» o «Revisa este texto: ...». En la pantalla de inicio también hay cuatro sugerencias que puedes pulsar.
- **Adjuntar apuntes:** pulsa el botón **+** del cuadro de texto y elige un archivo TXT o PDF. Si el documento es demasiado largo para el modelo, solo se usa la primera parte y la aplicación te avisa. Los PDF escaneados (hechos de imágenes) no se pueden leer.
- **Mientras trabaja**, verás qué especialistas ha elegido el orquestador y en qué estado está cada uno (en espera, trabajando, hecho). En un ordenador sin tarjeta gráfica dedicada, una respuesta puede tardar entre 30 segundos y 3 minutos.
- **Responder un test:** escribe una respuesta por línea, por ejemplo `1-a`, `2-c` y, para las preguntas abiertas, `4: tu respuesta`.
- **Modelo:** el programa detecta los modelos que tienes instalados en Ollama y, en la barra lateral, hay un selector para elegir cuál usan los agentes.
- **Nueva conversación** (barra lateral) borra la conversación y empieza de cero.
- **Registro de actividad** (barra lateral) muestra todas las peticiones, con los agentes que han intervenido y el tiempo que han tardado. Se guarda en `data/activity_log.jsonl`.

## Cómo elegir otro modelo

Todos los agentes usan el mismo modelo. Por defecto es `qwen3.5:4b`, el modelo con el que se han hecho las pruebas, elegido para un ordenador de 16 GB de RAM sin tarjeta gráfica dedicada. Pero puedes usar **cualquier modelo instalado en Ollama**: el programa detecta todos los que tienes y los muestra en el selector **Modelo** de la barra lateral. Si quieres uno nuevo:

1. Descárgalo, por ejemplo: `ollama pull gemma3:4b` (la lista de modelos está en https://ollama.com/library).
2. En la aplicación, elígelo en el desplegable **Modelo** de la barra lateral. Cambiar de modelo reinicia la conversación.

Orientación: un modelo de 4B parámetros ocupa unos 3-4 GB y funciona bien con 16 GB de RAM. Los modelos más grandes responden mejor, pero son más lentos y necesitan más memoria. El orquestador y el examinador necesitan que el modelo sepa responder en formato JSON: los modelos muy pequeños (menos de 1B) pueden fallar.

Para cambiar el modelo **por defecto**, edita la línea `MODEL = "qwen3.5:4b"` de `config.py`.

## Desde la terminal

Con el entorno activado (`.venv\Scripts\activate`). Los scripts de terminal están en catalán:

```
python -m scripts.chat                 # sistema completo; te deja elegir el modelo
python -m scripts.chat gemma3:4b       # sistema completo con un modelo concreto
python -m scripts.chat_tutor           # solo el tutor didáctico
```

## Pruebas

Los scripts de pruebas guardan los resultados (CSV para Excel y TXT con todas las respuestas) en la carpeta `proves/`, que se crea en tu ordenador y no se publica en este repositorio:

```
python -m scripts.run_tests [modelo]        # batería completa: 5 temas, 4 agentes, documentos, orquestador y comparativa con un asistente único (~1 h)
python -m scripts.run_exam_tests [modelo]   # pruebas del examinador: generación y corrección (~20 min)
```

Los documentos de prueba (apuntes en TXT y PDF) están en `scripts/documents/`. Las peticiones de las pruebas están en catalán.

## Estructura

| Carpeta / archivo | Función |
|---|---|
| `config.py` | Configuración central: modelo por defecto, límites y parámetros de generación |
| `core/ollama_client.py` | Única parte que se comunica con Ollama |
| `core/agent.py` | Clase base común a todos los agentes (instrucciones, historial, documento adjunto) |
| `core/orchestrator.py` | Orquestador: decide los agentes, los ejecuta e integra los resultados |
| `core/documents.py` | Lectura de documentos TXT y PDF, recortados a la ventana de contexto |
| `core/activity_log.py` | Registro de actividad de cada petición |
| `core/languages.py` | Idiomas disponibles y norma para que los agentes respondan en el idioma elegido |
| `agents/` | Un archivo por agente, con su identidad, color e instrucciones |
| `app.py` | Interfaz gráfica (Streamlit) |
| `ui/` | Estilos, componentes, iconos, banderas y textos de la interfaz (catalán, español e inglés) |
| `scripts/` | Chat por terminal, pruebas automatizadas y utilidades |
| `instal·lar.bat`, `iniciar.bat` | Instalación y arranque en Windows |

El código está comentado en catalán.

## Limitaciones conocidas

- Los modelos pequeños cometen errores de idioma y, a veces, se inventan datos. Hay que revisar las respuestas.
- La corrección de las preguntas abiertas la hace el modelo y es solo orientativa.
- Las instrucciones de los agentes están en catalán y en español; en inglés se usan las catalanas con una norma de idioma. Las pruebas de calidad se han hecho en catalán.
- No hay memoria entre sesiones: al cerrar la aplicación, la conversación se pierde.
- Los documentos largos se recortan (no hay búsqueda por fragmentos, RAG).
