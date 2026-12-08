# Study agents

[Català](README.md) · [Español](README.es.md) · **English**

Local AI agents to help you study.

Local multi-agent AI study assistant: an orchestrator chooses between a tutor, an examiner, a diagram maker and a text corrector to help you study. Runs locally with Ollama and open models (default: qwen3.5:4b), so your questions and notes stay on your computer. Built with Python + Streamlit.

![Study agents start screen](docs/img/inici_en.png)

## What it does

You type a request and an **orchestrator** decides which specialists should take part (at most three, one after another):

| Agent | What it does |
|---|---|
| Tutor | Explains concepts and answers questions step by step. |
| Examiner | Creates multiple-choice and open questions, and marks them. Multiple-choice answers are marked by the program; open answers by the model (approximate marking). |
| Diagram agent | Turns content into a diagram (Mermaid). |
| Proofreader | Reviews texts and assignments and suggests improvements. |

You can also attach your notes as **TXT or PDF** so the agent works from that content.

Everything runs on your computer: requests and documents are **not sent to the internet**. You only need a connection to install the program.

## Screenshots

**While it works: the orchestrator has chosen the tutor and you can see each specialist's status.**

![While it works: the orchestrator has chosen the tutor and you can see each specialist's status.](docs/img/progres_en.png)

**The tutor's answer.**

![The tutor's answer.](docs/img/tutor_en.png)

**The diagram agent draws the diagram without an internet connection.**

![The diagram agent draws the diagram without an internet connection.](docs/img/diagrama_en.png)

**The examiner marks a quiz: the program compares the letters and the model explains the mistakes.**

![The examiner marks a quiz: the program compares the letters and the model explains the mistakes.](docs/img/examen_en.png)

**Language selector: Catalan, Spanish and English.**

![Language selector: Catalan, Spanish and English.](docs/img/idioma.png)

*Screenshots taken with the `qwen3.5:4b` model on a computer without a dedicated graphics card; the answers are real and may contain mistakes.*

## Requirements

- Windows 10 or 11 (tested on Windows 11). Recommended: 16 GB of RAM.
- [Python](https://www.python.org/downloads/) 3.10 or newer. When installing it, tick *Add python.exe to PATH*.
- [Ollama](https://ollama.com/download), the program that runs the language models.

## Installation

> **First time?** Follow the [step-by-step installation tutorial](docs/installation.md), with the messages you'll see and fixes for common problems. Here's the summary:

1. Download this project (*Code → Download ZIP* on GitHub) and unzip it.
2. Double-click **`instal·lar.bat`** (the installer messages are in Catalan). This file:
   - checks that you have Python and Ollama (and, if something is missing, tells you what to do);
   - creates the program's environment and installs the libraries;
   - downloads Mermaid (to draw diagrams without internet);
   - if Ollama has no model yet, asks which one you want. Pressing Enter downloads `qwen3.5:4b` (about 3.4 GB), recommended for 16 GB computers. If you already have a model, it doesn't download any.

You only need to do this once.

<details>
<summary>Manual installation (without the .bat)</summary>

```
ollama pull qwen3.5:4b
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m scripts.get_mermaid
```
</details>

## How to use it

Double-click **`iniciar.bat`**. The app opens in your browser (http://localhost:8501). Don't close the black window while you're using it.

- **Language:** click the flag at the top of the sidebar and choose Catalan, Spanish or English. It changes the interface and the language of the agents' answers. The default is Catalan.
- **Type your request** at the bottom, for example: "Explain photosynthesis to me", "Give me 3 questions about the French Revolution", "Make me a diagram of the cell" or "Check this text: ...". The start screen also has four suggestions you can click.
- **Attach notes:** press the **+** button in the text box and choose a TXT or PDF file. If the document is too long for the model, only the first part is used and the app tells you. Scanned PDFs (made of images) can't be read.
- **While it works**, you'll see which specialists the orchestrator chose and the state of each one (waiting, working, done). On a computer without a dedicated graphics card, an answer can take between 30 seconds and 3 minutes.
- **Answering a quiz:** write one answer per line, for example `1-a`, `2-c` and, for open questions, `4: your answer`.
- **Model:** the program detects the models you have installed in Ollama, and the sidebar has a selector to choose which one the agents use.
- **New chat** (sidebar) clears the conversation and starts again.
- **Activity log** (sidebar) shows every request, with the agents involved and how long they took. It is saved in `data/activity_log.jsonl`.

## Choosing another model

All agents use the same model. The default is `qwen3.5:4b`, the model used for testing, chosen for a computer with 16 GB of RAM and no dedicated graphics card. But you can use **any model installed in Ollama**: the program detects all the ones you have and lists them in the **Model** selector in the sidebar. If you want a new one:

1. Download it, for example: `ollama pull gemma3:4b` (the model list is at https://ollama.com/library).
2. In the app, choose it in the **Model** drop-down in the sidebar. Changing the model starts a new chat.

As a guide: a 4B-parameter model takes about 3-4 GB and works well with 16 GB of RAM. Bigger models answer better, but they are slower and need more memory. The orchestrator and the examiner need the model to be able to answer in JSON format: very small models (under 1B) may fail.

To change the **default** model, edit the line `MODEL = "qwen3.5:4b"` in `config.py`.

## From the terminal

With the environment activated (`.venv\Scripts\activate`). The terminal scripts are in Catalan:

```
python -m scripts.chat                 # full system; lets you choose the model
python -m scripts.chat gemma3:4b       # full system with a specific model
python -m scripts.chat_tutor           # tutor only
```

## Tests

The test scripts save their results (CSV for Excel and TXT with every answer) in the `proves/` folder, which is created on your computer and is not published in this repository:

```
python -m scripts.run_tests [model]        # full battery: 5 topics, 4 agents, documents, orchestrator and comparison with a single assistant (~1 h)
python -m scripts.run_exam_tests [model]   # examiner tests: generation and marking (~20 min)
```

The test documents (notes in TXT and PDF) are in `scripts/documents/`. The test requests are in Catalan.

## Structure

| Folder / file | Purpose |
|---|---|
| `config.py` | Central settings: default model, limits and generation parameters |
| `core/ollama_client.py` | The only part that talks to Ollama |
| `core/agent.py` | Base class shared by all agents (instructions, history, attached document) |
| `core/orchestrator.py` | Orchestrator: chooses the agents, runs them and combines the results |
| `core/documents.py` | Reads TXT and PDF documents, trimmed to fit the context window |
| `core/activity_log.py` | Activity log for each request |
| `core/languages.py` | Available languages and the rule that makes agents answer in the chosen language |
| `agents/` | One file per agent, with its identity, colour and instructions |
| `app.py` | Graphical interface (Streamlit) |
| `ui/` | Styles, components, icons, flags and interface texts (Catalan, Spanish and English) |
| `scripts/` | Terminal chat, automated tests and utilities |
| `instal·lar.bat`, `iniciar.bat` | Installation and start-up on Windows |

The code is commented in Catalan.

## Known limitations

- Small models make language mistakes and sometimes make up facts. Check the answers.
- Open questions are marked by the model, so the marking is only approximate.
- The agents' instructions are written in Catalan and Spanish; in English the Catalan ones are used with a language rule. Quality testing was done in Catalan.
- There is no memory between sessions: when you close the app, the conversation is lost.
- Long documents are trimmed (there is no chunk search, RAG).
