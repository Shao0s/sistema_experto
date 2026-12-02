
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

from .paginas.dashboard import Dashboard
from .paginas.actividades import Actividades


class VentanaPrincipal(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Sistema Experto de Productividad")
        self.setMinimumSize(1100, 700)
        self.resize(1350, 800)

        self.botones = {}
        self.paginas = {}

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
        sidebar.setFixedWidth(190)

        layout_sidebar = QVBoxLayout(sidebar)
        layout_sidebar.setContentsMargins(14, 22, 14, 18)
        layout_sidebar.setSpacing(10)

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
        layout_sidebar.addSpacing(25)

        # NAVEGACIÓN

        secciones = [
            ("Plan del día", "PD"),
            ("Bitácora", "BI"),
            ("Estadísticas", "ES"),
            ("Configuración", "CO")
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

        perfil = QHBoxLayout()
        perfil.setSpacing(9)

        avatar = QLabel("U")
        avatar.setObjectName("avatar_usuario")
        avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)

        informacion_perfil = QVBoxLayout()
        informacion_perfil.setSpacing(2)

        usuario = QLabel("Usuario")
        usuario.setObjectName("nombre_usuario")

        tipo_usuario = QLabel("Perfil de usuario")
        tipo_usuario.setObjectName("subtitulo_usuario")

        informacion_perfil.addWidget(usuario)
        informacion_perfil.addWidget(tipo_usuario)

        perfil.addWidget(avatar)
        perfil.addLayout(informacion_perfil)

        layout_sidebar.addLayout(perfil)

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

        self.paginas["Plan del día"] = self.dashboard
        self.paginas_widget.addWidget(self.dashboard)

        # ACTIVIDADES

        self.actividades = Actividades()

        self.paginas["Actividades"] = self.actividades
        self.paginas_widget.addWidget(self.actividades)

        # OTRAS SECCIONES

        otras_secciones = [
            "Bitácora",
            "Estadísticas",
            "Configuración"
        ]

        for seccion in otras_secciones:

            pagina = QWidget()
            layout_pagina = QVBoxLayout(pagina)

            titulo = QLabel(seccion)
            titulo.setObjectName("titulo")

            descripcion = QLabel(
                "Esta sección estará disponible próximamente."
            )
            descripcion.setObjectName("subtitulo")

            layout_pagina.addWidget(titulo)
            layout_pagina.addWidget(descripcion)
            layout_pagina.addStretch()

            self.paginas[seccion] = pagina
            self.paginas_widget.addWidget(pagina)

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

        if nombre == "Plan del día":
            self.dashboard.actualizar_dashboard()

        for nombre_boton, boton in self.botones.items():

            activo = nombre_boton == nombre

            boton.setProperty("activo", activo)

            boton.style().unpolish(boton)
            boton.style().polish(boton)
            boton.update()
