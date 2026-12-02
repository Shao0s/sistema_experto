"""Carga de la hoja de estilos de la interfaz."""

from pathlib import Path


def cargar_tema():
    """Devuelve el QSS con las rutas de sus recursos ya resueltas."""

    carpeta = Path(__file__).resolve().parent
    contenido = (carpeta / "tema.qss").read_text(encoding="utf-8")

    return contenido.replace(
        "__DIR_ESTILOS__",
        carpeta.as_posix(),
    )
