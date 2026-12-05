"""Temas claro y oscuro de la interfaz."""

import re
from pathlib import Path

from PyQt6.QtCore import QEvent, QObject, Qt, QTimer
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QLabel, QMessageBox

CARPETA = Path(__file__).resolve().parent

PALETAS = {
    "claro": {
        "fondo": "#F3F4F6",
        "fondo_alt": "#F8FAFC",
        "superficie": "#FFFFFF",
        "borde": "#E5E7EB",
        "texto": "#1F2937",
        "texto_suave": "#64748B",
        "acento": "#2DD4BF",
        "acento_hover": "#14B8A6",
        "acento_texto": "#1E1B4B",
        "boton_bg": "#E0E7FF",
        "boton_texto": "#1E1B4B",
        "boton_hover": "#C7D2FE",
        "seleccion": "#CCFBF1",
        "seleccion_texto": "#134E4A",
        "campo_borde": "#D1D5DB",
        "scroll": "#CBD5E1",
        "cuadricula": "#EDF1F5",
        "texto_eje": "#94A3B8",
        "texto_valor": "#64748B",
    },
    "oscuro": {
        "fondo": "#151629",
        "fondo_alt": "#191B31",
        "superficie": "#1E2038",
        "borde": "#2E3150",
        "texto": "#E5E7F5",
        "texto_suave": "#9AA3C0",
        "acento": "#2DD4BF",
        "acento_hover": "#14B8A6",
        "acento_texto": "#1E1B4B",
        "boton_bg": "#2B2E57",
        "boton_texto": "#E5E7F5",
        "boton_hover": "#363A6B",
        "seleccion": "#14403D",
        "seleccion_texto": "#99F6E4",
        "campo_borde": "#3A3E63",
        "scroll": "#3A3E63",
        "cuadricula": "#2A2D4F",
        "texto_eje": "#7F89AA",
        "texto_valor": "#B4BCD8",
    },
}

_modo_actual = "claro"
_ajustador = None


def modo_actual():
    """Devuelve el tema activo: 'claro' u 'oscuro'."""

    return _modo_actual


def colores():
    """Devuelve los colores del tema activo."""

    return PALETAS[_modo_actual]


def _leer(nombre):
    contenido = (CARPETA / nombre).read_text(encoding="utf-8")

    return contenido.replace("__DIR_ESTILOS__", CARPETA.as_posix())


def _aplicar_tokens(texto, paleta):
    return re.sub(r"@(\w+)@", lambda m: paleta[m.group(1)], texto)


def cargar_tema(modo=None):
    """Devuelve el QSS completo del tema indicado."""

    modo = modo if modo in PALETAS else _modo_actual

    partes = [_leer("tema.qss")]

    if modo == "oscuro":
        partes.append(_leer("tema_oscuro.qss"))

    partes.append(_aplicar_tokens(_leer("comun.qss"), PALETAS[modo]))

    return "\n".join(partes)


def _paleta_qt(p):
    paleta = QPalette()

    roles = {
        QPalette.ColorRole.Window: p["fondo"],
        QPalette.ColorRole.WindowText: p["texto"],
        QPalette.ColorRole.Base: p["superficie"],
        QPalette.ColorRole.AlternateBase: p["fondo_alt"],
        QPalette.ColorRole.ToolTipBase: p["superficie"],
        QPalette.ColorRole.ToolTipText: p["texto"],
        QPalette.ColorRole.Text: p["texto"],
        QPalette.ColorRole.Button: p["boton_bg"],
        QPalette.ColorRole.ButtonText: p["boton_texto"],
        QPalette.ColorRole.BrightText: "#FFFFFF",
        QPalette.ColorRole.Highlight: p["acento"],
        QPalette.ColorRole.HighlightedText: p["acento_texto"],
        QPalette.ColorRole.PlaceholderText: p["texto_suave"],
        QPalette.ColorRole.Link: p["acento"],
    }

    for rol, color in roles.items():
        paleta.setColor(rol, QColor(color))

    for rol in (
        QPalette.ColorRole.WindowText,
        QPalette.ColorRole.Text,
        QPalette.ColorRole.ButtonText,
    ):
        paleta.setColor(
            QPalette.ColorGroup.Disabled,
            rol,
            QColor(p["texto_suave"]),
        )

    return paleta



def _ajustar_mensaje(caja):
    """Agranda la ventana emergente si su texto no cabe."""

    try:
        if not caja.isVisible():
            return

        crece_ancho = 0
        crece_alto = 0

        for etiqueta in caja.findChildren(QLabel):
            if not etiqueta.objectName().startswith("qt_msgbox"):
                continue

            if not etiqueta.text():
                continue

            necesario = etiqueta.sizeHint()

            crece_ancho = max(
                crece_ancho,
                necesario.width() - etiqueta.width(),
            )
            crece_alto = max(
                crece_alto,
                necesario.height() - etiqueta.height(),
            )

        if crece_ancho > 0 or crece_alto > 0:
            caja.setFixedSize(
                caja.width() + max(0, crece_ancho),
                caja.height() + max(0, crece_alto),
            )
    except RuntimeError:
        pass


class _AjustadorEmergentes(QObject):
    """Revisa cada mensaje emergente al mostrarse."""

    def eventFilter(self, objeto, evento):
        if (
            evento.type() == QEvent.Type.Show
            and isinstance(objeto, QMessageBox)
        ):
            QTimer.singleShot(
                0,
                lambda caja=objeto: _ajustar_mensaje(caja),
            )

        return False


def aplicar_tema(app, modo):
    """Aplica el tema a toda la aplicación, incluidas las ventanas emergentes."""

    global _modo_actual, _ajustador

    if modo not in PALETAS:
        modo = "claro"

    _modo_actual = modo

    app.setStyle("Fusion")

    try:
        app.styleHints().setColorScheme(
            Qt.ColorScheme.Dark
            if modo == "oscuro"
            else Qt.ColorScheme.Light
        )
    except AttributeError:
        pass

    if _ajustador is None:
        _ajustador = _AjustadorEmergentes(app)
        app.installEventFilter(_ajustador)

    app.setPalette(_paleta_qt(PALETAS[modo]))
    app.setStyleSheet(cargar_tema(modo))

    for widget in app.allWidgets():
        widget.update()