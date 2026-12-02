import sys
from pathlib import Path

# Permitir ejecución directa como script: python interfaz/main.py
# Añadir el directorio raíz del proyecto al path para importaciones absolutas
if __name__ == "__main__" and __package__ is None:
    project_root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(project_root))
    from interfaz.ventana_principal import VentanaPrincipal
    from interfaz.estilos import cargar_tema
else:
    from .ventana_principal import VentanaPrincipal
    from .estilos import cargar_tema

from PyQt6.QtWidgets import QApplication

from base_datos.conexion import asegurar_base_datos


def iniciar_aplicacion():
    # Crea la base de datos o aplica las migraciones pendientes.
    asegurar_base_datos()

    app = QApplication(sys.argv)

    # Resuelve las rutas de los recursos (flechas de los desplegables).
    app.setStyleSheet(cargar_tema())

    ventana = VentanaPrincipal()
    ventana.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    iniciar_aplicacion()