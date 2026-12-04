# Vibraciones nucleares con RK4 y omp4py

Este proyecto simula el movimiento colectivo de protones y neutrones. Mide cuánto tarda un mismo barrido de 129 frecuencias al cambiar el número de hilos. Los tiempos aparecen en la terminal y las gráficas se guardan en la carpeta `figuras`.

## Requisitos

Instala **Python 3.11** con pip. Esta es la serie de Python usada en el experimento. Descarga Python desde [python.org](https://www.python.org/downloads/) si aún no lo tienes. Las dependencias son NumPy, Matplotlib y omp4py 0.1. El proyecto se ejecuta directamente con Python.

## Ejecutar

Descomprime el proyecto y abre una terminal en la carpeta que contiene `main.py`, `calculos.py` y `graficas.py`. Usa **uno** de los siguientes bloques según tu sistema. El primer comando crea un entorno aislado; los dos siguientes usan el Python de ese entorno.

**macOS o Linux**

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install numpy matplotlib "omp4py==0.1"
.venv/bin/python main.py --hilos 1 2 4 8 --repeticiones 7
```

**Windows (PowerShell)**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy matplotlib "omp4py==0.1"
.\.venv\Scripts\python.exe main.py --hilos 1 2 4 8 --repeticiones 7
```

Si ya usas un entorno activo de Python 3.11 con las dependencias instaladas, basta con ejecutar `python main.py --hilos 1 2 4 8 --repeticiones 7`.

## Qué verás

- Una línea con la versión de Python, la versión de omp4py y el estado del GIL.
- Los tiempos individuales y una tabla con la mediana, la aceleración y la eficiencia. Una aceleración mayor que 1 indica que el barrido terminó antes que con un hilo. En CPython 3.11, el GIL limita la ejecución simultánea del código Python que calcula las trayectorias.
- El mensaje `12 pruebas superadas`, el orden observado de RK4, los parámetros del núcleo y la posición del pico de resonancia.
- Seis figuras en PNG y PDF dentro de `figuras/`. Para conservar una corrida previa, añade por ejemplo `--salida figuras_segunda` al comando. Los tiempos se imprimen en pantalla.

## Archivos

| Archivo | Función |
|---|---|
| `main.py` | Lee las opciones y ejecuta la simulación y las gráficas. |
| `calculos.py` | Define el modelo, integra con RK4, distribuye las frecuencias con omp4py y mide los tiempos. |
| `graficas.py` | Genera y guarda las seis figuras. |

La configuración física por defecto es plomo-208, con 82 protones, 126 neutrones y paso adimensional 0.025. Para consultar todas las opciones, ejecuta el mismo comando de Python de tu sistema seguido de `main.py --help`.

## Informe

Abre `informe.pdf` para leer el estudio. Para editarlo, usa `informe.tex` y conserva la carpeta `figuras/` a su lado. Puedes subir el ZIP a Overleaf y seleccionar `informe.tex` como documento principal.
