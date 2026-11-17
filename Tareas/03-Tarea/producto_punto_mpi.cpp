// Fuente del problema: tarea_03.pdf (N, funcion f e inicializacion de A y B).
// El reparto punto a punto adapta los pasos 4 a 6 de 02-suma_vectores.cpp.
// La reduccion de un escalar se basa en mpi_suma_de_numeros.cpp.
#include <mpi.h>
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <vector>

double f(double x) { return std::sin(x); }

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    const int N = 128000;
    const int base = N / size;
    const int resto = N % size;
    
    auto cantidad = [=](int p) { return base + (p < resto ? 1 : 0); };
    const int n_local = cantidad(rank);
    const int etiqueta_A = 0, etiqueta_B = 1;
    std::vector<double> local_A(n_local), local_B(n_local);

    if (rank == 0) {
        std::vector<double> A(N), B(N);
        for (int i = 0; i < N; ++i) {
            A[i] = f(static_cast<double>(i));
            B[i] = 2 * A[i];
        }
        std::copy_n(A.begin(), n_local, local_A.begin());
        std::copy_n(B.begin(), n_local, local_B.begin());
        int inicio = n_local;
        for (int p = 1; p < size; ++p) {
            int n = cantidad(p);
            if (n == 0) break;
            MPI_Send(A.data() + inicio, n, MPI_DOUBLE, p, etiqueta_A, MPI_COMM_WORLD);
            MPI_Send(B.data() + inicio, n, MPI_DOUBLE, p, etiqueta_B, MPI_COMM_WORLD);
            inicio += n;
        }
    } else if (n_local > 0) {
        MPI_Recv(local_A.data(), n_local, MPI_DOUBLE, 0, etiqueta_A, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
        MPI_Recv(local_B.data(), n_local, MPI_DOUBLE, 0, etiqueta_B, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
    }

    double parcial = 0.0;
    MPI_Barrier(MPI_COMM_WORLD);
    double inicio = MPI_Wtime();
    for (int i = 0; i < n_local; ++i) {
        parcial += local_A[i] * local_B[i];
    }
    double tiempo_local = MPI_Wtime() - inicio;

    double producto = 0.0, tiempo_maximo = 0.0;
    MPI_Reduce(&parcial, &producto, 1, MPI_DOUBLE, MPI_SUM, 0, MPI_COMM_WORLD);
    MPI_Reduce(&tiempo_local, &tiempo_maximo, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);
    if (rank == 0) {
        std::cout << std::setprecision(15) << "Producto punto: " << producto
                  << "\nProcesos: " << size << "\nTiempo del bucle (s): "
                  << tiempo_maximo << '\n';
    }
    MPI_Finalize();
    return 0;
}
