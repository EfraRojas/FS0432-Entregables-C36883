import matplotlib

matplotlib.use("TkAgg")
import matplotlib.pyplot as plt


def crear_animacion(ciudades, niveles, intentos, intervalo, giro):
    plt.ion()
    fig = plt.figure(figsize=(11, 8), layout="constrained")
    rejilla = fig.add_gridspec(2, 2, height_ratios=[2.4, 1])
    ejes = [fig.add_subplot(rejilla[0, i], projection="3d") for i in range(2)]
    ax_costo = fig.add_subplot(rejilla[1, 0])
    ax_temperatura = fig.add_subplot(rejilla[1, 1])
    fig.suptitle("TSP 3D", fontsize=15)
    colores = ["#E7872B", "#317EC2"]
    nombres = ["Ruta actual", "Mejor ruta encontrada"]
    lineas = []

    centro = [(min(c[i] for c in ciudades) + max(c[i] for c in ciudades)) / 2
              for i in range(3)]
    ancho = max(max(c[i] for c in ciudades) - min(c[i] for c in ciudades)
                for i in range(3))
    radio = max(0.55 * ancho, 0.1)
    for ax, color, nombre in zip(ejes, colores, nombres):
        ax.scatter(*zip(*ciudades), color="#263445", s=22, depthshade=False)
        ax.scatter(*ciudades[0], color="#C03830", marker="*", s=120,
                   depthshade=False, label="Inicio")
        linea, = ax.plot([], [], [], color=color, linewidth=1.6)
        lineas.append(linea)
        ax.set(xlim=(centro[0] - radio, centro[0] + radio),
               ylim=(centro[1] - radio, centro[1] + radio),
               zlim=(centro[2] - radio, centro[2] + radio),
               xlabel="x", ylabel="y", zlabel="z", title=nombre)
        ax.set_box_aspect((1, 1, 1))
        ax.legend(loc="upper left", frameon=False)

    curvas = [ax_costo.plot([], [], color=color, label=nombre)[0]
              for color, nombre in zip(colores, nombres)]
    ax_costo.set(xlim=(0, niveles * intentos), ylim=(0, 1),
                 xlabel="Intentos", ylabel="Longitud del recorrido cerrado")
    ax_costo.grid(alpha=0.2)
    ax_costo.legend(loc="upper right")
    curva_temperatura, = ax_temperatura.plot([], [], color="#5AAA46")
    ax_temperatura.set(xlim=(0, niveles * intentos),
                       xlabel="Intentos", ylabel="Temperatura")
    ax_temperatura.grid(alpha=0.2)
    pasos, costos, mejores, temperaturas = [], [], [], []

    def actualizar(k, T, ruta, costo, mejor, costo_mejor, aceptacion):
        if not plt.fignum_exists(fig.number):
            return False
        pasos.append(k * intentos)
        costos.append(costo)
        mejores.append(costo_mejor)
        temperaturas.append(T)
        for ax, linea, recorrido, nombre, valor in zip(
                ejes, lineas, [ruta, mejor], nombres, [costo, costo_mejor]):
            cerrada = list(recorrido) + [recorrido[0]]
            linea.set_data_3d(*zip(*(ciudades[i] for i in cerrada)))
            ax.view_init(elev=25, azim=-60 + giro * k)
            ax.set_title(f"{nombre} · D = {valor:.3f}")
        curvas[0].set_data(pasos, costos)
        curvas[1].set_data(pasos, mejores)
        curva_temperatura.set_data(pasos, temperaturas)
        if k == 0:
            ax_temperatura.set_ylim(0, T * 1.05)
        if costo > ax_costo.get_ylim()[1]:
            ax_costo.set_ylim(0, costo * 1.2)
        plt.pause(intervalo / 1000)
        return plt.fignum_exists(fig.number)

    return actualizar


def mostrar():
    plt.ioff()
    plt.show()
