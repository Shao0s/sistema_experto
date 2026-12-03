"""Operaciones de gestión de actividades."""

import sqlite3
from datetime import datetime

from base_datos.conexion import obtener_conexion
from base_datos.perfiles import obtener_id_perfil_activo

ESTADOS_ACTIVIDAD = (
    "pendiente",
    "en_proceso",
    "completada",
    "cancelada",
)


def _ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def registrar_actividad(
    titulo,
    prioridad,
    es_urgente,
    es_importante,
    descripcion=None,
    fecha_limite=None,
    duracion_minutos=None,
    estado="pendiente",
    id_perfil=None
):
    """Registra una nueva actividad y devuelve su identificador."""

    id_perfil = (
        id_perfil
        if id_perfil is not None
        else obtener_id_perfil_activo()
    )

    if estado == "completada":
        fecha_completado = _ahora()
    else:
        fecha_completado = None

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            INSERT INTO actividades (
                id_perfil,
                titulo,
                descripcion,
                prioridad,
                es_urgente,
                es_importante,
                fecha_limite,
                fecha_completado,
                estado,
                duracion_minutos
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            id_perfil,
            titulo,
            descripcion,
            prioridad,
            int(es_urgente),
            int(es_importante),
            fecha_limite,
            fecha_completado,
            estado,
            duracion_minutos
        ))

        conexion.commit()

        return cursor.lastrowid

    finally:
        conexion.close()



def obtener_actividades(estado=None, id_perfil=None):
    """Obtiene las actividades registradas del perfil indicado."""

    id_perfil = (
        id_perfil
        if id_perfil is not None
        else obtener_id_perfil_activo()
    )

    conexion = obtener_conexion()

    try:
        consulta = """
            SELECT *
            FROM actividades
            WHERE id_perfil = ?
        """

        parametros = [id_perfil]

        if estado is not None:
            consulta += " AND estado = ?"
            parametros.append(estado)

        consulta += " ORDER BY fecha_creacion DESC, id_actividad DESC"

        cursor = conexion.execute(consulta, parametros)

        return [dict(fila) for fila in cursor.fetchall()]

    finally:
        conexion.close()


def obtener_actividad(id_actividad):
    """Obtiene una actividad por su identificador."""

    conexion = obtener_conexion()

    try:
        fila = conexion.execute("""
            SELECT *
            FROM actividades
            WHERE id_actividad = ?
        """, (id_actividad,)).fetchone()

        return dict(fila) if fila is not None else None

    finally:
        conexion.close()


def actualizar_actividad(id_actividad, **datos):
    """Actualiza los campos indicados de una actividad."""

    campos_permitidos = {
        "titulo",
        "descripcion",
        "fecha_limite",
        "prioridad",
        "es_urgente",
        "es_importante",
        "estado",
        "duracion_minutos"
    }

    if not datos:
        raise ValueError("No se proporcionaron datos para actualizar.")

    campos_invalidos = set(datos) - campos_permitidos

    if campos_invalidos:
        raise ValueError(
            f"Campos no permitidos: {campos_invalidos}"
        )

    conexion = obtener_conexion()

    try:
        if "estado" in datos:
            actual = conexion.execute("""
                SELECT estado, fecha_completado
                FROM actividades
                WHERE id_actividad = ?
            """, (id_actividad,)).fetchone()

            if datos["estado"] == "completada":
                ya_completada = (
                    actual is not None
                    and actual["estado"] == "completada"
                    and actual["fecha_completado"] is not None
                )

                if not ya_completada:
                    datos["fecha_completado"] = _ahora()
            else:
                datos["fecha_completado"] = None

        asignaciones = ", ".join(
            f"{campo} = ?" for campo in datos
        )

        valores = list(datos.values())
        valores.append(id_actividad)

        cursor = conexion.execute(
            f"""
            UPDATE actividades
            SET {asignaciones}
            WHERE id_actividad = ?
            """,
            valores
        )

        conexion.commit()

        return cursor.rowcount > 0

    finally:
        conexion.close()


def eliminar_actividad(id_actividad):
    """Elimina una actividad si no está vinculada a un análisis."""

    import sqlite3

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            DELETE FROM actividades
            WHERE id_actividad = ?
        """, (id_actividad,))

        conexion.commit()

        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        conexion.rollback()
        return False

    finally:
        conexion.close()


# ============================================================================
# ANÁLISIS DEL SISTEMA EXPERTO
# ============================================================================

