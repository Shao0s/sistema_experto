
"""Operaciones de acceso a la base de datos del sistema experto."""

from base_datos.conexion import obtener_conexion


def verificar_base_datos():
    """Verifica la existencia de las tablas oficiales."""

    tablas_esperadas = {
        "actividades",
        "analisis",
        "hechos_analisis",
        "recomendaciones",
        "analisis_actividades"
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


def registrar_actividad(
    titulo,
    prioridad,
    descripcion=None,
    fecha_limite=None,
    duracion_minutos=None
):
    """Registra una nueva actividad y devuelve su identificador."""

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            INSERT INTO actividades (
                titulo,
                descripcion,
                prioridad,
                fecha_limite,
                duracion_minutos
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            titulo,
            descripcion,
            prioridad,
            fecha_limite,
            duracion_minutos
        ))

        conexion.commit()

        return cursor.lastrowid

    finally:
        conexion.close()


def obtener_actividades(estado=None):
    """Obtiene las actividades registradas."""

    conexion = obtener_conexion()

    try:
        consulta = """
            SELECT *
            FROM actividades
        """

        parametros = ()

        if estado is not None:
            consulta += " WHERE estado = ?"
            parametros = (estado,)

        consulta += " ORDER BY fecha_creacion DESC"

        cursor = conexion.execute(consulta, parametros)

        return [dict(fila) for fila in cursor.fetchall()]

    finally:
        conexion.close()


def actualizar_actividad(id_actividad, **datos):
    """Actualiza los campos indicados de una actividad."""

    campos_permitidos = {
        "titulo",
        "descripcion",
        "fecha_limite",
        "prioridad",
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


def registrar_analisis():
    """Registra una nueva ejecución del sistema experto."""

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            INSERT INTO analisis DEFAULT VALUES
        """)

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
            INSERT INTO analisis_actividades (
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

def obtener_analisis():
    """Obtiene el historial de análisis realizados."""

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            SELECT id_analisis, fecha_analisis
            FROM analisis
            ORDER BY fecha_analisis DESC
        """)

        return [dict(fila) for fila in cursor.fetchall()]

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

if __name__ == "__main__":
    if verificar_base_datos():
        print("Base de datos verificada correctamente.")

        for tabla in obtener_tablas():
            print(f"- {tabla}")
