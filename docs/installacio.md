# Tutorial d'instal·lació

**Català** · [Español](instalacion.md) · [English](installation.md)

Aquesta guia explica, pas a pas, com instal·lar i obrir **Agents d'estudi** en un ordinador amb Windows, encara que no hagis instal·lat mai cap programa d'aquest tipus. Només cal fer-ho una vegada.

## Abans de començar

| Què cal | Detall |
|---|---|
| Sistema | Windows 10 o 11 (provat a Windows 11) |
| Memòria (RAM) | 16 GB recomanats. Amb 8 GB pot funcionar amb un model més petit, però anirà lent. |
| Espai lliure | Uns 5 GB: el model ocupa uns 3,4 GB i les biblioteques del programa, uns centenars de MB. |
| Internet | Només durant la instal·lació. Després, el programa funciona sense connexió. |
| Temps | 15-30 minuts, segons la velocitat de la connexió (el model és la descàrrega més gran). |

No cal cap targeta gràfica: el programa funciona amb el processador.

Cal instal·lar tres coses, en aquest ordre: **Python**, **Ollama** i el **programa**.

## Pas 1. Instal·lar Python

Python és el llenguatge en què està fet el programa.

1. Ves a https://www.python.org/downloads/ i descarrega la versió per a Windows (ha de ser la **3.10 o més nova**).
2. Obre el fitxer descarregat.
3. **Molt important:** si a la primera pantalla de l'instal·lador hi ha la casella **«Add python.exe to PATH»**, marca-la abans de continuar. Si no, el programa no trobarà Python.
4. Prem **Install Now** i espera que acabi.

> Si ja tens Python instal·lat, pots saltar aquest pas. L'instal·lador del programa comprovarà la versió.

## Pas 2. Instal·lar Ollama

Ollama és el programa que executa els models d'intel·ligència artificial a l'ordinador.

1. Ves a https://ollama.com/download i descarrega la versió per a Windows.
2. Obre el fitxer descarregat i segueix l'instal·lador.
3. En acabar, Ollama queda obert en segon pla: veuràs la seva icona (un cap de llama) a prop del rellotge, a la barra de tasques.

No cal que descarreguis cap model ara: ho farà l'instal·lador del programa.

## Pas 3. Descarregar el programa

1. A la pàgina del projecte a GitHub, prem el botó verd **Code** i després **Download ZIP**.
2. Ves a la carpeta de descàrregues, fes clic dret al ZIP i tria **Extreure-ho tot...**.
3. Tria on el vols desar (per exemple, a *Documents*) i prem **Extreure**.

> No obris els fitxers des de dins del ZIP sense extreure'l: la instal·lació no funcionaria.

Dins de la carpeta extreta hi ha, entre altres, els fitxers **`instal·lar.bat`** i **`iniciar.bat`**.

## Pas 4. Executar l'instal·lador

Fes doble clic a **`instal·lar.bat`**. S'obrirà una finestra negra.

> **Si Windows mostra un avís blau com «Windows ha protegit el PC»:** passa amb els fitxers descarregats d'internet. Prem **Més informació** i després **Executa igualment**.

L'instal·lador fa sis passos i t'explica cadascun a la pantalla:

| Missatge | Què fa |
|---|---|
| `[1/6] Comprovant Python...` | Busca Python 3.10 o més nou. |
| `[2/6] Comprovant Ollama...` | Busca Ollama i, si no està obert, l'engega. |
| `[3/6] Preparant l'entorn virtual...` | Crea la carpeta `.venv`, on es guarden les biblioteques del programa (així no es barregen amb altres programes). |
| `[4/6] Instal·lant les biblioteques...` | Descarrega les biblioteques (Streamlit, Pydantic, pypdf, Requests). Pot tardar uns minuts. |
| `[5/6] Descarregant Mermaid...` | Descarrega la biblioteca que dibuixa els diagrames, perquè després funcioni sense internet. |
| `[6/6] Comprovant els models d'Ollama...` | Mira si ja tens algun model. |

**Al pas 6**, si no tens cap model, et preguntarà quin vols:

```
Prem Enter per baixar qwen3.5:4b o escriu el nom d'un altre model:
```

- Prem **Enter** per baixar el recomanat, **qwen3.5:4b** (uns 3,4 GB). Veuràs una barra de progrés.
- Si l'ordinador té poca memòria, pots escriure el nom d'un model més petit, tal com surt a https://ollama.com/library (els que tenen 1-2B de paràmetres). Els models petits responen pitjor.

Si ja tenies algun model a Ollama, no en baixa cap: el podràs triar dins de l'aplicació.

Quan acaba, veuràs:

```
Instal·lació completada.
Per obrir l'aplicació, fes doble clic a iniciar.bat
```

Prem qualsevol tecla per tancar la finestra.

## Pas 5. Obrir l'aplicació

Fes doble clic a **`iniciar.bat`**. Cada vegada que vulguis fer servir el programa, ho faràs així.

1. S'obre una finestra negra amb el missatge `Obrint l'aplicació a http://localhost:8501`.
2. Al cap d'uns segons, s'obre l'aplicació al navegador.
3. **No tanquis la finestra negra** mentre facis servir el programa: és el que el fa funcionar. Quan acabis, tanca el navegador i la finestra negra.

## Pas 6. Comprovar que funciona

1. A la barra lateral, a baix de tot, hi ha d'haver un punt verd amb el text **Ollama connectat** i el nom del model.
2. Clica un dels quatre suggeriments de la pantalla d'inici (per exemple, «Explica'm la fotosíntesi pas a pas»).
3. Veuràs quins especialistes treballen i, al cap d'una estona, la resposta.

> **La primera resposta tarda més** (pot passar d'un minut), perquè Ollama ha de carregar el model a la memòria. Les següents van més ràpid. En un ordinador sense gràfica dedicada, una resposta normal tarda entre 30 segons i 3 minuts.

Per canviar l'idioma, clica la bandera de dalt de la barra lateral.

## Si alguna cosa falla

| Què veus | Què vol dir i què has de fer |
|---|---|
| `FALTA PYTHON` (o s'obre la Microsoft Store) | Python no està instal·lat o no és al PATH. Torna a fer el pas 1 i marca **«Add python.exe to PATH»**. Després torna a executar `instal·lar.bat`. |
| `FALTA OLLAMA` | Ollama no està instal·lat. Fes el pas 2 i torna a executar el `.bat`. |
| `OLLAMA NO RESPON` | Ollama està instal·lat però no s'ha pogut obrir. Obre **Ollama** des del menú Inicia, espera uns segons i torna-ho a provar. |
| `No s'han pogut instal·lar les biblioteques` | Normalment és un problema de connexió. Comprova internet i torna a executar `instal·lar.bat`. |
| `AVÍS: no s'ha pogut descarregar` (Mermaid) | El programa funciona igual, però els diagrames es mostraran com a text. Torna a executar `instal·lar.bat` més tard. |
| `No s'ha pogut baixar el model` | El nom del model és incorrecte o ha fallat la connexió. Torna a executar `instal·lar.bat` i prem Enter per baixar el recomanat. |
| `El programa encara no està instal·lat` (en obrir `iniciar.bat`) | Primer has d'executar `instal·lar.bat`. |
| El navegador no s'obre sol | Obre'l tu i ves a http://localhost:8501 |
| A la barra lateral surt **Ollama no està obert** (punt vermell) | Obre Ollama des del menú Inicia i recarrega la pàgina. |
| A la barra lateral surt **Ollama no té cap model instal·lat** | Torna a executar `instal·lar.bat`, o obre la finestra *Símbol del sistema* i escriu `ollama pull qwen3.5:4b`. |
| Les respostes són molt lentes | Tanca altres programes que facin servir molta memòria (navegadors amb moltes pestanyes, jocs...). També pots provar un model més petit. |

## Actualitzar el programa

1. Descarrega el ZIP nou i extreu-lo (pas 3).
2. Executa `instal·lar.bat` a la carpeta nova. Els models d'Ollama no es tornen a baixar.
3. Si vols conservar el registre d'activitat, copia la carpeta `data` de la carpeta antiga a la nova.

## Desinstal·lar

1. Esborra la carpeta del programa.
2. Per esborrar el model i alliberar uns 3,4 GB, obre el *Símbol del sistema* i escriu `ollama rm qwen3.5:4b`.
3. Si ja no els necessites, desinstal·la **Ollama** i **Python** des de *Configuració → Aplicacions*.
