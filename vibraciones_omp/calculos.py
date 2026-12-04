from dataclasses import dataclass

from math import cos
from statistics import median
from time import perf_counter

import numpy as np
from omp4py import omp, omp_get_num_threads, omp_set_num_threads

HBARC = 197.3269804  # MeV fm
MNUCLEON = 939.0    # MeV/c^2; aproximacion mp=mn, no masas atomicas
FM_C_SECONDS = 3.33564095198152e-24


@dataclass(frozen=True)
class Nucleo:
    Z: int
    N: int

    def __post_init__(self):
        if self.Z <= 0 or self.N <= 0 or self.A < 40:
            raise ValueError("Se requiere Z>0, N>0 y A=Z+N>=40.")

    @property
    def A(self):
        return self.Z + self.N

    @property
    def mu(self):
        return MNUCLEON * self.Z * self.N / self.A

    @property
    def energia_gdr(self):
        return 31.2 * self.A**(-1/3) + 20.6 * self.A**(-1/6)

    @property
    def w0(self):
        return self.energia_gdr / HBARC

    @property
    def k(self):
        return self.mu * self.w0**2

def integrar(rhs, y0, fin, paso):
    #Runge-Kutta de cuarto orden
    if fin <= 0 or paso <= 0:
        raise ValueError("El tiempo final y el paso deben ser positivos")
    n = int(np.ceil(fin / paso))
    t = np.linspace(0., fin, n + 1)
    h = t[1] - t[0]
    y0 = np.asarray(y0, dtype=float)
    y = np.empty((n + 1,) + y0.shape)
    y[0] = y0
    for i in range(n):
        ti, yi = t[i], y[i]
        a = rhs(ti, yi)
        b = rhs(ti + h/2, yi + h*a/2)
        c = rhs(ti + h/2, yi + h*b/2)
        d = rhs(ti + h, yi + h*c)
        y[i+1] = yi + h*(a + 2*b + 2*c + d)/6
    if not np.all(np.isfinite(y)):
        raise FloatingPointError("La integracion produjo valores no finitos")
    return t, y


def sistema_completo(nucleo):
    #Estado [xp/d0,xn/d0,vp/(w0*d0),vn/(w0*d0)]
    def rhs(t, y):
        d = y[0] - y[1]
        return np.array([y[2], y[3], -nucleo.N/nucleo.A*d,
                         nucleo.Z/nucleo.A*d])
    return rhs


def relativo(beta=0., fuerza=0., razon=1., balance=False):
    #Con balance, y=[u,v,Q,W]; Q disipada y W trabajo en k*d0^2.
    def rhs(t, y):
        u, v = y[:2]
        F = fuerza * np.cos(razon*t)
        if balance:
            return np.array([v, -u-2*beta*v+F, 2*beta*v*v, F*v])
        return np.array([v, -u-2*beta*v+F])
    return rhs


def modos(nucleo):
    #Problema generalizado K*a=w^2*M*a via matriz simetrica
    masas = MNUCLEON*np.array([nucleo.Z, nucleo.N])
    K = nucleo.k*np.array([[1., -1.], [-1., 1.]])
    invraiz = np.diag(1/np.sqrt(masas))
    valores, vectores = np.linalg.eigh(invraiz @ K @ invraiz)
    return valores, invraiz @ vectores


def comprobar(nombre, valor, limite, pruebas):
    ok = bool(np.isfinite(valor) and valor <= limite)
    pruebas.append(dict(prueba=nombre, valor=float(valor), limite=float(limite),
                        pasa=ok))
    if not ok:
        raise AssertionError(f"{nombre}: {valor:.3e} > {limite:.3e}")


def validar(n, h):
    #Pruebas contra soluciones analiticas e invariantes independientes
    pruebas = []
    ev, vec = modos(n)
    comprobar("Modo de traslacion: |w^2|/w0^2", abs(ev[0])/n.w0**2, 1e-12, pruebas)
    comprobar("Modo interno: |w^2/w0^2-1|", abs(ev[1]/n.w0**2-1), 1e-12, pruebas)
    M = np.diag(MNUCLEON*np.array([n.Z, n.N]))
    comprobar("Ortogonalidad respecto a M", np.max(abs(vec.T@M@vec-np.eye(2))),
              1e-12, pruebas)
    # Centro de masa en movimiento: evita una prueba trivial con X=0.
    X0, V0 = .13, .07
    y0 = [X0+n.N/n.A, X0-n.Z/n.A, V0, V0]
    t, y = integrar(sistema_completo(n), y0, 12*np.pi, h)
    X = (n.Z*y[:, 0]+n.N*y[:, 1])/n.A
    V = (n.Z*y[:, 2]+n.N*y[:, 3])/n.A
    u, v = y[:, 0]-y[:, 1], y[:, 2]-y[:, 3]
    comprobar("Centro de masa libre", np.max(abs(X-X0-V0*t)), 1e-10, pruebas)
    comprobar("Momentum total constante (normalizado)", np.max(abs(V-V0)), 1e-11, pruebas)
    comprobar("Solucion libre vs cos(tau)", np.max(abs(u-np.cos(t))), 3e-6, pruebas)
    comprobar("Deriva relativa de energia interna", np.max(abs(u*u+v*v-1)), 3e-6, pruebas)
    beta = .12
    td, yd = integrar(relativo(beta), [1., 0.], 40., h)
    wd = np.sqrt(1-beta**2)
    exacta = np.exp(-beta*td)*(np.cos(wd*td)+beta/wd*np.sin(wd*td))
    comprobar("Solucion amortiguada analitica", np.max(abs(yd[:, 0]-exacta)), 3e-6, pruebas)
    _, yf = integrar(relativo(.12, .08, .95, True), [0., 0., 0., 0.], 60., h)
    E = .5*(yf[:, 0]**2+yf[:, 1]**2)
    comprobar("Balance E+Q-W (normalizado)", np.max(abs(E+yf[:, 2]-yf[:, 3])), 3e-6, pruebas)
    # Error de estado al mismo tiempo final, para evitar comparar mallas distintas.
    pasos = np.array([.2, .1, .05, .025])
    errores = []
    for paso in pasos:
        tt, yy = integrar(relativo(), [1., 0.], 20., paso)
        errores.append(np.linalg.norm(yy[-1]-[np.cos(tt[-1]), -np.sin(tt[-1])]))
    errores = np.array(errores)
    orden = float(np.polyfit(np.log(pasos), np.log(errores), 1)[0])
    comprobar("Orden global RK4: |p-4|", abs(orden-4), .12, pruebas)
    return pruebas, pasos, errores, orden


def trayectoria(r, h, pasos, primero, salida):
    """Integra u'=v y v'=-u-0.16v+0.03 cos(r*t) desde el reposo."""
    u, v = 0.0, 0.0
    for i in range(pasos):
        t = i*h
        fuerza_media = 0.03*cos(r*(t+h/2))
        a1 = -u - 0.16*v + 0.03*cos(r*t)
        v2 = v + h*a1/2
        a2 = -(u + h*v/2) - 0.16*v2 + fuerza_media
        v3 = v + h*a2/2
        a3 = -(u + h*v2/2) - 0.16*v3 + fuerza_media
        v4 = v + h*a3
        a4 = -(u + h*v3) - 0.16*v4 + 0.03*cos(r*(t+h))
        u += h*(v + 2*v2 + 2*v3 + v4)/6
        v += h*(a1 + 2*a2 + 2*a3 + a4)/6
        if i+1 >= primero:
            salida[i+1-primero] = u


@omp
def barrido(frecuencias, h, pasos, primero, posiciones, equipo):
    with omp("parallel for"):
        for j in range(len(frecuencias)):
            equipo[j] = omp_get_num_threads()
            trayectoria(frecuencias[j], h, pasos, primero, posiciones[j])


def medir(frecuencias, paso, grupos, repeticiones):
    pasos = int(np.ceil(400/paso))
    t = np.linspace(0., 400., pasos+1)
    primero = int(np.searchsorted(t, 280.))
    h = float(t[1])
    razones = frecuencias.tolist()
    posiciones = np.empty((len(razones), len(t)-primero))
    equipo = [0]*len(razones)
    muestras = {p: [] for p in grupos}
    print(f"RK4: {len(razones)} frecuencias, {pasos} pasos, h={h:g}", flush=True)

    for p in grupos:
        omp_set_num_threads(p)
        barrido(razones, h, pasos, primero, posiciones, equipo)
        if set(equipo) != {p}:
            raise RuntimeError(f"Se solicitaron {p} hilos; equipo observado: {set(equipo)}")
        if p == 1:
            referencia = posiciones.copy()
        else:
            np.testing.assert_array_equal(posiciones, referencia)

    for ronda in range(repeticiones):
        # Cambia el orden de ejecución para que no empiece siempre un hilo.
        inicio = ronda % len(grupos)
        for p in grupos[inicio:] + grupos[:inicio]:
            omp_set_num_threads(p)
            antes = perf_counter()
            barrido(razones, h, pasos, primero, posiciones, equipo)
            tiempo = perf_counter() - antes
            if set(equipo) != {p}:
                raise RuntimeError(f"El equipo cambió durante la medición de {p} hilos.")
            muestras[p].append(tiempo)
        print(f"Repetición {ronda+1}: " + " | ".join(
            f"{p} hilo(s) {muestras[p][-1]:.6f} s" for p in grupos), flush=True)

    print("\nHilos   Mediana (s)   Aceleración   Eficiencia")
    for p in grupos:
        central = median(muestras[p])
        aceleracion = median(muestras[1])/central
        print(f"{p:5d}   {central:11.6f}   {aceleracion:10.3f}   {aceleracion/p:9.1%}")
    return t[primero:], referencia


def simular(args):
    n = Nucleo(args.Z, args.N)
    d0, paso = args.d0, args.paso
    if not (0 < d0 <= .5 and .005 <= paso <= .05):
        raise ValueError("Use 0 < d0 <= 0.5 y 0.005 <= paso <= 0.05.")
    grupos = sorted(set([1, *args.hilos]))
    if min(grupos) < 1 or args.repeticiones < 1:
        raise ValueError("Los hilos y las repeticiones deben ser positivos.")
    pruebas, pasos, errores, orden = validar(n, paso)
    escala = n.k*d0**2
    t, y = integrar(sistema_completo(n), [n.N/n.A, -n.Z/n.A, 0., 0.], 12*np.pi, paso)
    u, v = y[:, 0]-y[:, 1], y[:, 2]-y[:, 3]
    T, U = .5*escala*v*v, .5*escala*u*u
    curvas = []
    for beta in [0., .12, 1., 1.5]:
        td, yd = integrar(relativo(beta), [1., 0.], 25., paso)
        curvas.append((beta, td, yd))
    tf, yf = integrar(relativo(.12, .08, .95, True), [0.]*4, 60., paso)
    ef = .5*(yf[:, 0]**2 + yf[:, 1]**2)

    r = np.linspace(.2, 1.8, 129)
    tiempos, posiciones = medir(r, paso, grupos, args.repeticiones)
    amplitud, fase = np.empty_like(r), np.empty_like(r)
    for j, razon in enumerate(r):
        angulo = razon*tiempos
        base = np.column_stack([np.cos(angulo), np.sin(angulo), np.ones_like(angulo)])
        a, b, _ = np.linalg.lstsq(base, posiciones[j], rcond=None)[0]
        amplitud[j], fase[j] = np.hypot(a, b), np.arctan2(b, a)
    exacta = .03/np.sqrt((1-r*r)**2 + (.16*r)**2)
    fase_exacta = np.arctan2(.16*r, 1-r*r)
    comprobar("Amplitud estacionaria", np.max(abs(amplitud/exacta-1)), 1e-5, pruebas)
    comprobar("Fase estacionaria", np.max(abs(fase-fase_exacta)), 1e-5, pruebas)
    print(f"\n{len(pruebas)} pruebas superadas. Orden RK4 = {orden:.5f}.")
    print(f"E_GDR = {n.energia_gdr:.6f} MeV, k = {n.k:.6f} MeV/fm².")
    print(f"Pico del barrido en r = {r[np.argmax(amplitud)]:.4f}.")
    nucleos = [Nucleo(20, 20), Nucleo(40, 50), Nucleo(50, 70), Nucleo(82, 126)]
    return {
        "libre": (n, d0, t/n.w0, y, u, t, T, U, v),
        "amortiguamiento": (curvas, tf, yf, ef, escala),
        "resonancia": (r, amplitud, fase, fase_exacta, .03),
        "comparacion": (nucleos, ["Ca-40", "Zr-90", "Sn-120", "Pb-208"], d0),
        "convergencia": (pasos, errores, orden, t, T, U),
        "modos": (n,),
    }
