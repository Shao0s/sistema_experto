
import sqlite3
from pathlib import Path


RUTA_BD = Path(__file__).resolve().parent / "sistema_experto.db"


def obtener_conexion():
    """Establece una conexión con la base de datos SQLite."""

    if not RUTA_BD.is_file():
        raise FileNotFoundError(
            f"No se encontró la base de datos: {RUTA_BD}"
        )

    conexion = sqlite3.connect(RUTA_BD)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")

    return conexion
