import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def guardar(fig, carpeta, nombre):
    fig.savefig(carpeta/f"{nombre}.png", dpi=180, bbox_inches="tight")
    fig.savefig(carpeta/f"{nombre}.pdf", bbox_inches="tight")
    plt.close(fig)

azul, rojo = "#2563a6", "#d84a40"

def configurar():
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.grid": True,
                         "grid.alpha": .23, "figure.constrained_layout.use": True,
                         "savefig.facecolor": "white"})

def libre(salida, n, d0, tiempo, y, u, t, T, U, v):
    fig, ax = plt.subplots(2, 2, figsize=(11, 7))
    ax[0, 0].plot(tiempo, d0*y[:, 0], color=rojo, label="Protones")
    ax[0, 0].plot(tiempo, d0*y[:, 1], color=azul, label="Neutrones")
    ax[0, 0].set(xlabel="Tiempo (fm/c)", ylabel="Centro de distribución (fm)")
    ax[0, 0].legend()
    ax[0, 1].plot(tiempo, d0*u, label="RK4", color=azul)
    ax[0, 1].plot(tiempo, d0*np.cos(t), "--", color="black", label="Solución analítica")
    ax[0, 1].set(xlabel="Tiempo (fm/c)", ylabel="Separación d (fm)")
    ax[0, 1].legend()
    for yy, label in [(T, "Cinética interna"), (U, "Potencial"), (T+U, "Total")]:
        ax[1, 0].plot(tiempo, yy, label=label)
    ax[1, 0].set(xlabel="Tiempo (fm/c)", ylabel="Energía colectiva (MeV)")
    ax[1, 0].legend(fontsize=9)
    ax[1, 1].plot(d0*u, n.mu*n.w0*d0*v, color=azul)
    ax[1, 1].set(xlabel="d (fm)", ylabel="Momento relativo (MeV/c)")
    fig.suptitle(f"Oscilación libre | Z={n.Z}, N={n.N} | centro de masa en reposo")
    guardar(fig, salida, "01_oscilacion_libre")

def amortiguamiento(salida, curvas, tf, yf, ef, escala):
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for beta, td, yd in curvas:
        ax[0].plot(td, yd[:, 0], label=fr"$\beta={beta:g}$")
    ax[0].set(xlabel=r"$\tau=\omega_0 t$", ylabel=r"$d/d_0$", title="Regímenes de amortiguamiento")
    ax[0].legend()
    for yy, label in [(ef, "Energía E"), (yf[:, 2], "Disipación acumulada Q"),
                      (yf[:, 3], "Trabajo acumulado W"), (ef+yf[:, 2]-yf[:, 3], "E + Q - W")]:
        ax[1].plot(tf, yy*escala, label=label)
    ax[1].set(xlabel=r"$\tau=\omega_0 t$", ylabel="Energía (MeV)", title="Forzado: beta=0.12, f=0.08, r=0.95")
    ax[1].legend(fontsize=9)
    guardar(fig, salida, "02_amortiguamiento_balance")

def resonancia(salida, r, amplitud, fase, fase_exacta, f):
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    fino = np.linspace(.2, 1.8, 1200)
    for bb in [.08, .2, .5]:
        ax[0].plot(fino, f/np.sqrt((1-fino*fino)**2+(2*bb*fino)**2), label=fr"Analítica $\beta={bb}$")
    ax[0].plot(r[::3], amplitud[::3], "o", ms=3, color="black", label="RK4 beta=0.08")
    ax[0].set(xlabel=r"$r=\Omega/\omega_0$", ylabel=r"Amplitud $C/d_0$", title="Resonancia de desplazamiento, f=0.03")
    ax[0].legend(fontsize=9)
    ax[1].plot(r, fase_exacta, label="Analítica", color=azul)
    ax[1].plot(r[::3], fase[::3], "o", color="black", ms=3, label="RK4")
    ax[1].set(xlabel=r"$r=\Omega/\omega_0$", ylabel="Retraso de fase (rad)", title="Fase estacionaria, beta=0.08")
    ax[1].legend()
    guardar(fig, salida, "03_resonancia")

def comparacion(salida, nucleos, nombres, d0):
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    aa = np.linspace(40, 240, 300)
    ax[0].plot(aa, 31.2*aa**(-1/3)+20.6*aa**(-1/6), color=azul, label="Sistemática RIPL-2")
    for nuc, nom in zip(nucleos, nombres):
        ax[0].scatter(nuc.A, nuc.energia_gdr, color=rojo)
        ax[0].annotate(nom, (nuc.A, nuc.energia_gdr), xytext=(5, 8), textcoords="offset points", fontsize=9)
    ax[0].set(xlabel="Número másico A", ylabel=r"$E_{\rm GDR}$ (MeV)", title="Frecuencia calibrada; no validación experimental", ylim=(12, 22))
    ax[0].legend(fontsize=9)
    ancho = .36
    x = np.arange(4)
    ax[1].bar(x-ancho/2, [q.N/q.A*d0 for q in nucleos], ancho, label="Protones", color=rojo)
    ax[1].bar(x+ancho/2, [q.Z/q.A*d0 for q in nucleos], ancho, label="Neutrones", color=azul)
    ax[1].set(xticks=x, xticklabels=nombres, ylabel="Magnitud de amplitud (fm)", title=f"Centro de masa fijo; d0={d0:g} fm")
    ax[1].legend()
    guardar(fig, salida, "04_comparacion_nucleos")

def convergencia(salida, pasos, errores, orden, t, T, U):
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].loglog(pasos, errores, "o-", label=f"Error de estado; orden {orden:.4f}")
    ax[0].loglog(pasos, errores[-1]*(pasos/pasos[-1])**4, "--", label=r"Referencia $h^4$")
    ax[0].set(xlabel=r"Paso $h$ en $\tau$", ylabel="Error absoluto a tau=20", title="Convergencia de RK4")
    ax[0].legend(fontsize=9)
    ax[1].plot(t, (T+U)/(T[0]+U[0])-1, color=azul)
    ax[1].set(xlabel=r"$\tau$", ylabel=r"$(E-E_0)/E_0$", title="Deriva energética en seis períodos")
    ax[1].ticklabel_format(axis="y", style="sci", scilimits=(0, 0))
    guardar(fig, salida, "05_validacion")

def modos(salida, n):
    # Diagrama conceptual: no representa nucleones ni densidades microscopicas.
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.5))
    xx = np.linspace(-3, 3, 400)
    for a, titulo, centros in zip(ax, ["Traslación: omega = 0", "Vibración interna: omega = omega0"],
                                  [(.55, .55), (n.N/n.A*.8, -n.Z/n.A*.8)]):
        a.plot(xx, np.exp(-((xx-centros[0])/.85)**2), color=rojo, label="Protones")
        a.plot(xx, np.exp(-((xx-centros[1])/.85)**2), "--", color=azul, label="Neutrones")
        a.axvline(0, color="gray", lw=1)
        a.set(title=titulo, xlabel="Posición esquemática (sin escala física)", ylabel="Perfil normalizado ilustrativo")
        a.legend(fontsize=9)
    guardar(fig, salida, "06_modos_colectivos")


def generar(datos, salida):
    salida.mkdir(parents=True, exist_ok=True)
    configurar()
    libre(salida, *datos["libre"])
    amortiguamiento(salida, *datos["amortiguamiento"])
    resonancia(salida, *datos["resonancia"])
    comparacion(salida, *datos["comparacion"])
    convergencia(salida, *datos["convergencia"])
    modos(salida, *datos["modos"])
    print(f"Figuras guardadas en {salida.resolve()}")
