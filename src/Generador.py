"""
Módulo encargado de construir el modelo MiniZinc para el problema
de ubicación óptima del concierto (distancia Manhattan equitativa).
"""


def _encabezado(tam_cuadrado: int, num_ciudades: int) -> list[str]:
    """Genera el bloque de parámetros del modelo."""
    return [
        "% ============================================================",
        "% Modelo: Ubicación óptima del concierto - Valle del Cauca",
        "% ============================================================",
        "",
        "% --- Parámetros de entrada ---",
        f"int: tam = {tam_cuadrado};   % Lado del cuadrado (km)",
        f"int: total_ciudades = {num_ciudades};   % Cantidad de ciudades",
        "",
    ]


def _variables_decision(tam_cuadrado: int, tabla: list[tuple]) -> list[str]:
    """Genera las variables de decisión: posición del evento y distancias."""
    bloque = [
        "% --- Variables de decisión ---",
        f"var 0..tam: cx;   % Coordenada X del evento",
        f"var 0..tam: cy;   % Coordenada Y del evento",
        "",
        "% Distancia Manhattan de cada ciudad al evento:",
    ]
    limite = 2 * tam_cuadrado
    for ciudad, _, _ in tabla:
        bloque.append(f"var 0..{limite}: d_{ciudad};")
    bloque += [
        "",
        f"var 0..{limite}: dispersion;   % max(dist) - min(dist)  [objetivo]",
        "",
    ]
    return bloque


def _restricciones_distancia(tabla: list[tuple]) -> list[str]:
    """Genera las restricciones de distancia Manhattan."""
    bloque = ["% --- Cálculo de distancias Manhattan ---"]
    for ciudad, cx, cy in tabla:
        bloque.append(
            f"constraint d_{ciudad} = abs(cx - {cx}) + abs(cy - {cy});"
            f"   % {ciudad} en ({cx},{cy})"
        )
    return bloque + [""]


def _restricciones_exclusion(tabla: list[tuple]) -> list[str]:
    """El evento no puede coincidir con ninguna ciudad."""
    bloque = ["% --- El evento no puede ubicarse dentro de una ciudad ---"]
    for ciudad, cx, cy in tabla:
        bloque.append(
            f"constraint (cx != {cx}) \\/ (cy != {cy});   % Excluir {ciudad}"
        )
    return bloque + [""]


def _restriccion_dispersion(tabla: list[tuple]) -> list[str]:
    """Define la dispersión como diferencia entre max y min distancia."""
    vars_dist = " ,".join(f"d_{c}" for c, _, _ in tabla)
    return [
        "% --- Dispersión: diferencia máx - mín ---",
        f"constraint dispersion = max([{vars_dist}])",
        f"                      - min([{vars_dist}]);",
        "",
    ]


def _objetivo() -> list[str]:
    return [
        "% --- Objetivo: minimizar la dispersión ---",
        "solve minimize dispersion;",
        "",
    ]


def _bloque_salida(tabla: list[tuple]) -> list[str]:
    """Genera el bloque output de MiniZinc."""
    lineas_out = []
    for ciudad, _, _ in tabla:
        lineas_out.append(f'  "  {ciudad}: " ++ show(d_{ciudad}) ++ "\\n"')
    lineas_out.append('  "\\nEvento en: (" ++ show(cx) ++ ", " ++ show(cy) ++ ")"')
    lineas_out.append('  "\\nDispersión mínima: " ++ show(dispersion)')

    bloque = ["% --- Salida ---", "output ["]
    bloque += [("  " + l if i == 0 else "  ++ " + l) for i, l in enumerate(lineas_out)]
    bloque.append("];")
    return bloque


# ──────────────────────────────────────────────
#  Función pública
# ──────────────────────────────────────────────

def construir_modelo(tam_cuadrado: int, tabla_ciudades: list[tuple]) -> str:
    """
    Recibe el tamaño del cuadrado y la lista de ciudades
    [(nombre, x, y), ...] y devuelve el código MiniZinc completo.
    """
    secciones = [
        _encabezado(tam_cuadrado, len(tabla_ciudades)),
        _variables_decision(tam_cuadrado, tabla_ciudades),
        _restricciones_distancia(tabla_ciudades),
        _restricciones_exclusion(tabla_ciudades),
        _restriccion_dispersion(tabla_ciudades),
        _objetivo(),
        _bloque_salida(tabla_ciudades),
    ]
    return "\n".join(linea for seccion in secciones for linea in seccion)