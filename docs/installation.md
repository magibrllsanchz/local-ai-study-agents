# Installation tutorial

[Català](installacio.md) · [Español](instalacion.md) · **English**

This guide explains, step by step, how to install and open **Study agents** on a Windows computer, even if you have never installed a program like this before. You only need to do it once.

> The installer and the black window show their messages in Catalan. This guide gives each message with its translation.

## Before you start

| What you need | Details |
|---|---|
| System | Windows 10 or 11 (tested on Windows 11) |
| Memory (RAM) | 16 GB recommended. With 8 GB it can work with a smaller model, but it will be slow. |
| Free space | About 5 GB: the model takes about 3.4 GB and the program's libraries a few hundred MB. |
| Internet | Only during installation. Afterwards, the program works offline. |
| Time | 15-30 minutes, depending on your connection speed (the model is the biggest download). |

You don't need a graphics card: the program runs on the processor.

You need to install three things, in this order: **Python**, **Ollama** and the **program**.

## Step 1. Install Python

Python is the programming language the program is written in.

1. Go to https://www.python.org/downloads/ and download the Windows version (it must be **3.10 or newer**).
2. Open the downloaded file.
3. **Very important:** if the first screen of the installer shows the **"Add python.exe to PATH"** checkbox, tick it before continuing. Otherwise, the program won't find Python.
4. Press **Install Now** and wait until it finishes.

> If you already have Python installed, you can skip this step. The program's installer will check the version.

## Step 2. Install Ollama

Ollama is the program that runs the artificial intelligence models on your computer.

1. Go to https://ollama.com/download and download the Windows version.
2. Open the downloaded file and follow the installer.
3. When it finishes, Ollama keeps running in the background: you'll see its icon (a llama's head) next to the clock, on the taskbar.

You don't need to download a model now: the program's installer will do it.

## Step 3. Download the program

1. On the project's GitHub page, press the green **Code** button and then **Download ZIP**.
2. Go to your downloads folder, right-click the ZIP and choose **Extract All...**.
3. Choose where to save it (for example, in *Documents*) and press **Extract**.

> Don't open the files from inside the ZIP without extracting it: the installation wouldn't work.

Inside the extracted folder you'll find, among others, the files **`instal·lar.bat`** (install) and **`iniciar.bat`** (start).

## Step 4. Run the installer

Double-click **`instal·lar.bat`**. A black window will open.

> **If Windows shows a blue warning like "Windows protected your PC":** this happens with files downloaded from the internet. Press **More info** and then **Run anyway**.

The installer goes through six steps and explains each one on screen:

| Message (in Catalan) | Translation | What it does |
|---|---|---|
| `[1/6] Comprovant Python...` | Checking Python | Looks for Python 3.10 or newer. |
| `[2/6] Comprovant Ollama...` | Checking Ollama | Looks for Ollama and, if it isn't running, starts it. |
| `[3/6] Preparant l'entorn virtual...` | Preparing the virtual environment | Creates the `.venv` folder, where the program's libraries are stored (so they don't mix with other programs). |
| `[4/6] Instal·lant les biblioteques...` | Installing the libraries | Downloads the libraries (Streamlit, Pydantic, pypdf, Requests). It may take a few minutes. |
| `[5/6] Descarregant Mermaid...` | Downloading Mermaid | Downloads the library that draws diagrams, so it later works offline. |
| `[6/6] Comprovant els models d'Ollama...` | Checking Ollama's models | Checks whether you already have a model. |

**In step 6**, if you don't have any model, it asks which one you want:

```
Prem Enter per baixar qwen3.5:4b o escriu el nom d'un altre model:
```

("Press Enter to download qwen3.5:4b or type the name of another model".)

- Press **Enter** to download the recommended one, **qwen3.5:4b** (about 3.4 GB). You'll see a progress bar.
- If your computer has little memory, you can type the name of a smaller model, exactly as it appears at https://ollama.com/library (those with 1-2B parameters). Small models give worse answers.

If you already had a model in Ollama, it doesn't download any: you can choose it inside the app.

When it finishes, you'll see:

```
Instal·lació completada.
Per obrir l'aplicació, fes doble clic a iniciar.bat
```

("Installation complete. To open the app, double-click iniciar.bat".) Press any key to close the window.

## Step 5. Open the app

Double-click **`iniciar.bat`**. You'll do this every time you want to use the program.

1. A black window opens with the message `Obrint l'aplicació a http://localhost:8501` ("Opening the app at...").
2. After a few seconds, the app opens in your browser.
3. **Don't close the black window** while you use the program: it's what keeps it running. When you finish, close the browser and the black window.

## Step 6. Check that it works

1. Click the flag at the top of the sidebar and choose **English**.
2. At the bottom of the sidebar there should be a green dot with the text **Ollama connected** and the model's name.
3. Click one of the four suggestions on the start screen (for example, "Explain photosynthesis to me step by step").
4. You'll see which specialists are working and, after a while, the answer.

> **The first answer takes longer** (it can take over a minute), because Ollama has to load the model into memory. The next ones are faster. On a computer without a dedicated graphics card, a normal answer takes between 30 seconds and 3 minutes.

## If something goes wrong

| What you see | What it means and what to do |
|---|---|
| `FALTA PYTHON` (Python is missing), or the Microsoft Store opens | Python isn't installed or isn't on the PATH. Repeat step 1 and tick **"Add python.exe to PATH"**. Then run `instal·lar.bat` again. |
| `FALTA OLLAMA` (Ollama is missing) | Ollama isn't installed. Do step 2 and run the `.bat` again. |
| `OLLAMA NO RESPON` (Ollama isn't responding) | Ollama is installed but couldn't be started. Open **Ollama** from the Start menu, wait a few seconds and try again. |
| `No s'han pogut instal·lar les biblioteques` (the libraries couldn't be installed) | Usually a connection problem. Check your internet and run `instal·lar.bat` again. |
| `AVÍS: no s'ha pogut descarregar` (warning: Mermaid couldn't be downloaded) | The program still works, but diagrams will be shown as text. Run `instal·lar.bat` again later. |
| `No s'ha pogut baixar el model` (the model couldn't be downloaded) | The model name is wrong or the connection failed. Run `instal·lar.bat` again and press Enter to download the recommended one. |
| `El programa encara no està instal·lat` (the program isn't installed yet), when opening `iniciar.bat` | Run `instal·lar.bat` first. |
| The browser doesn't open by itself | Open it yourself and go to http://localhost:8501 |
| The sidebar shows **Ollama is not running** (red dot) | Open Ollama from the Start menu and reload the page. |
| The sidebar shows **Ollama has no models installed** | Run `instal·lar.bat` again, or open *Command Prompt* and type `ollama pull qwen3.5:4b`. |
| Answers are very slow | Close other programs that use a lot of memory (browsers with many tabs, games...). You can also try a smaller model. |

## Updating the program

1. Download the new ZIP and extract it (step 3).
2. Run `instal·lar.bat` in the new folder. Ollama's models aren't downloaded again.
3. If you want to keep the activity log, copy the `data` folder from the old folder to the new one.

## Uninstalling

1. Delete the program's folder.
2. To delete the model and free about 3.4 GB, open *Command Prompt* and type `ollama rm qwen3.5:4b`.
3. If you no longer need them, uninstall **Ollama** and **Python** from *Settings → Apps*.
