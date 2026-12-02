
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget
)
from PyQt6.QtCore import Qt

from base_datos.BD import obtener_perfil_activo

from .paginas.dashboard import Dashboard
from .paginas.actividades import Actividades
from .paginas.bitacora import Bitacora
from .paginas.estadisticas import Estadisticas
from .paginas.configuracion import Configuracion
from .paginas.informacion import Informacion
from .perfiles import DialogoGestionPerfiles, PanelPerfil


class VentanaPrincipal(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sistema Experto de Productividad")
        self.setMinimumSize(1100, 700)
        self.resize(1350, 800)

        self.botones = {}
        self.paginas = {}
        self.panel_perfil = None

        self.construir_interfaz()

    def construir_interfaz(self):

        central = QWidget()
        self.setCentralWidget(central)

        layout_principal = QHBoxLayout(central)
        layout_principal.setContentsMargins(12, 12, 12, 12)
        layout_principal.setSpacing(14)

        # ==========================================
        # BARRA LATERAL
        # ==========================================

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(200)

        layout_sidebar = QVBoxLayout(sidebar)
        layout_sidebar.setContentsMargins(14, 22, 14, 18)
        layout_sidebar.setSpacing(8)

        # IDENTIDAD

        identidad = QVBoxLayout()
        identidad.setSpacing(5)

        logo = QLabel("▣")
        logo.setObjectName("logo_sistema")

        nombre = QLabel("Tiempo claro")
        nombre.setObjectName("nombre_sistema")

        identidad.addWidget(logo)
        identidad.addWidget(nombre)

        layout_sidebar.addLayout(identidad)
        layout_sidebar.addSpacing(22)

        # NAVEGACIÓN

        secciones = [
            ("Plan del día", "PD"),
            ("Actividades", "AC"),
            ("Bitácora", "BI"),
            ("Estadísticas", "ES"),
            ("Configuración", "CO"),
            ("Información", "IN"),
        ]

        for nombre_seccion, iniciales in secciones:

            boton = QPushButton(
                f"  {iniciales}     {nombre_seccion}"
            )

            boton.setObjectName("boton_navegacion")
            boton.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            boton.clicked.connect(
                lambda checked=False, nombre=nombre_seccion:
                self.mostrar_seccion(nombre)
            )

            layout_sidebar.addWidget(boton)
            self.botones[nombre_seccion] = boton

        layout_sidebar.addStretch()

        # PERFIL

        separador = QFrame()
        separador.setObjectName("separador_sidebar")
        separador.setFixedHeight(1)

        layout_sidebar.addWidget(separador)
        layout_sidebar.addSpacing(10)

        self.panel_perfil = PanelPerfil(
            obtener_perfil_activo()
        )
        self.panel_perfil.clicked.connect(
            self.gestionar_perfiles
        )

        layout_sidebar.addWidget(self.panel_perfil)

        # ==========================================
        # ÁREA PRINCIPAL
        # ==========================================

        contenido = QFrame()
        contenido.setObjectName("contenido")

        layout_contenido = QVBoxLayout(contenido)
        layout_contenido.setContentsMargins(22, 18, 22, 18)

        self.paginas_widget = QStackedWidget()

        # PLAN DEL DÍA

        self.dashboard = Dashboard()
        self.dashboard.boton_agregar.clicked.connect(
            lambda: self.mostrar_seccion("Actividades")
        )
        self.dashboard.boton_recomendacion.clicked.connect(
            lambda: self.mostrar_seccion("Bitácora")
        )

        self.paginas["Plan del día"] = self.dashboard
        self.paginas_widget.addWidget(self.dashboard)

        # ACTIVIDADES

        self.actividades = Actividades()

        self.paginas["Actividades"] = self.actividades
        self.paginas_widget.addWidget(self.actividades)

        # BITÁCORA

        self.bitacora = Bitacora()

        self.paginas["Bitácora"] = self.bitacora
        self.paginas_widget.addWidget(self.bitacora)

        # ESTADÍSTICAS

        self.estadisticas = Estadisticas()

        self.paginas["Estadísticas"] = self.estadisticas
        self.paginas_widget.addWidget(self.estadisticas)

        # CONFIGURACIÓN

        self.configuracion = Configuracion(
            al_cambiar=self.recargar_todo
        )

        self.paginas["Configuración"] = self.configuracion
        self.paginas_widget.addWidget(self.configuracion)

        # INFORMACIÓN

        self.informacion = Informacion(
            navegar=self.mostrar_seccion
        )

        self.paginas["Información"] = self.informacion
        self.paginas_widget.addWidget(self.informacion)

        layout_contenido.addWidget(self.paginas_widget)

        layout_principal.addWidget(sidebar)
        layout_principal.addWidget(contenido, 1)

        self.mostrar_seccion("Plan del día")

    # ==========================================
    # NAVEGACIÓN
    # ==========================================

    def mostrar_seccion(self, nombre):

        pagina = self.paginas.get(nombre)

        if pagina is None:
            return

        self.paginas_widget.setCurrentWidget(pagina)

        al_mostrar = getattr(pagina, "al_mostrar", None)

        if callable(al_mostrar):
            al_mostrar()

        for nombre_boton, boton in self.botones.items():

            activo = nombre_boton == nombre

            boton.setProperty("activo", activo)

            boton.style().unpolish(boton)
            boton.style().polish(boton)
            boton.update()

    # ==========================================
    # PERFILES
    # ==========================================

    def gestionar_perfiles(self):
        dialogo = DialogoGestionPerfiles(self)
        dialogo.exec()

        if dialogo.hubo_cambios:
            self.recargar_todo()

    def actualizar_panel_perfil(self):
        perfil = obtener_perfil_activo()

        if perfil is not None and self.panel_perfil is not None:
            self.panel_perfil.actualizar(perfil)

    def recargar_todo(self):
        """Refresca la barra lateral y todas las páginas."""

        self.actualizar_panel_perfil()

        for pagina in self.paginas.values():
            al_mostrar = getattr(pagina, "al_mostrar", None)

            if callable(al_mostrar):
                al_mostrar()
