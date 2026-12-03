
"""Punto de entrada del sistema experto de productividad personal."""

from conocimiento.hechos import obtener_hechos_iniciales
from conocimiento.preguntas import PREGUNTAS

from motor_inferencia.motor_inferencia import evaluar_sistema_experto
from motor_inferencia.reglas import REGLAS

from base_datos.BD import (
    registrar_analisis,
    registrar_hechos,
    registrar_recomendacion,
)


def obtener_respuestas_usuario():
    """Solicita las respuestas del usuario mediante la terminal."""

    respuestas = {}

    print("\n=== CUESTIONARIO DE PRODUCTIVIDAD ===")
    print("Responde con S (sí), N (no) o Enter (sin respuesta).\n")

    for pregunta in PREGUNTAS:
        while True:
            respuesta = input(
                f"{pregunta['pregunta']} [S/N]: "
            ).strip().lower()

            if respuesta in ("s", "si", "sí"):
                respuestas[pregunta["hecho"]] = True
                break

            elif respuesta == "n":
                respuestas[pregunta["hecho"]] = False
                break

            elif respuesta == "":
                respuestas[pregunta["hecho"]] = None
                break

            else:
                print("Respuesta no válida. Utiliza S o N.")

    return respuestas


def mostrar_hechos(titulo, hechos):
    """Muestra los hechos de la base de conocimiento."""

    print(f"\n=== {titulo} ===")

    if not hechos:
        print("No hay hechos registrados.")
        return

    for nombre, valor in hechos.items():
        print(f"- {nombre}: {valor}")


def guardar_resultados(
    hechos_iniciales,
    hechos_finales,
    diagnostico
):
    """Guarda los resultados del análisis en SQLite."""

    id_analisis = registrar_analisis()

    # Guardar hechos iniciales.
    registrar_hechos(
        id_analisis,
        hechos_iniciales,
        origen="inicial",
    )

    # Identificar los hechos nuevos generados por inferencia.
    hechos_inferidos = {
        nombre: valor
        for nombre, valor in hechos_finales.items()
        if nombre not in hechos_iniciales
    }

    # Guardar hechos inferidos.
    if hechos_inferidos:
        registrar_hechos(
            id_analisis,
            hechos_inferidos,
            origen="inferido",
        )

    # Guardar recomendaciones.
    for resultado in diagnostico:
        registrar_recomendacion(
            id_analisis,
            resultado["regla"],
            resultado["nombre"],
            resultado["texto"],
        )

    return id_analisis


def main():
    """Ejecuta el sistema experto de productividad."""

    # 1. Obtener respuestas del usuario.
    respuestas_usuario = obtener_respuestas_usuario()

    # 2. Construir los hechos iniciales.
    hechos_iniciales = obtener_hechos_iniciales(
        respuestas_usuario
    )

    mostrar_hechos("HECHOS INICIALES", hechos_iniciales)

    # 3. Ejecutar el motor de inferencia.
    hechos_finales, activadas, diagnostico = evaluar_sistema_experto(
        hechos_iniciales,
        REGLAS,
    )

    # 4. Guardar los resultados en SQLite.
    id_analisis = guardar_resultados(
        hechos_iniciales,
        hechos_finales,
        diagnostico,
    )

    print(f"\nAnálisis guardado correctamente. ID: {id_analisis}")

    # 5. Mostrar reglas activadas.
    print("\n=== REGLAS ACTIVADAS ===")

    if activadas:
        for regla_id in activadas:
            print(f"- {regla_id}")
    else:
        print("No se activó ninguna regla.")

    # 6. Mostrar recomendaciones.
    print("\n=== RECOMENDACIONES ===")

    if diagnostico:
        for numero, resultado in enumerate(diagnostico, 1):
            print(
                f"{numero}. [{resultado['regla']}] "
                f"{resultado['nombre']}: "
                f"{resultado['texto']}"
            )
    else:
        print("No hay recomendaciones para los hechos proporcionados.")

    # 7. Mostrar base de hechos final.
    mostrar_hechos("BASE DE HECHOS FINAL", hechos_finales)


if __name__ == "__main__":
    main()
