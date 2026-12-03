"""Operaciones de gestión de perfiles de usuario."""

from base_datos.conexion import obtener_conexion
from base_datos.configuracion import (
    obtener_configuracion,
    guardar_configuracion,
)

TIPOS_PERFIL = (
    "Personal",
    "Estudiante",
    "Profesional",
    "Emprendedor",
    "Otro",
)

PRIORIDADES = ("alta", "media", "baja")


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
