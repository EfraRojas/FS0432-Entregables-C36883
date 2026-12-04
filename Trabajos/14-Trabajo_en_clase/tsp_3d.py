# from math import exp
import numpy as np

from animacion import crear_animacion, mostrar


N = 35
SEMILLA = 432
T0 = 0.5
GAMMA = 0.99
NIVELES = 600
INTENTOS = 100
INTERVALO = 50
GIRO = 0.8


def calcular_distancias(ciudades):
    n = len(ciudades)
    distancias = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            # Distancia euclidiana entre la ciudad i y la ciudad j
            distancias[i, j] = np.linalg.norm(ciudades[i] - ciudades[j])
    return distancias


def longitud(ruta, distancias):
    total = 0.0
    for i in range(len(ruta)):
        ciudad_anterior = ruta[i - 1]
        ciudad_actual = ruta[i]
        total += distancias[ciudad_anterior, ciudad_actual]
    return total


def generar_ruta_vecina(ruta, rng):
    nueva = ruta.copy()
    # Elegimos 2 posiciones distintas (sin tocar la posición 0) y las intercambiamos
    i, j = rng.choice(range(1, len(ruta)), size=2, replace=False)
    nueva[i], nueva[j] = nueva[j], nueva[i]
    return nueva


def recocido(ciudades, T0, gamma, niveles, intentos, semilla, actualizar):
    rng = np.random.default_rng(semilla)
    distancias = calcular_distancias(ciudades)

    # Ruta inicial: empieza en 0 y mezcla el resto de ciudades
    n = len(ciudades)
    ruta = np.arange(n)
    ruta[1:] = rng.permutation(ruta[1:])

    costo = longitud(ruta, distancias)
    mejor = ruta.copy()
    costo_mejor = costo
    T = T0

    actualizar(0, T, ruta, costo, mejor, costo_mejor, 0.0)

    for k in range(1, niveles + 1):
        aceptados = 0
        for _ in range(intentos):
            
            # esto es la parte de propuesta y cambio de costo
            nueva = generar_ruta_vecina(ruta, rng)
            costo_nuevo = longitud(nueva, distancias)
            delta = costo_nuevo - costo

            # esto es regla de metropolis y aceptaciones
            if delta <= 0:
                aceptar = True
            else:
                probabilidad = np.exp(-delta / T)
                aceptar = rng.random() < probabilidad

            if aceptar:
                ruta = nueva
                costo = costo_nuevo
                aceptados += 1

                # esto mejor solucion encontrada
                if costo < costo_mejor:
                    mejor = ruta.copy()
                    costo_mejor = costo
        tasa_aceptacion = aceptados / intentos
        actualizar(k, T, ruta, mejor, costo, costo_mejor, tasa_aceptacion)            
        T *= gamma

    return mejor.tolist(), costo_mejor


rng = np.random.default_rng(SEMILLA)
ciudades = rng.random((N, 3))

actualizar = crear_animacion(ciudades, NIVELES, INTENTOS, INTERVALO, GIRO)
mejor, costo_mejor = recocido(ciudades, T0, GAMMA, NIVELES, INTENTOS, SEMILLA, actualizar)

print(f"Mejor longitud: {costo_mejor:.6f}")
print("Mejor ruta:", mejor + [mejor[0]])
mostrar()