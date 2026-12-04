"""Simulación de vibraciones nucleares y medición del barrido RK4."""
import argparse
from importlib.metadata import version
from pathlib import Path
import platform
import sys

from calculos import simular
from graficas import generar


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hilos", nargs="+", type=int, default=[1, 2, 4, 8])
    parser.add_argument("--repeticiones", type=int, default=5)
    parser.add_argument("--Z", type=int, default=82)
    parser.add_argument("--N", type=int, default=126)
    parser.add_argument("--d0", type=float, default=.2)
    parser.add_argument("--paso", type=float, default=.025)
    parser.add_argument("--salida", type=Path, default=Path("figuras"))
    args = parser.parse_args()
    gil_activo = getattr(sys, "_is_gil_enabled", lambda: True)()
    print(f"Python {platform.python_version()} | omp4py {version('omp4py')} | "
          f"GIL {'activo' if gil_activo else 'desactivado'} | {platform.machine()}")
    datos = simular(args)
    generar(datos, args.salida)


if __name__ == "__main__":
    main()
