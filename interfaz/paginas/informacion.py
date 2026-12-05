"""Documentación general del sistema experto Tiempo claro."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QScrollArea,
)


class TarjetaConcepto(QFrame):
    """Tarjeta breve para describir un componente del sistema."""

    def __init__(self, titulo, descripcion, parent=None):
        super().__init__(parent)

        self.setObjectName("tarjeta_info")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 15, 16, 15)
        layout.setSpacing(7)

        etiqueta_titulo = QLabel(titulo)
        etiqueta_titulo.setObjectName("titulo_tarjeta")

        etiqueta_descripcion = QLabel(descripcion)
        etiqueta_descripcion.setObjectName("texto_info")
        etiqueta_descripcion.setWordWrap(True)

        layout.addWidget(etiqueta_titulo)
        layout.addWidget(etiqueta_descripcion)


class Informacion(QWidget):
    """Presenta el propósito, arquitectura y alcance de Tiempo claro."""

    def __init__(self):
        super().__init__()
        self.construir_interfaz()

    def construir_interfaz(self):
        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        principal.setSpacing(16)

        titulo = QLabel("Información")
        titulo.setObjectName("titulo")

        descripcion = QLabel(
            "Documentación general del producto y de su funcionamiento."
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
        layout.addWidget(self.crear_bloque(
            "Objetivo del sistema",
            "Tiempo claro tiene como objetivo apoyar la organización de la "
            "productividad personal mediante la gestión de actividades y el "
            "análisis de hábitos. A partir de la información proporcionada "
            "por el usuario, identifica situaciones que pueden dificultar "
            "la planificación y genera recomendaciones para mejorar la "
            "administración del tiempo.",
        ))
        layout.addWidget(self.crear_bloque(
            "Problema que busca resolver",
            "La acumulación de tareas, la falta de priorización, las "
            "estimaciones poco precisas, las interrupciones y la ausencia "
            "de seguimiento pueden provocar retrasos y dificultar el "
            "cumplimiento de objetivos. El sistema relaciona estos factores "
            "mediante hechos y reglas para ofrecer orientación organizada, "
            "en lugar de presentar recomendaciones aisladas.",
        ))
        layout.addWidget(self.crear_arquitectura())
        layout.addWidget(self.crear_funcionamiento())
        layout.addWidget(self.crear_tecnologias())
        layout.addWidget(self.crear_alcances())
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

        nombre = QLabel("Tiempo claro")
        nombre.setObjectName("titulo_info_destacado")

        resumen = QLabel(
            "Sistema experto de productividad personal basado en reglas "
            "de producción y encadenamiento hacia adelante (Forward Chaining)."
        )
        resumen.setObjectName("texto_info_destacado")
        resumen.setWordWrap(True)

        textos.addWidget(nombre)
        textos.addWidget(resumen)

        layout.addWidget(icono)
        layout.addLayout(textos, 1)

        return panel

    def crear_bloque(self, titulo, texto):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(9)

        encabezado = QLabel(titulo)
        encabezado.setObjectName("titulo_panel")

        cuerpo = QLabel(texto)
        cuerpo.setObjectName("texto_info")
        cuerpo.setWordWrap(True)

        layout.addWidget(encabezado)
        layout.addWidget(cuerpo)

        return panel

    def crear_arquitectura(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        titulo = QLabel("Arquitectura general")
        titulo.setObjectName("titulo_panel")
        layout.addWidget(titulo)

        descripcion = QLabel(
            "La aplicación separa el conocimiento, el razonamiento, "
            "la coordinación de procesos, el almacenamiento y la "
            "presentación para mantener responsabilidades definidas."
        )
        descripcion.setObjectName("texto_info")
        descripcion.setWordWrap(True)
        layout.addWidget(descripcion)

        componentes = [
            (
                "Base de conocimientos",
                "Contiene la definición de hechos, preguntas, áreas de "
                "conocimiento y reglas que representan criterios de "
                "productividad.",
            ),
            (
                "Base de hechos",
                "Reúne los datos conocidos del análisis. Incluye respuestas "
                "del usuario y hechos nuevos derivados durante la inferencia.",
            ),
            (
                "Motor de inferencia",
                "Evalúa las condiciones de las reglas, incorpora conclusiones "
                "y registra las reglas que se activan.",
            ),
            (
                "Servicios y persistencia",
                "Coordinan el análisis y almacenan perfiles, actividades, "
                "evaluaciones, hechos y recomendaciones en SQLite.",
            ),
            (
                "Interfaz gráfica",
                "Permite administrar actividades, responder evaluaciones "
                "y consultar los resultados mediante ventanas y páginas.",
            ),
        ]

        grid = QGridLayout()
        grid.setSpacing(12)

        for indice, (nombre, detalle) in enumerate(componentes):
            grid.addWidget(
                TarjetaConcepto(nombre, detalle),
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
        layout.setSpacing(10)

        titulo = QLabel("Método de inferencia: Forward Chaining")
        titulo.setObjectName("titulo_panel")
        layout.addWidget(titulo)

        introduccion = QLabel(
            "El encadenamiento hacia adelante es un método de inferencia "
            "dirigido por datos: parte de los hechos disponibles y busca "
            "qué conclusiones pueden obtenerse mediante las reglas."
        )
        introduccion.setObjectName("texto_info")
        introduccion.setWordWrap(True)
        layout.addWidget(introduccion)

        pasos = [
            (
                "1. Entrada de información",
                "El usuario responde el cuestionario y sus respuestas "
                "conocidas se convierten en hechos iniciales.",
            ),
            (
                "2. Evaluación de reglas",
                "El motor compara las condiciones de las reglas con los "
                "hechos disponibles.",
            ),
            (
                "3. Generación de conclusiones",
                "Cuando una regla cumple sus condiciones, sus conclusiones "
                "se agregan a la base de hechos y se registra su recomendación.",
            ),
            (
                "4. Nuevas iteraciones",
                "Las conclusiones recién agregadas pueden activar otras "
                "reglas. El proceso continúa hasta que ya no se generan "
                "hechos nuevos.",
            ),
            (
                "5. Presentación y almacenamiento",
                "El resultado del análisis se conserva para su consulta "
                "posterior y se presenta al usuario.",
            ),
        ]

        for encabezado, detalle in pasos:
            nombre_paso = QLabel(encabezado)
            nombre_paso.setObjectName("subtitulo_fuerte")

            texto_paso = QLabel(detalle)
            texto_paso.setObjectName("texto_info")
            texto_paso.setWordWrap(True)

            layout.addWidget(nombre_paso)
            layout.addWidget(texto_paso)

        return panel

    def crear_tecnologias(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        titulo = QLabel("Tecnologías utilizadas")
        titulo.setObjectName("titulo_panel")
        layout.addWidget(titulo)

        tecnologias = [
            ("Python", "Lenguaje de programación de la aplicación y la lógica."),
            ("PyQt6", "Biblioteca utilizada para construir la interfaz gráfica."),
            ("SQLite", "Sistema de base de datos relacional para la persistencia local."),
            ("Git y GitHub", "Herramientas para el control de versiones y alojamiento del código."),
        ]

        grid = QGridLayout()
        grid.setSpacing(12)

        for indice, (nombre, detalle) in enumerate(tecnologias):
            grid.addWidget(
                TarjetaConcepto(nombre, detalle),
                indice // 2,
                indice % 2,
            )

        layout.addLayout(grid)
        return panel

    def crear_alcances(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        titulo = QLabel("Alcances y limitaciones")
        titulo.setObjectName("titulo_panel")
        layout.addWidget(titulo)

        secciones = [
            (
                "Alcances",
                [
                    "Registrar y organizar actividades por perfil.",
                    "Analizar respuestas mediante un conjunto explícito de reglas.",
                    "Generar conclusiones y recomendaciones relacionadas con "
                    "la productividad personal.",
                    "Conservar evaluaciones y datos para consultas posteriores.",
                ],
            ),
            (
                "Limitaciones",
                [
                    "Las conclusiones dependen de la precisión y veracidad "
                    "de las respuestas del usuario.",
                    "El conocimiento está representado por reglas heurísticas "
                    "definidas previamente; el sistema no aprende "
                    "automáticamente de nuevos casos.",
                    "Las recomendaciones son orientativas y no sustituyen "
                    "el criterio ni las decisiones del usuario.",
                    "La calidad y cobertura de los resultados dependen de "
                    "las preguntas y reglas implementadas.",
                ],
            ),
        ]

        for encabezado, elementos in secciones:
            nombre = QLabel(encabezado)
            nombre.setObjectName("subtitulo_fuerte")
            layout.addWidget(nombre)

            for elemento in elementos:
                texto = QLabel(f"•  {elemento}")
                texto.setObjectName("texto_info")
                texto.setWordWrap(True)
                layout.addWidget(texto)

        return panel
