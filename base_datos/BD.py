"""Fachada de compatibilidad para las operaciones de base de datos."""

from base_datos.conexion import obtener_conexion

from base_datos.configuracion import (
    obtener_configuracion,
    guardar_configuracion,
    confirmar_eliminaciones,
)

from base_datos.perfiles import (
    TIPOS_PERFIL,
    PRIORIDADES,
    obtener_perfiles,
    obtener_perfil,
    obtener_id_perfil_activo,
    obtener_perfil_activo,
    establecer_perfil_activo,
    registrar_perfil,
    actualizar_perfil,
    eliminar_perfil,
    contar_actividades_perfil,
    contar_analisis_perfil,
)

from base_datos.actividades import (
    ESTADOS_ACTIVIDAD,
    registrar_actividad,
    obtener_actividades,
    obtener_actividad,
    actualizar_actividad,
    eliminar_actividad,
)

from base_datos.analisis import (
    registrar_analisis,
    registrar_hechos,
    registrar_recomendacion,
    relacionar_actividad_analisis,
    obtener_hechos_analisis,
    obtener_recomendaciones_analisis,
    obtener_analisis,
    eliminar_analisis,
    obtener_actividades_analisis,
)


def verificar_base_datos():
    """Verifica la existencia de las tablas oficiales."""

    tablas_esperadas = {
        "perfiles",
        "configuracion",
        "actividades",
        "analisis",
        "hechos_analisis",
        "recomendaciones",
        "analisis_actividades",
    }

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
        """)

        tablas_existentes = {
            fila["name"] for fila in cursor.fetchall()
        }

        faltantes = tablas_esperadas - tablas_existentes

        if faltantes:
            raise RuntimeError(
                f"Faltan tablas: {', '.join(sorted(faltantes))}"
            )

        return True

    finally:
        conexion.close()


def obtener_tablas():
    """Devuelve los nombres de las tablas existentes."""

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        return [fila["name"] for fila in cursor.fetchall()]

    finally:
        conexion.close()


if __name__ == "__main__":
    if verificar_base_datos():
        print("Base de datos verificada correctamente.")

        for tabla in obtener_tablas():
            print(f"- {tabla}")