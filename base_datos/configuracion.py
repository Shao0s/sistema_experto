"""Operaciones de configuración general de la aplicación."""

from base_datos.conexion import obtener_conexion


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
