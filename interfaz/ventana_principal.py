
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
)
from PyQt6.QtCore import Qt

from base_datos.BD import guardar_configuracion, obtener_perfil_activo

from .paginas.dashboard import Dashboard
from .paginas.actividades import Actividades
from .paginas.bitacora import Bitacora
from .paginas.estadisticas import Estadisticas
from .paginas.configuracion import Configuracion
from .paginas.informacion import Informacion
from .estilos import aplicar_tema, modo_actual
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

    # =====================================================
    # INTERFAZ PRINCIPAL
    # =====================================================

    def construir_interfaz(self):

        central = QWidget()
        self.setCentralWidget(central)

        layout_principal = QHBoxLayout(central)
        layout_principal.setContentsMargins(12, 12, 12, 12)
        layout_principal.setSpacing(14)

        self.crear_barra_lateral(layout_principal)
        self.crear_area_principal(layout_principal)

        self.mostrar_seccion("Plan del día")

    # =====================================================
    # BARRA LATERAL
    # =====================================================

    def crear_barra_lateral(self, layout_principal):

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
            ("Evaluación", "EV"),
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

        # CAMBIO DE TEMA

        self.boton_tema = QPushButton()
        self.boton_tema.setObjectName("boton_tema")
        self.boton_tema.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.boton_tema.clicked.connect(self.alternar_tema)

        layout_sidebar.addWidget(self.boton_tema)
        layout_sidebar.addSpacing(10)

        self.actualizar_boton_tema()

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

        layout_principal.addWidget(sidebar)

    # =====================================================
    # ÁREA PRINCIPAL Y PÁGINAS
    # =====================================================

    def crear_area_principal(self, layout_principal):

        contenido = QFrame()
        contenido.setObjectName("contenido")

        layout_contenido = QVBoxLayout(contenido)
        layout_contenido.setContentsMargins(22, 18, 22, 18)

        self.paginas_widget = QStackedWidget()

        self.registrar_paginas()

        layout_contenido.addWidget(self.paginas_widget)
        layout_principal.addWidget(contenido, 1)

    def registrar_paginas(self):

        # PLAN DEL DÍA

        self.dashboard = Dashboard()

        self.dashboard.boton_recomendacion.clicked.connect(
            lambda: self.mostrar_seccion("Evaluación")
        )

        self.registrar_pagina(
            "Plan del día",
            self.dashboard
        )

        # ACTIVIDADES

        self.actividades = Actividades()

        self.registrar_pagina(
            "Actividades",
            self.actividades
        )

        # EVALUACIÓN

        self.bitacora = Bitacora()

        self.registrar_pagina(
            "Evaluación",
            self.bitacora
        )

        # ESTADÍSTICAS

        self.estadisticas = Estadisticas()

        self.registrar_pagina(
            "Estadísticas",
            self.estadisticas
        )

        # CONFIGURACIÓN

        self.configuracion = Configuracion(
            al_cambiar=self.recargar_todo
        )

        self.registrar_pagina(
            "Configuración",
            self.configuracion
        )

        # INFORMACIÓN

        self.informacion = Informacion(
            navegar=self.mostrar_seccion
        )

        self.registrar_pagina(
            "Información",
            self.informacion
        )

    def registrar_pagina(self, nombre, pagina):

        self.paginas[nombre] = pagina
        self.paginas_widget.addWidget(pagina)

    # =====================================================
    # NAVEGACIÓN
    # =====================================================

    def mostrar_seccion(self, nombre):

        pagina = self.paginas.get(nombre)

        if pagina is None:
            return

        self.paginas_widget.setCurrentWidget(pagina)

        al_mostrar = getattr(
            pagina,
            "al_mostrar",
            None
        )

        if callable(al_mostrar):
            al_mostrar()

        for nombre_boton, boton in self.botones.items():

            activo = nombre_boton == nombre

            boton.setProperty("activo", activo)

            boton.style().unpolish(boton)
            boton.style().polish(boton)
            boton.update()

    # =====================================================
    # TEMA CLARO / OSCURO
    # =====================================================

    def alternar_tema(self):

        nuevo = "claro" if modo_actual() == "oscuro" else "oscuro"

        aplicar_tema(QApplication.instance(), nuevo)
        guardar_configuracion("tema", nuevo)

        self.actualizar_boton_tema()
        self.recargar_todo()

    def actualizar_boton_tema(self):

        if modo_actual() == "oscuro":
            self.boton_tema.setText("  ☀     Modo claro")
            self.boton_tema.setToolTip("Cambiar al tema claro")
        else:
            self.boton_tema.setText("  ☾     Modo oscuro")
            self.boton_tema.setToolTip("Cambiar al tema oscuro")

    # =====================================================
    # GESTIÓN DE PERFILES
    # =====================================================

    def gestionar_perfiles(self):

        dialogo = DialogoGestionPerfiles(self)
        dialogo.exec()

        if dialogo.hubo_cambios:
            self.recargar_todo()

    def actualizar_panel_perfil(self):

        perfil = obtener_perfil_activo()

        if (
            perfil is not None
            and self.panel_perfil is not None
        ):
            self.panel_perfil.actualizar(perfil)

    # =====================================================
    # ACTUALIZACIÓN GENERAL
    # =====================================================

    def recargar_todo(self):
        """Actualiza el perfil y la información de las páginas."""

        self.actualizar_panel_perfil()

        for pagina in self.paginas.values():

            al_mostrar = getattr(
                pagina,
                "al_mostrar",
                None
            )

            if callable(al_mostrar):
                al_mostrar()
 