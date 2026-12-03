"""Inicialización de la base de datos SQLite."""

import sqlite3
from pathlib import Path

from base_datos.conexion import RUTA_BD


RUTA_ESQUEMA = Path(__file__).resolve().parent / "esquema.sql"


def inicializar_base_datos():
    """Crea las tablas definidas en esquema.sql."""

    conexion = sqlite3.connect(RUTA_BD)

    try:
        esquema = RUTA_ESQUEMA.read_text(encoding="utf-8")
        conexion.executescript(esquema)
        conexion.commit()

        print("Base de datos inicializada correctamente.")

    finally:
        conexion.close()


if __name__ == "__main__":
    inicializar_base_datos()
