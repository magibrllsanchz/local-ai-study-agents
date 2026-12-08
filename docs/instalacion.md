# Tutorial de instalación

[Català](installacio.md) · **Español** · [English](installation.md)

Esta guía explica, paso a paso, cómo instalar y abrir **Agentes de estudio** en un ordenador con Windows, aunque nunca hayas instalado un programa de este tipo. Solo hay que hacerlo una vez.

> Los mensajes del instalador y de la ventana negra están en catalán. En esta guía tienes cada mensaje con su traducción.

## Antes de empezar

| Qué necesitas | Detalle |
|---|---|
| Sistema | Windows 10 u 11 (probado en Windows 11) |
| Memoria (RAM) | 16 GB recomendados. Con 8 GB puede funcionar con un modelo más pequeño, pero irá lento. |
| Espacio libre | Unos 5 GB: el modelo ocupa unos 3,4 GB y las bibliotecas del programa, unos cientos de MB. |
| Internet | Solo durante la instalación. Después, el programa funciona sin conexión. |
| Tiempo | 15-30 minutos, según la velocidad de la conexión (el modelo es la descarga más grande). |

No hace falta tarjeta gráfica: el programa funciona con el procesador.

Hay que instalar tres cosas, en este orden: **Python**, **Ollama** y el **programa**.

## Paso 1. Instalar Python

Python es el lenguaje en el que está hecho el programa.

1. Ve a https://www.python.org/downloads/ y descarga la versión para Windows (tiene que ser la **3.10 o más reciente**).
2. Abre el archivo descargado.
3. **Muy importante:** si en la primera pantalla del instalador aparece la casilla **«Add python.exe to PATH»**, márcala antes de continuar. Si no, el programa no encontrará Python.
4. Pulsa **Install Now** y espera a que termine.

> Si ya tienes Python instalado, puedes saltarte este paso. El instalador del programa comprobará la versión.

## Paso 2. Instalar Ollama

Ollama es el programa que ejecuta los modelos de inteligencia artificial en el ordenador.

1. Ve a https://ollama.com/download y descarga la versión para Windows.
2. Abre el archivo descargado y sigue el instalador.
3. Al terminar, Ollama queda abierto en segundo plano: verás su icono (una cabeza de llama) cerca del reloj, en la barra de tareas.

No hace falta que descargues ningún modelo ahora: lo hará el instalador del programa.

## Paso 3. Descargar el programa

1. En la página del proyecto en GitHub, pulsa el botón verde **Code** y después **Download ZIP**.
2. Ve a la carpeta de descargas, haz clic derecho en el ZIP y elige **Extraer todo...**.
3. Elige dónde guardarlo (por ejemplo, en *Documentos*) y pulsa **Extraer**.

> No abras los archivos desde dentro del ZIP sin extraerlo: la instalación no funcionaría.

Dentro de la carpeta extraída están, entre otros, los archivos **`instal·lar.bat`** (instalar) e **`iniciar.bat`** (iniciar).

## Paso 4. Ejecutar el instalador

Haz doble clic en **`instal·lar.bat`**. Se abrirá una ventana negra.

> **Si Windows muestra un aviso azul como «Windows protegió su PC»:** ocurre con los archivos descargados de internet. Pulsa **Más información** y después **Ejecutar de todas formas**.

El instalador hace seis pasos y te explica cada uno en la pantalla:

| Mensaje (en catalán) | Traducción | Qué hace |
|---|---|---|
| `[1/6] Comprovant Python...` | Comprobando Python | Busca Python 3.10 o más reciente. |
| `[2/6] Comprovant Ollama...` | Comprobando Ollama | Busca Ollama y, si no está abierto, lo pone en marcha. |
| `[3/6] Preparant l'entorn virtual...` | Preparando el entorno virtual | Crea la carpeta `.venv`, donde se guardan las bibliotecas del programa (así no se mezclan con otros programas). |
| `[4/6] Instal·lant les biblioteques...` | Instalando las bibliotecas | Descarga las bibliotecas (Streamlit, Pydantic, pypdf, Requests). Puede tardar unos minutos. |
| `[5/6] Descarregant Mermaid...` | Descargando Mermaid | Descarga la biblioteca que dibuja los diagramas, para que después funcione sin internet. |
| `[6/6] Comprovant els models d'Ollama...` | Comprobando los modelos de Ollama | Mira si ya tienes algún modelo. |

**En el paso 6**, si no tienes ningún modelo, te preguntará cuál quieres:

```
Prem Enter per baixar qwen3.5:4b o escriu el nom d'un altre model:
```

(«Pulsa Enter para descargar qwen3.5:4b o escribe el nombre de otro modelo».)

- Pulsa **Enter** para descargar el recomendado, **qwen3.5:4b** (unos 3,4 GB). Verás una barra de progreso.
- Si el ordenador tiene poca memoria, puedes escribir el nombre de un modelo más pequeño, tal como aparece en https://ollama.com/library (los que tienen 1-2B de parámetros). Los modelos pequeños responden peor.

Si ya tenías algún modelo en Ollama, no descarga ninguno: podrás elegirlo dentro de la aplicación.

Cuando termina, verás:

```
Instal·lació completada.
Per obrir l'aplicació, fes doble clic a iniciar.bat
```

(«Instalación completada. Para abrir la aplicación, haz doble clic en iniciar.bat».) Pulsa cualquier tecla para cerrar la ventana.

## Paso 5. Abrir la aplicación

Haz doble clic en **`iniciar.bat`**. Cada vez que quieras usar el programa, lo harás así.

1. Se abre una ventana negra con el mensaje `Obrint l'aplicació a http://localhost:8501` («Abriendo la aplicación en...»).
2. Al cabo de unos segundos, la aplicación se abre en el navegador.
3. **No cierres la ventana negra** mientras uses el programa: es lo que lo hace funcionar. Cuando termines, cierra el navegador y la ventana negra.

## Paso 6. Comprobar que funciona

1. Haz clic en la bandera de arriba de la barra lateral y elige **Español**.
2. En la barra lateral, abajo del todo, debe haber un punto verde con el texto **Ollama conectado** y el nombre del modelo.
3. Pulsa una de las cuatro sugerencias de la pantalla de inicio (por ejemplo, «Explícame la fotosíntesis paso a paso»).
4. Verás qué especialistas trabajan y, al cabo de un rato, la respuesta.

> **La primera respuesta tarda más** (puede pasar de un minuto), porque Ollama tiene que cargar el modelo en la memoria. Las siguientes van más rápido. En un ordenador sin tarjeta gráfica dedicada, una respuesta normal tarda entre 30 segundos y 3 minutos.

## Si algo falla

| Qué ves | Qué significa y qué tienes que hacer |
|---|---|
| `FALTA PYTHON` (o se abre la Microsoft Store) | Python no está instalado o no está en el PATH. Repite el paso 1 y marca **«Add python.exe to PATH»**. Después vuelve a ejecutar `instal·lar.bat`. |
| `FALTA OLLAMA` | Ollama no está instalado. Haz el paso 2 y vuelve a ejecutar el `.bat`. |
| `OLLAMA NO RESPON` (Ollama no responde) | Ollama está instalado pero no se ha podido abrir. Abre **Ollama** desde el menú Inicio, espera unos segundos y vuelve a intentarlo. |
| `No s'han pogut instal·lar les biblioteques` (no se han podido instalar las bibliotecas) | Normalmente es un problema de conexión. Comprueba internet y vuelve a ejecutar `instal·lar.bat`. |
| `AVÍS: no s'ha pogut descarregar` (aviso: no se ha podido descargar Mermaid) | El programa funciona igual, pero los diagramas se mostrarán como texto. Vuelve a ejecutar `instal·lar.bat` más tarde. |
| `No s'ha pogut baixar el model` (no se ha podido descargar el modelo) | El nombre del modelo es incorrecto o ha fallado la conexión. Vuelve a ejecutar `instal·lar.bat` y pulsa Enter para descargar el recomendado. |
| `El programa encara no està instal·lat` (el programa todavía no está instalado), al abrir `iniciar.bat` | Primero tienes que ejecutar `instal·lar.bat`. |
| El navegador no se abre solo | Ábrelo tú y ve a http://localhost:8501 |
| En la barra lateral aparece **Ollama no está abierto** (punto rojo) | Abre Ollama desde el menú Inicio y recarga la página. |
| En la barra lateral aparece **Ollama no tiene ningún modelo instalado** | Vuelve a ejecutar `instal·lar.bat`, o abre el *Símbolo del sistema* y escribe `ollama pull qwen3.5:4b`. |
| Las respuestas son muy lentas | Cierra otros programas que usen mucha memoria (navegadores con muchas pestañas, juegos...). También puedes probar un modelo más pequeño. |

## Actualizar el programa

1. Descarga el ZIP nuevo y extráelo (paso 3).
2. Ejecuta `instal·lar.bat` en la carpeta nueva. Los modelos de Ollama no se vuelven a descargar.
3. Si quieres conservar el registro de actividad, copia la carpeta `data` de la carpeta antigua a la nueva.

## Desinstalar

1. Borra la carpeta del programa.
2. Para borrar el modelo y liberar unos 3,4 GB, abre el *Símbolo del sistema* y escribe `ollama rm qwen3.5:4b`.
3. Si ya no los necesitas, desinstala **Ollama** y **Python** desde *Configuración → Aplicaciones*.
