
"""Áreas temáticas de las reglas del sistema experto."""

AREAS = [
    ("Priorización", ["R1", "R2"]),
    ("Organización", ["R3", "R4", "R5"]),
    ("Gestión del tiempo", ["R6", "R7", "R8"]),
    ("Concentración", ["R9", "R10", "R11"]),
    ("Fatiga y descanso", ["R12", "R13", "R14", "R15"]),
    ("Seguimiento", ["R16", "R17", "R18"]),
]

_AREA_POR_REGLA = {
    id_regla: area
    for area, reglas in AREAS
    for id_regla in reglas
}


def obtener_area(id_regla):
    """Devuelve el área a la que pertenece una regla."""

    return _AREA_POR_REGLA.get(id_regla, "Otras recomendaciones")


def agrupar_recomendaciones(recomendaciones):
    """
    Agrupa una lista de recomendaciones por área temática.

    Devuelve una lista de tuplas (area, recomendaciones) conservando el
    orden definido en AREAS.
    """

    grupos = []

    for area, reglas in AREAS:
        items = [
            recomendacion
            for recomendacion in recomendaciones
            if recomendacion.get("regla") in reglas
        ]

        if items:
            grupos.append((area, items))

    reglas_conocidas = {
        regla for _, reglas in AREAS for regla in reglas
    }

    otras = [
        recomendacion
        for recomendacion in recomendaciones
        if recomendacion.get("regla") not in reglas_conocidas
    ]

    if otras:
        grupos.append(("Otras recomendaciones", otras))

    return grupos
