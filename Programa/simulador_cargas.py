import math
import numpy as np
import matplotlib.pyplot as plt

K = 8.99e9  # Constante de Coulomb (N·m²/C²)
UNIDADES = {"c": 1.0, "mc": 1e-3, "uc": 1e-6, "µc": 1e-6, "nc": 1e-9}


# 1. ENTRADAS Y VALIDACIONES
def pedir_numero(mensaje, tipo=float, minimo=None, maximo=None, permitir_cero=True):
    while True:
        try:
            valor = tipo(input(mensaje).strip())
            if isinstance(valor, float) and not math.isfinite(valor):
                print("  [Error] Ingrese un número válido.")
                continue
            if not permitir_cero and valor == 0:
                print("  [Error] El valor no puede ser cero.")
                continue
            if minimo is not None and valor < minimo:
                print(f"  [Error] Debe ser mayor o igual a {minimo}.")
                continue
            if maximo is not None and valor > maximo:
                print(f"  [Error] Debe ser menor o igual a {maximo}.")
                continue
            return valor
        except ValueError:
            print("  [Error] Entrada no válida. Intente de nuevo.")


def pedir_unidad():
    while True:
        u = input("  Unidad de carga (C, mC, uC, nC): ").strip()
        if u.lower() in UNIDADES:
            return u, UNIDADES[u.lower()]
        print("  [Error] Unidad inválida. Use C, mC, uC o nC.")


def pos_ocupada(x, y, lista_puntos):
    return any(math.hypot(x - p["x"], y - p["y"]) < 1e-9 for p in lista_puntos)



# 2. MOTOR DE CÁLCULO FÍSICO (LEY DE COULOMB Y SUPERPOSICIÓN)

def angulo_grados(vx, vy):
    ang = math.degrees(math.atan2(vy, vx))
    return (ang + 360.0 if ang < 0 else ang) + 0.0


def calcular_fuerzas(cargas, idx_obj):
    q_obj = cargas[idx_obj]
    individuales = []
    fx_tot, fy_tot = 0.0, 0.0

    for i, q_src in enumerate(cargas):
        if i == idx_obj:  # Evita autointeracción
            continue
        dx = q_obj["x"] - q_src["x"]
        dy = q_obj["y"] - q_src["y"]
        r = math.hypot(dx, dy)

        f_mag = K * abs(q_src["q"] * q_obj["q"]) / (r ** 2)
        signo = 1.0 if (q_src["q"] * q_obj["q"]) > 0 else -1.0  
        fx = signo * f_mag * (dx / r) + 0.0
        fy = signo * f_mag * (dy / r) + 0.0

        fx_tot += fx
        fy_tot += fy
        individuales.append({
            "origen": q_src["nombre"],
            "destino": q_obj["nombre"],
            "r": r,
            "tipo": "Repulsiva" if signo > 0 else "Atractiva",
            "fx": fx, "fy": fy,
            "mag": f_mag,
            "ang": angulo_grados(fx, fy),
        })

    mag_neta = math.hypot(fx_tot, fy_tot)
    neta = {
        "fx": fx_tot + 0.0, "fy": fy_tot + 0.0,
        "mag": mag_neta,
        "ang": angulo_grados(fx_tot, fy_tot) if mag_neta > 1e-15 else 0.0,
    }
    return individuales, neta


def calcular_campos(cargas, puntos):
    resultados = []
    for p in puntos:
        ex_tot, ey_tot = 0.0, 0.0
        for c in cargas:
            dx = p["x"] - c["x"]
            dy = p["y"] - c["y"]
            r = math.hypot(dx, dy)

            e_mag = K * abs(c["q"]) / (r ** 2)
            signo = 1.0 if c["q"] > 0 else -1.0  # Sale de +, entra hacia -
            ex_tot += signo * e_mag * (dx / r)
            ey_tot += signo * e_mag * (dy / r)

        mag = math.hypot(ex_tot, ey_tot)
        resultados.append({
            "punto": p["nombre"],
            "x": p["x"], "y": p["y"],
            "ex": ex_tot + 0.0, "ey": ey_tot + 0.0,
            "mag": mag,
            "ang": angulo_grados(ex_tot, ey_tot) if mag > 1e-15 else 0.0,
        })
    return resultados



# 3. SALIDA EN CONSOLA Y VISUALIZACIÓN GRÁFICA
def sentido_1d(vx):
    if abs(vx) <= 1e-15:
        return "Nulo (0 N)"
    return "Derecha (+x, 0°)" if vx > 0 else "Izquierda (-x, 180°)"


def mostrar_resultados(modo, cargas, idx_obj, f_ind, f_neta, campos):
    print("")
    print(f" RESULTADOS DE LA SIMULACIÓN ({modo})")
    print("")

    print("\n1. CARGAS REGISTRADAS:")
    for c in cargas:
        pos = f"x = {c['x']:.3f} m" if modo == "1D" else f"({c['x']:.3f}, {c['y']:.3f}) m"
        print(f"   * {c['nombre']}: {c['valor_orig']:+.2f} {c['unidad']} ({c['q']:+.3e} C) en {pos}")

    print(f"\n2. FUERZAS SOBRE {cargas[idx_obj]['nombre']}:")
    for f in f_ind:
        if modo == "1D":
            print(f"   * {f['origen']} -> {f['destino']} ({f['tipo']}): r = {f['r']:.3f} m | Fx = {f['fx']:+.4e} N | |F| = {f['mag']:.4e} N | {sentido_1d(f['fx'])}")
        else:
            print(f"   * {f['origen']} -> {f['destino']} ({f['tipo']}): r = {f['r']:.3f} m | Fx = {f['fx']:+.4e} N, Fy = {f['fy']:+.4e} N | |F| = {f['mag']:.4e} N | θ = {f['ang']:.2f}°")

    if modo == "1D":
        print(f"   >>> FUERZA NETA: F_neta,x = {f_neta['fx']:+.4e} N | |F_neta| = {f_neta['mag']:.4e} N | {sentido_1d(f_neta['fx'])}")
    else:
        print(f"   >>> FUERZA NETA: F_neta = ({f_neta['fx']:+.4e} i + {f_neta['fy']:+.4e} j) N | |F_neta| = {f_neta['mag']:.4e} N | θ = {f_neta['ang']:.2f}°")

    print("\n3. CAMPO ELÉCTRICO TOTAL EN PUNTOS:")
    for res in campos:
        if modo == "1D":
            print(f"   * {res['punto']} (x = {res['x']:.3f} m): Ex = {res['ex']:+.4e} N/C | |E| = {res['mag']:.4e} N/C | {sentido_1d(res['ex'])}")
        else:
            print(f"   * {res['punto']} ({res['x']:.3f}, {res['y']:.3f}) m: Ex = {res['ex']:+.4e} N/C, Ey = {res['ey']:+.4e} N/C | |E| = {res['mag']:.4e} N/C | θ = {res['ang']:.2f}°")
    print("")


def graficar_sistema(modo, cargas, idx_obj, f_ind, f_neta, campos, titulo=""):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    fig.suptitle(f"Simulador de Electrostática ({modo}) {titulo}", fontweight="bold")

    xs = [c["x"] for c in cargas] + [p["x"] for p in campos]
    ys = [c["y"] for c in cargas] + [p["y"] for p in campos]
    margen = 0.25 * max(1.0, max(xs) - min(xs), max(ys) - min(ys))
    xmin, xmax = min(xs) - margen, max(xs) + margen
    ymin, ymax = (-0.45, 0.45) if modo == "1D" else (min(ys) - margen, max(ys) + margen)
    escala = 0.23 * max(xmax - xmin, ymax - ymin)

    # Gráfica 1: Fuerzas
    ax1.set_title(f"Fuerzas sobre {cargas[idx_obj]['nombre']}")
    ax1.axhline(0, color="gray", ls="--", lw=0.8)
    if modo == "2D":
        ax1.axvline(0, color="gray", ls="--", lw=0.8)

    for c in cargas:
        color = "#d62728" if c["q"] > 0 else "#1f77b4"
        ax1.scatter(c["x"], c["y"], s=260, color=color, edgecolors="black", zorder=5)
        ax1.text(c["x"], c["y"], "+" if c["q"] > 0 else "−", color="white", ha="center", va="center", fontweight="bold", zorder=6)
        ax1.annotate(f"{c['nombre']} ({c['valor_orig']:+.1f} {c['unidad']})", (c["x"], c["y"]), textcoords="offset points", xytext=(0, 14), ha="center", fontsize=8.5)

    q_obj = cargas[idx_obj]
    max_f = max([f["mag"] for f in f_ind] + [f_neta["mag"], 1e-30])
    for i, f in enumerate(f_ind):
        if f["mag"] > 1e-15:
            dy_off = 0.045 * (i + 1) if modo == "1D" else 0.0
            ax1.quiver(q_obj["x"], q_obj["y"] + dy_off, (f["fx"] / max_f) * escala, (f["fy"] / max_f) * escala,
                       angles="xy", scale_units="xy", scale=1, color="#ff7f0e", width=0.007, zorder=4,
                       label="Fuerza individual" if i == 0 else "")

    if f_neta["mag"] > 1e-15:
        dy_net = -0.065 if modo == "1D" else 0.0
        ax1.quiver(q_obj["x"], q_obj["y"] + dy_net, (f_neta["fx"] / max_f) * escala, (f_neta["fy"] / max_f) * escala,
                   angles="xy", scale_units="xy", scale=1, color="#2ca02c", width=0.009, zorder=7,
                   label=f"F_neta ({f_neta['mag']:.4f} N)")

    # Gráfica 2: Campo Eléctrico
    ax2.set_title("Campo Eléctrico Total en Puntos")
    ax2.axhline(0, color="gray", ls="--", lw=0.8)
    if modo == "2D":
        ax2.axvline(0, color="gray", ls="--", lw=0.8)
        GX, GY = np.meshgrid(np.linspace(xmin, xmax, 16), np.linspace(ymin, ymax, 16))
        EX, EY = np.zeros_like(GX), np.zeros_like(GY)
        for c in cargas:
            dx, dy = GX - c["x"], GY - c["y"]
            r = np.hypot(dx, dy)
            r[r < 1e-2] = np.nan
            EX += K * c["q"] * dx / (r ** 3)
            EY += K * c["q"] * dy / (r ** 3)
        mag_g = np.hypot(EX, EY)
        mag_g[mag_g == 0] = 1.0
        ax2.quiver(GX, GY, EX / mag_g, EY / mag_g, color="lightgray", alpha=0.8, zorder=1)

    for c in cargas:
        color = "#d62728" if c["q"] > 0 else "#1f77b4"
        ax2.scatter(c["x"], c["y"], s=230, color=color, edgecolors="black", zorder=5)
        ax2.text(c["x"], c["y"], "+" if c["q"] > 0 else "−", color="white", ha="center", va="center", fontweight="bold", zorder=6)

    max_e = max([res["mag"] for res in campos] + [1e-30])
    for i, res in enumerate(campos):
        ax2.scatter(res["x"], res["y"], s=60, color="#9467bd", marker="D", zorder=6)
        ax2.annotate(f"{res['punto']} ({res['mag']:.2e} N/C)", (res["x"], res["y"]), textcoords="offset points", xytext=(0, 10), ha="center", fontsize=8, color="#4b0082")
        if res["mag"] > 1e-15:
            ax2.quiver(res["x"], res["y"], (res["ex"] / max_e) * escala, (res["ey"] / max_e) * escala,
                       angles="xy", scale_units="xy", scale=1, color="#9467bd", width=0.008, zorder=7,
                       label="E_total en puntos" if i == 0 else "")

    for ax in (ax1, ax2):
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
        ax.set_xlabel("Posición x (m)")
        ax.set_ylabel("Posición y (m)" if modo == "2D" else "Eje auxiliar (1D)")
        ax.grid(True, ls=":", alpha=0.6)
        ax.legend(loc="best", fontsize=8)

    plt.tight_layout()
    plt.show()


# 4. MODOS DE EJECUCIÓN (INTERACTIVO Y CASOS DE PRUEBA)
def ejecutar_modo_interactivo():
    dim = pedir_numero("\nDimensión del sistema (1 para 1D, 2 para 2D): ", int, minimo=1, maximo=2)
    modo = "1D" if dim == 1 else "2D"
    min_cargas = 2 if modo == "1D" else 3

    n_cargas = pedir_numero(f"Número de cargas (mínimo {min_cargas}): ", int, minimo=min_cargas)
    cargas = []
    for i in range(n_cargas):
        print(f"\n--- Carga q{i + 1} ---")
        val = pedir_numero("  Valor de la carga (con signo): ", float, permitir_cero=False)
        unidad, factor = pedir_unidad()
        while True:
            x = pedir_numero("  Posición x (m): ", float)
            y = 0.0 if modo == "1D" else pedir_numero("  Posición y (m): ", float)
            if not pos_ocupada(x, y, cargas):
                break
            print("  [Error] Ya existe una carga en esa posición.")
        cargas.append({"nombre": f"q{i + 1}", "valor_orig": val, "unidad": unidad, "q": val * factor, "x": x, "y": y})

    idx_obj = pedir_numero(f"\nSeleccione carga objetivo (1 a {n_cargas}): ", int, minimo=1, maximo=n_cargas) - 1

    n_puntos = pedir_numero("\nNúmero de puntos para evaluar campo (mínimo 3): ", int, minimo=3)
    puntos = []
    for i in range(n_puntos):
        print(f"\n--- Punto P{i + 1} ---")
        while True:
            x = pedir_numero("  Posición x (m): ", float)
            y = 0.0 if modo == "1D" else pedir_numero("  Posición y (m): ", float)
            if not pos_ocupada(x, y, cargas):
                break
            print("  [Error] El punto coincide con una carga (campo indefinido).")
        puntos.append({"nombre": f"P{i + 1}", "x": x, "y": y})

    f_ind, f_neta = calcular_fuerzas(cargas, idx_obj)
    campos = calcular_campos(cargas, puntos)
    mostrar_resultados(modo, cargas, idx_obj, f_ind, f_neta, campos)
    graficar_sistema(modo, cargas, idx_obj, f_ind, f_neta, campos, "— Modo Interactivo")


def ejecutar_casos_prueba():
    # Caso 1: Sistema 1D
    cargas_1d = [
        {"nombre": "q1", "valor_orig": 4.0, "unidad": "uC", "q": 4.0e-6, "x": 0.0, "y": 0.0},
        {"nombre": "q2", "valor_orig": -2.0, "unidad": "uC", "q": -2.0e-6, "x": 0.30, "y": 0.0},
    ]
    puntos_1d = [
        {"nombre": "P1", "x": -0.10, "y": 0.0},
        {"nombre": "P2", "x": 0.15, "y": 0.0},
        {"nombre": "P3", "x": 0.50, "y": 0.0},
    ]
    f_ind1, f_net1 = calcular_fuerzas(cargas_1d, 0)
    camp1 = calcular_campos(cargas_1d, puntos_1d)
    mostrar_resultados("1D", cargas_1d, 0, f_ind1, f_net1, camp1)
    graficar_sistema("1D", cargas_1d, 0, f_ind1, f_net1, camp1, "— Caso 1 (1D)")

    # Casos 2 y 3: Sistema 2D
    cargas_2d = [
        {"nombre": "q1", "valor_orig": 2.0, "unidad": "uC", "q": 2.0e-6, "x": 0.0, "y": 0.0},
        {"nombre": "q2", "valor_orig": -3.0, "unidad": "uC", "q": -3.0e-6, "x": 0.40, "y": 0.0},
        {"nombre": "q3", "valor_orig": 4.0, "unidad": "uC", "q": 4.0e-6, "x": 0.0, "y": 0.30},
    ]
    puntos_2d = [
        {"nombre": "P1", "x": 0.40, "y": 0.30},
        {"nombre": "P2", "x": 0.20, "y": 0.00},
        {"nombre": "P3", "x": 0.20, "y": 0.15},
    ]
    f_ind2, f_net2 = calcular_fuerzas(cargas_2d, 0)
    camp2 = calcular_campos(cargas_2d, puntos_2d)
    mostrar_resultados("2D", cargas_2d, 0, f_ind2, f_net2, camp2)
    graficar_sistema("2D", cargas_2d, 0, f_ind2, f_net2, camp2, "— Casos 2 y 3 (2D)")


def main():
    print("")
    print(" SIMULADOR DE CARGAS ELÉCTRICAS, FUERZAS Y CAMPO ELÉCTRICO ")
    print("")
    print("[1] Modo interactivo (ingresar cargas y puntos manualmente)")
    print("[2] Ejecutar casos de prueba predefinidos (Casos 1, 2 y 3)")
    opcion = pedir_numero("Seleccione una opción (1 o 2): ", int, minimo=1, maximo=2)
    if opcion == 2:
        ejecutar_casos_prueba()
    else:
        ejecutar_modo_interactivo()


if __name__ == "__main__":
    main()