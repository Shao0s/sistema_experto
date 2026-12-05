import sys
from pathlib import Path

# Permitir ejecución directa como script: python interfaz/main.py
# Añadir el directorio raíz del proyecto al path para importaciones absolutas
if __name__ == "__main__" and __package__ is None:
    project_root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(project_root))
    from interfaz.ventana_principal import VentanaPrincipal
    from interfaz.estilos import aplicar_tema
else:
    from .ventana_principal import VentanaPrincipal
    from .estilos import aplicar_tema

from PyQt6.QtWidgets import QApplication

from base_datos.BD import obtener_configuracion
from base_datos.conexion import asegurar_base_datos


def iniciar_aplicacion():
    # Crea la base de datos o aplica las migraciones pendientes.
    asegurar_base_datos()

    app = QApplication(sys.argv)

    # Aplica el tema guardado (claro u oscuro) a toda la aplicación.
    aplicar_tema(app, obtener_configuracion("tema", "claro"))

    ventana = VentanaPrincipal()
    ventana.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    iniciar_aplicacion()