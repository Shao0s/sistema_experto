"""Información y guía de uso de la interfaz."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QScrollArea,
)

from base_datos.BD import (
    contar_actividades_perfil,
    contar_analisis_perfil,
    obtener_perfil_activo,
)
from base_datos.conexion import RUTA_BD
from conocimiento.areas import AREAS
from conocimiento.preguntas import PREGUNTAS
from motor_inferencia.reglas import REGLAS


SECCIONES = [
    (
        "PD",
        "Plan del día",
        "Resumen de pendientes, recomendación del sistema experto, "
        "próximas actividades y progreso del perfil.",
    ),
    (
        "AC",
        "Actividades",
        "Registro de nuevas actividades con prioridad, fecha límite, "
        "duración y estado.",
    ),
    (
        "EV",
        "Evaluación",
        "Cuestionario del sistema experto, historial de evaluaciones "
        "y recomendaciones agrupadas por área.",
    ),
    (
        "ES",
        "Estadísticas",
        "Distribución por estado y prioridad, cumplimiento, horas "
        "planificadas y actividad de los últimos días.",
    ),
    (
        "CO",
        "Configuración",
        "Gestión de perfiles, preferencias, exportación de datos y "
        "copias de seguridad.",
    ),
    (
        "IN",
        "Información",
        "Guía de uso de la interfaz y explicación del funcionamiento "
        "del sistema experto.",
    ),
]


class TarjetaSeccion(QFrame):
    """Tarjeta que describe una sección de la interfaz."""

    def __init__(self, iniciales, titulo, descripcion, al_abrir):
        super().__init__()

        self.setObjectName("tarjeta_info")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 15, 16, 15)
        layout.setSpacing(8)

        encabezado = QHBoxLayout()
        encabezado.setSpacing(10)

        insignia = QLabel(iniciales)
        insignia.setObjectName("insignia_seccion")
        insignia.setAlignment(Qt.AlignmentFlag.AlignCenter)

        etiqueta_titulo = QLabel(titulo)
        etiqueta_titulo.setObjectName("titulo_tarjeta")

        encabezado.addWidget(insignia)
        encabezado.addWidget(etiqueta_titulo, 1)

        texto = QLabel(descripcion)
        texto.setObjectName("texto_info")
        texto.setWordWrap(True)

        boton = QPushButton("Abrir sección")
        boton.setObjectName("boton_secundario")
        boton.setCursor(Qt.CursorShape.PointingHandCursor)
        boton.clicked.connect(al_abrir)

        layout.addLayout(encabezado)
        layout.addWidget(texto)
        layout.addWidget(boton, 0, Qt.AlignmentFlag.AlignRight)

        self.setMinimumHeight(165)


class Informacion(QWidget):

    def __init__(self, navegar=None):
        super().__init__()

        self.navegar = navegar
        self.detalles = {}

        self.construir_interfaz()
        self.actualizar()

    def construir_interfaz(self):
        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        principal.setSpacing(16)

        titulo = QLabel("Información de la interfaz")
        titulo.setObjectName("titulo")

        descripcion = QLabel(
            "Conoce qué hace cada sección y cómo el sistema experto "
            "convierte tus respuestas en recomendaciones."
        )
        descripcion.setObjectName("subtitulo")
        descripcion.setWordWrap(True)

        principal.addWidget(titulo)
        principal.addWidget(descripcion)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        contenido = QWidget()
        layout = QVBoxLayout(contenido)
        layout.setContentsMargins(0, 0, 6, 8)
        layout.setSpacing(16)

        layout.addWidget(self.crear_presentacion())
        layout.addWidget(self.crear_secciones())
        layout.addWidget(self.crear_funcionamiento())
        layout.addWidget(self.crear_perfiles())
        layout.addWidget(self.crear_detalles())
        layout.addWidget(self.crear_consejos())
        layout.addStretch()

        scroll.setWidget(contenido)
        principal.addWidget(scroll, 1)

    def crear_presentacion(self):
        panel = QFrame()
        panel.setObjectName("panel_info_destacado")

        layout = QHBoxLayout(panel)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(16)

        icono = QLabel("▣")
        icono.setObjectName("icono_info")
        icono.setAlignment(Qt.AlignmentFlag.AlignCenter)

        textos = QVBoxLayout()
        textos.setSpacing(5)

        titulo = QLabel("Tiempo claro")
        titulo.setObjectName("titulo_info_destacado")

        descripcion = QLabel(
            "Un sistema experto de productividad personal que combina "
            "gestión de actividades, perfiles independientes y un motor "
            "de reglas para recomendarte cómo organizar mejor tu tiempo."
        )
        descripcion.setObjectName("texto_info_destacado")
        descripcion.setWordWrap(True)

        textos.addWidget(titulo)
        textos.addWidget(descripcion)

        layout.addWidget(icono)
        layout.addLayout(textos, 1)

        return panel

    def crear_secciones(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        titulo = QLabel("Secciones de la interfaz")
        titulo.setObjectName("titulo_panel")

        layout.addWidget(titulo)

        grid = QGridLayout()
        grid.setSpacing(12)

        for indice, (iniciales, nombre, descripcion) in enumerate(
            SECCIONES
        ):
            tarjeta = TarjetaSeccion(
                iniciales,
                nombre,
                descripcion,
                lambda _checked=False, seccion=nombre:
                self._navegar(seccion),
            )

            grid.addWidget(
                tarjeta,
                indice // 2,
                indice % 2,
            )

        layout.addLayout(grid)

        return panel

    def crear_funcionamiento(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        titulo = QLabel("Cómo funciona el sistema experto")
        titulo.setObjectName("titulo_panel")

        pasos = [
            (
                "1. Hechos iniciales",
                "Al responder el cuestionario de Evaluación se construye "
                "una base de hechos con tus hábitos y dificultades.",
            ),
            (
                "2. Encadenamiento hacia adelante",
                f"El motor evalúa {len(REGLAS)} reglas de producción. "
                "Cada regla que cumple sus condiciones genera una "
                "conclusión y una recomendación; las conclusiones pueden "
                "activar nuevas reglas.",
            ),
            (
                "3. Recomendaciones",
                "Las recomendaciones se guardan en la base de datos y se "
                "muestran agrupadas por área: priorización, organización, "
                "gestión del tiempo, concentración, fatiga y seguimiento.",
            ),
        ]

        for encabezado, texto in pasos:
            titulo_paso = QLabel(encabezado)
            titulo_paso.setObjectName("subtitulo_fuerte")

            cuerpo = QLabel(texto)
            cuerpo.setObjectName("texto_info")
            cuerpo.setWordWrap(True)

            layout.addWidget(titulo_paso)
            layout.addWidget(cuerpo)

        etiqueta_areas = QLabel("Áreas de conocimiento")
        etiqueta_areas.setObjectName("subtitulo_fuerte")
        layout.addWidget(etiqueta_areas)

        grid_areas = QGridLayout()
        grid_areas.setSpacing(10)

        for indice, (area, reglas) in enumerate(AREAS):
            tarjeta = QFrame()
            tarjeta.setObjectName("area_conocimiento")

            layout_area = QVBoxLayout(tarjeta)
            layout_area.setContentsMargins(12, 10, 12, 10)
            layout_area.setSpacing(3)

            nombre_area = QLabel(area)
            nombre_area.setObjectName("nombre_area")

            detalle_area = QLabel(", ".join(reglas))
            detalle_area.setObjectName("detalle_actividad")

            layout_area.addWidget(nombre_area)
            layout_area.addWidget(detalle_area)

            grid_areas.addWidget(
                tarjeta,
                indice // 3,
                indice % 3,
            )

        layout.addLayout(grid_areas)

        return panel

    def crear_perfiles(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(9)

        titulo = QLabel("Perfiles de usuario")
        titulo.setObjectName("titulo_panel")

        texto = QLabel(
            "Puedes crear varios perfiles (personal, estudio, trabajo o "
            "emprendimiento). Cada perfil mantiene sus propias actividades, "
            "evaluaciones, estadísticas y preferencias. Cambia de perfil "
            "desde el panel inferior de la barra lateral o desde "
            "Configuración."
        )
        texto.setObjectName("texto_info")
        texto.setWordWrap(True)

        layout.addWidget(titulo)
        layout.addWidget(texto)

        return panel

    def crear_detalles(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        titulo = QLabel("Detalles técnicos")
        titulo.setObjectName("titulo_panel")

        filas = QGridLayout()
        filas.setHorizontalSpacing(18)
        filas.setVerticalSpacing(8)

        claves = [
            ("Perfil activo", "perfil"),
            ("Actividades del perfil", "actividades"),
            ("Evaluaciones realizadas", "analisis"),
            ("Reglas de producción", "reglas"),
            ("Preguntas del cuestionario", "preguntas"),
            ("Base de datos", "ruta"),
        ]

        for fila, (etiqueta, clave) in enumerate(claves):
            nombre = QLabel(etiqueta)
            nombre.setObjectName("etiqueta_formulario")

            valor = QLabel("—")
            valor.setObjectName("texto_info")
            valor.setWordWrap(True)
            valor.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextSelectableByMouse
            )

            self.detalles[clave] = valor

            filas.addWidget(nombre, fila, 0)
            filas.addWidget(valor, fila, 1)

        filas.setColumnStretch(1, 1)

        layout.addWidget(titulo)
        layout.addLayout(filas)

        return panel

    def crear_consejos(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(9)

        titulo = QLabel("Consejos de uso")
        titulo.setObjectName("titulo_panel")

        consejos = [
            "Registra primero tus actividades del día; el Plan del día "
            "mostrará las más próximas a vencer.",
            "Marca como completadas las actividades para que las "
            "estadísticas y la meta diaria reflejen tu avance.",
            "Realiza una evaluación al menos una vez por semana para "
            "descubrir nuevos hábitos de mejora.",
            "Crea un perfil por contexto si quieres separar estudio, "
            "trabajo y proyectos personales.",
            "Exporta tu información o crea una copia de seguridad desde "
            "Configuración antes de cambiar de equipo.",
        ]

        for consejo in consejos:
            etiqueta = QLabel(f"•  {consejo}")
            etiqueta.setObjectName("texto_info")
            etiqueta.setWordWrap(True)
            layout.addWidget(etiqueta)

        return panel

    def _navegar(self, seccion):
        if self.navegar is not None:
            self.navegar(seccion)

    def al_mostrar(self):
        self.actualizar()

    def actualizar(self):
        perfil = obtener_perfil_activo()

        if perfil is None:
            return

        self.detalles["perfil"].setText(
            f"{perfil['nombre']} · {perfil['tipo_perfil']}"
        )
        self.detalles["actividades"].setText(
            str(contar_actividades_perfil(perfil["id_perfil"]))
        )
        self.detalles["analisis"].setText(
            str(contar_analisis_perfil(perfil["id_perfil"]))
        )
        self.detalles["reglas"].setText(str(len(REGLAS)))
        self.detalles["preguntas"].setText(str(len(PREGUNTAS)))
        self.detalles["ruta"].setText(str(RUTA_BD))
