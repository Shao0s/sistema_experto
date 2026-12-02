import sys
from pathlib import Path
from .ventana_principal import VentanaPrincipal

from PyQt6.QtWidgets import QApplication




def iniciar_aplicacion():

    app = QApplication(sys.argv)

    ruta_estilos = Path(__file__).parent / "estilos" / "tema.qss"

    with open(ruta_estilos, "r", encoding="utf-8") as archivo:
        app.setStyleSheet(archivo.read())

    ventana = VentanaPrincipal()
    ventana.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    iniciar_aplicacion()