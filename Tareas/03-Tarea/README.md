# Producto punto con MPI

Desde la carpeta `03-Tarea`,  ejecute el programa con 1, 2, 4 y 8 procesos. Yo use lo siguiente, se que se puede que le haga el txt y así también sirve para el .py que me hace el .png, pero hice que me printera eso y ya trabaje lo demás.

```bash
mpic++ -O2 -std=c++11 producto_punto_mpi.cpp -o producto_punto_mpi
for p in 1 2 4 8; do
    mpirun -np "$p" ./producto_punto_mpi
done
```

