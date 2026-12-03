
"""Operaciones de acceso a la base de datos del sistema experto."""

from datetime import datetime

from base_datos.conexion import obtener_conexion


TIPOS_PERFIL = (
    "Personal",
    "Estudiante",
    "Profesional",
    "Emprendedor",
    "Otro",
)

PRIORIDADES = ("alta", "media", "baja")
ESTADOS_ACTIVIDAD = (
    "pendiente",
    "en_proceso",
    "completada",
    "cancelada",
)


def _ahora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def verificar_base_datos():
    """Verifica la existencia de las tablas oficiales."""

    tablas_esperadas = {
        "perfiles",
        "configuracion",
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


# ============================================================================
# CONFIGURACIÓN GENERAL
# ============================================================================

def obtener_configuracion(clave, predeterminado=None):
    """Obtiene una preferencia general de la aplicación."""

    conexion = obtener_conexion()

    try:
        fila = conexion.execute("""
            SELECT valor
            FROM configuracion
            WHERE clave = ?
        """, (clave,)).fetchone()

        return fila["valor"] if fila is not None else predeterminado

    finally:
        conexion.close()


def guardar_configuracion(clave, valor):
    """Guarda una preferencia general de la aplicación."""

    conexion = obtener_conexion()

    try:
        conexion.execute("""
            INSERT OR REPLACE INTO configuracion (clave, valor)
            VALUES (?, ?)
        """, (clave, str(valor)))

        conexion.commit()

        return True

    finally:
        conexion.close()


def confirmar_eliminaciones():
    """Indica si se debe pedir confirmación antes de eliminar."""

    return obtener_configuracion("confirmar_eliminacion", "1") == "1"


# ============================================================================
# PERFILES DE USUARIO
# ============================================================================

def obtener_perfiles():
    """Obtiene todos los perfiles registrados."""

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            SELECT *
            FROM perfiles
            ORDER BY id_perfil
        """)

        return [dict(fila) for fila in cursor.fetchall()]

    finally:
        conexion.close()


def obtener_perfil(id_perfil):
    """Obtiene un perfil por su identificador."""

    conexion = obtener_conexion()

    try:
        fila = conexion.execute("""
            SELECT *
            FROM perfiles
            WHERE id_perfil = ?
        """, (id_perfil,)).fetchone()

        return dict(fila) if fila is not None else None

    finally:
        conexion.close()


def obtener_id_perfil_activo():
    """Devuelve el identificador del perfil activo."""

    valor = obtener_configuracion("perfil_activo")

    try:
        id_perfil = int(valor)
    except (TypeError, ValueError):
        id_perfil = None

    if id_perfil is not None and obtener_perfil(id_perfil) is not None:
        return id_perfil

    perfiles = obtener_perfiles()

    if perfiles:
        id_perfil = perfiles[0]["id_perfil"]
        guardar_configuracion("perfil_activo", id_perfil)
        return id_perfil

    id_perfil = registrar_perfil("Usuario")
    guardar_configuracion("perfil_activo", id_perfil)

    return id_perfil


def obtener_perfil_activo():
    """Devuelve los datos del perfil activo."""

    return obtener_perfil(obtener_id_perfil_activo())


def establecer_perfil_activo(id_perfil):
    """Cambia el perfil activo de la aplicación."""

    if obtener_perfil(id_perfil) is None:
        return False

    guardar_configuracion("perfil_activo", id_perfil)
    return True


def _validar_datos_perfil(
    nombre=None,
    tipo_perfil=None,
    objetivo_diario=None,
    prioridad_predeterminada=None,
    duracion_predeterminada=None
):
    if nombre is not None:
        nombre = nombre.strip()

        if not nombre:
            raise ValueError("El nombre del perfil no puede estar vacío.")

    if tipo_perfil is not None and tipo_perfil not in TIPOS_PERFIL:
        raise ValueError("El tipo de perfil no es válido.")

    if objetivo_diario is not None:
        objetivo_diario = int(objetivo_diario)

        if not 0 <= objetivo_diario <= 1440:
            raise ValueError(
                "El objetivo diario debe estar entre 0 y 1440 minutos."
            )

    if (
        prioridad_predeterminada is not None
        and prioridad_predeterminada not in PRIORIDADES
    ):
        raise ValueError("La prioridad predeterminada no es válida.")

    if duracion_predeterminada is not None:
        duracion_predeterminada = int(duracion_predeterminada)

        if not 1 <= duracion_predeterminada <= 1440:
            raise ValueError(
                "La duración predeterminada debe estar entre 1 y 1440 minutos."
            )

    return {
        "nombre": nombre,
        "tipo_perfil": tipo_perfil,
        "objetivo_diario": objetivo_diario,
        "prioridad_predeterminada": prioridad_predeterminada,
        "duracion_predeterminada": duracion_predeterminada,
    }


def registrar_perfil(
    nombre,
    tipo_perfil="Personal",
    objetivo_diario=120,
    prioridad_predeterminada="media",
    duracion_predeterminada=30
):
    """Registra un nuevo perfil y devuelve su identificador."""

    datos = _validar_datos_perfil(
        nombre=nombre,
        tipo_perfil=tipo_perfil,
        objetivo_diario=objetivo_diario,
        prioridad_predeterminada=prioridad_predeterminada,
        duracion_predeterminada=duracion_predeterminada,
    )

    conexion = obtener_conexion()

    try:
        cursor = conexion.execute("""
            INSERT INTO perfiles (
                nombre,
                tipo_perfil,
                objetivo_diario,
                prioridad_predeterminada,
                duracion_predeterminada
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            datos["nombre"],
            datos["tipo_perfil"],
            datos["objetivo_diario"],
            datos["prioridad_predeterminada"],
            datos["duracion_predeterminada"],
        ))

        conexion.commit()

        return cursor.lastrowid

    finally:
        conexion.close()


def actualizar_perfil(id_perfil, **datos):
    """Actualiza los campos indicados de un perfil."""

    campos_permitidos = {
        "nombre",
        "tipo_perfil",
        "objetivo_diario",
        "prioridad_predeterminada",
        "duracion_predeterminada",
    }

    if not datos:
        raise ValueError("No se proporcionaron datos para actualizar.")

    campos_invalidos = set(datos) - campos_permitidos

    if campos_invalidos:
        raise ValueError(
            f"Campos no permitidos: {campos_invalidos}"
        )

    normalizados = _validar_datos_perfil(
        nombre=datos.get("nombre"),
        tipo_perfil=datos.get("tipo_perfil"),
        objetivo_diario=datos.get("objetivo_diario"),
        prioridad_predeterminada=datos.get(
            "prioridad_predeterminada"
        ),
        duracion_predeterminada=datos.get(
            "duracion_predeterminada"
        ),
    )

    for campo in list(datos):
        if normalizados.get(campo) is not None:
            datos[campo] = normalizados[campo]

    conexion = obtener_conexion()

    try:
        asignaciones = ", ".join(
            f"{campo} = ?" for campo in datos
        )

        valores = list(datos.values())
        valores.append(id_perfil)

        cursor = conexion.execute(
            f"""
            UPDATE perfiles
            SET {asignaciones}
            WHERE id_perfil = ?
            """,
            valores
        )

        conexion.commit()

        return cursor.rowcount > 0

    finally:
        conexion.close()


def eliminar_perfil(id_perfil):
    """
    Elimina un perfil junto con sus actividades y análisis.
    No permite eliminar el último perfil.
    """

    conexion = obtener_conexion()

    try:
        total = conexion.execute(
            "SELECT COUNT(*) AS total FROM perfiles"
        ).fetchone()["total"]

        if total <= 1:
            return False

        existe = conexion.execute("""
            SELECT 1
            FROM perfiles
            WHERE id_perfil = ?
        """, (id_perfil,)).fetchone()

        if existe is None:
            return False

        # Los análisis se eliminan primero para liberar las relaciones
        # con las actividades (ON DELETE CASCADE / RESTRICT).
        conexion.execute(
            "DELETE FROM analisis WHERE id_perfil = ?",
            (id_perfil,)
        )
        conexion.execute(
            "DELETE FROM actividades WHERE id_perfil = ?",
            (id_perfil,)
        )
        conexion.execute(
            "DELETE FROM perfiles WHERE id_perfil = ?",
            (id_perfil,)
        )

        activo = conexion.execute("""
            SELECT valor
            FROM configuracion
            WHERE clave = 'perfil_activo'
        """).fetchone()

        if activo is not None and activo["valor"] == str(id_perfil):
            siguiente = conexion.execute("""
                SELECT id_perfil
                FROM perfiles
                ORDER BY id_perfil
                LIMIT 1
            """).fetchone()

            if siguiente is not None:
                conexion.execute("""
                    INSERT OR REPLACE INTO configuracion (clave, valor)
                    VALUES ('perfil_activo', ?)
                """, (str(siguiente["id_perfil"]),))

        conexion.commit()

        return True

    finally:
        conexion.close()


def contar_actividades_perfil(id_perfil):
    """Cuenta las actividades de un perfil."""

    conexion = obtener_conexion()

    try:
        fila = conexion.execute("""
            SELECT COUNT(*) AS total
            FROM actividades
            WHERE id_perfil = ?
        """, (id_perfil,)).fetchone()

        return fila["total"]

    finally:
        conexion.close()


def contar_analisis_perfil(id_perfil):
    """Cuenta los análisis de un perfil."""

    conexion = obtener_conexion()

    try:
        fila = conexion.execute("""
            SELECT COUNT(*) AS total
            FROM analisis
            WHERE id_perfil = ?
        """, (id_perfil,)).fetchone()

        return fila["total"]

    finally:
        conexion.close()


# ============================================================================
# ACTIVIDADES
# ============================================================================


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


if __name__ == "__main__":
    if verificar_base_datos():
        print("Base de datos verificada correctamente.")

        for tabla in obtener_tablas():
            print(f"- {tabla}")
