
"""Ejecución y persistencia de un análisis del sistema experto."""

from conocimiento.hechos import obtener_hechos_iniciales
from motor_inferencia.motor_inferencia import evaluar_sistema_experto
from motor_inferencia.reglas import REGLAS

from base_datos.BD import (
    obtener_actividades,
    registrar_analisis,
    registrar_hechos,
    registrar_recomendacion,
    relacionar_actividad_analisis,
)


def ejecutar_analisis(respuestas):
    """Ejecuta el motor de inferencia a partir de las respuestas."""

    hechos_iniciales = obtener_hechos_iniciales(respuestas)

    hechos_finales, activadas, recomendaciones = evaluar_sistema_experto(
        hechos_iniciales,
        REGLAS,
    )

    return (
        hechos_iniciales,
        hechos_finales,
        activadas,
        recomendaciones,
    )


def guardar_analisis(respuestas, id_perfil=None, relacionar_actividades=True):
    """
    Ejecuta el sistema experto y guarda el resultado en la base de datos.

    Devuelve un diccionario con el identificador del análisis, los hechos
    finales, las reglas activadas y las recomendaciones generadas.
    """

    (
        hechos_iniciales,
        hechos_finales,
        activadas,
        recomendaciones,
    ) = ejecutar_analisis(respuestas)

    id_analisis = registrar_analisis(id_perfil=id_perfil)

    if hechos_iniciales:
        registrar_hechos(
            id_analisis,
            hechos_iniciales,
            origen="inicial",
        )

    hechos_inferidos = {
        nombre: valor
        for nombre, valor in hechos_finales.items()
        if nombre not in hechos_iniciales
    }

    if hechos_inferidos:
        registrar_hechos(
            id_analisis,
            hechos_inferidos,
            origen="inferido",
        )

    for recomendacion in recomendaciones:
        registrar_recomendacion(
            id_analisis,
            recomendacion["regla"],
            recomendacion["nombre"],
            recomendacion["texto"],
        )

    if relacionar_actividades:
        for actividad in obtener_actividades(id_perfil=id_perfil):
            relacionar_actividad_analisis(
                id_analisis,
                actividad["id_actividad"],
            )

    return {
        "id_analisis": id_analisis,
        "hechos_iniciales": hechos_iniciales,
        "hechos_finales": hechos_finales,
        "reglas_activadas": activadas,
        "recomendaciones": recomendaciones,
    }
