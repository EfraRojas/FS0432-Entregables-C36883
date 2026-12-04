# Vibraciones nucleares con RK4 y omp4py



## Requisitos

Tener instalado **Python 3.11** con pip. Esta es la serie de Python que se usó en el experimento. Se usa NumPy, Matplotlib y omp4py 0.1, entonces tambien tomar en cuenta eso.

## Ejecución

Abra en una terminal la carpeta que contiene main.py, calculos.py y graficas.py. 
Eso le dara un outputs con ciertos datos que fueron utilizados para el analisis posterior.
**macOS o Linux**

```sh
.venv/bin/python -m pip install numpy matplotlib "omp4py==0.1"
.venv/bin/python main.py --hilos 1 2 4 8 --repeticiones 7
```


