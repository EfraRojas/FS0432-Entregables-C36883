# Trabajo en clase 14 — Recocido simulado para el TSP en 3D

## Resultados

Las dos ejecuciones dieron la misma mejor longitud, **9.484968**, y la misma ruta cerrada.

```text
[0, 29, 19, 17, 30, 16, 20, 33, 18, 34, 1, 8, 12, 4, 25, 26, 9, 28,
 5, 27, 14, 3, 15, 2, 23, 10, 6, 22, 31, 32, 11, 7, 13, 21, 24, 0]
```



## Análisis

**a) ¿Por qué puede aumentar la longitud de la ruta actual mientras que la mejor longitud solo puede mantenerse o disminuir?**

Por que la regla de metropolis deja aceptar una ruta más larga, entonces aumenta la longitud actual y el algoritmo puede explorar otros recorridos, la longitud mas buena se guarda por separado y solo se actualiza cuando aparece una ruta más corta, or eso se conserva incluso si luego se acepta una ruta de mayor costo.

**b) ¿Cómo influye el enfriamiento en la aceptación de aumentos de costo? ¿La ausencia de mejoras al final demuestra que se encontró el óptimo global?**

Para un mismo aumento de longitud $\Delta D>0$, la probabilidad de aceptación es $p=\exp(-\Delta D/T)$, entonces cuando la temperatura disminuye, el exponente se vuelve más grande negativamente y esa probabilidad disminuye. 
Es por eso, wue es menos probable aceptar un paso que alargue temporalmente el recorrido, entonces al no haber mejoras indica que durante esos intentos no se encontró unas ruta más corta.
