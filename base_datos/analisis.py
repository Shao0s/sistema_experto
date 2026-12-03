"""Operaciones de persistencia del análisis del sistema experto."""

from base_datos.conexion import obtener_conexion
from base_datos.perfiles import obtener_id_perfil_activo


def registrar_analisis(id_perfil=None):
    """Registra una nueva ejecución del sistema experto."""

    id_perfil = (
        id_perfil
        if id_perfil is not None
        else obtener_id_perfil_activo()
    )

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            INSERT INTO analisis (id_perfil)
            VALUES (?)
        """, (id_perfil,))

        conexion.commit()

        return cursor.lastrowid

    finally:
        conexion.close()


def registrar_hechos(id_analisis, hechos, origen="inicial"):
    """
    Guarda los hechos de un análisis.

    hechos: diccionario con nombre_hecho: valor_booleano.
    origen: 'inicial' o 'inferido'.
    """

    if origen not in ("inicial", "inferido"):
        raise ValueError("El origen debe ser 'inicial' o 'inferido'.")

    conexion = obtener_conexion()

    try:
        registros = [
            (id_analisis, nombre, int(valor), origen)
            for nombre, valor in hechos.items()
        ]

        conexion.executemany("""
            INSERT INTO hechos_analisis (
                id_analisis,
                nombre_hecho,
                valor,
                origen
            )
            VALUES (?, ?, ?, ?)
        """, registros)

        conexion.commit()

        return len(registros)

    finally:
        conexion.close()


def registrar_recomendacion(
    id_analisis,
    id_regla,
    nombre_regla,
    texto_recomendacion
):
    """Guarda una recomendación generada por una regla."""

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            INSERT INTO recomendaciones (
                id_analisis,
                id_regla,
                nombre_regla,
                texto_recomendacion
            )
            VALUES (?, ?, ?, ?)
        """, (
            id_analisis,
            id_regla,
            nombre_regla,
            texto_recomendacion
        ))

        conexion.commit()

        return cursor.lastrowid

    finally:
        conexion.close()


def relacionar_actividad_analisis(id_analisis, id_actividad):
    """Relaciona una actividad con un análisis del sistema experto."""

    conexion = obtener_conexion()

    try:
        conexion.execute("""
            INSERT OR IGNORE INTO analisis_actividades (
                id_analisis,
                id_actividad
            )
            VALUES (?, ?)
        """, (id_analisis, id_actividad))

        conexion.commit()
        return True

    finally:
        conexion.close()


def obtener_hechos_analisis(id_analisis):
    """Obtiene los hechos registrados en un análisis."""

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            SELECT nombre_hecho, valor, origen
            FROM hechos_analisis
            WHERE id_analisis = ?
            ORDER BY id_hecho
        """, (id_analisis,))

        return [dict(fila) for fila in cursor.fetchall()]

    finally:
        conexion.close()


def obtener_recomendaciones_analisis(id_analisis):
    """Obtiene las recomendaciones generadas en un análisis."""

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            SELECT id_regla, nombre_regla, texto_recomendacion
            FROM recomendaciones
            WHERE id_analisis = ?
            ORDER BY id_recomendacion
        """, (id_analisis,))

        return [dict(fila) for fila in cursor.fetchall()]

    finally:
        conexion.close()


def obtener_analisis(id_perfil=None):
    """Obtiene el historial de análisis realizados del perfil indicado."""

    id_perfil = (
        id_perfil
        if id_perfil is not None
        else obtener_id_perfil_activo()
    )

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            SELECT
                a.id_analisis,
                a.id_perfil,
                a.fecha_analisis,
                COUNT(r.id_recomendacion) AS total_recomendaciones
            FROM analisis AS a
            LEFT JOIN recomendaciones AS r
                ON a.id_analisis = r.id_analisis
            WHERE a.id_perfil = ?
            GROUP BY a.id_analisis, a.id_perfil, a.fecha_analisis
            ORDER BY a.fecha_analisis DESC, a.id_analisis DESC
        """, (id_perfil,))

        return [dict(fila) for fila in cursor.fetchall()]

    finally:
        conexion.close()


def eliminar_analisis(id_analisis):
    """Elimina un análisis y todos sus datos asociados."""

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            DELETE FROM analisis
            WHERE id_analisis = ?
        """, (id_analisis,))

        conexion.commit()

        return cursor.rowcount > 0

    finally:
        conexion.close()


def obtener_actividades_analisis(id_analisis):
    """Obtiene las actividades relacionadas con un análisis."""

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            SELECT a.*
            FROM actividades AS a
            INNER JOIN analisis_actividades AS aa
                ON a.id_actividad = aa.id_actividad
            WHERE aa.id_analisis = ?
            ORDER BY a.fecha_creacion DESC
        """, (id_analisis,))

        return [dict(fila) for fila in cursor.fetchall()]

    finally:
        conexion.close()


