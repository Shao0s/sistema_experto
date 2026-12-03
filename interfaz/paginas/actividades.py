import sqlite3

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QDateEdit,
    QSpinBox,
    QMessageBox
)

from PyQt6.QtCore import QDate

from base_datos.BD import (
    obtener_perfil_activo,
    registrar_actividad,
)


class Actividades(QWidget):

    def __init__(self):
        super().__init__()

        self.construir_interfaz()
        self.aplicar_predeterminados()

    def construir_interfaz(self):

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        principal.setSpacing(20)

        # ENCABEZADO
        encabezado = QVBoxLayout()

        titulo = QLabel("Gestión de actividades")
        titulo.setObjectName("titulo")

        self.etiqueta_perfil = QLabel(
            "Registra y organiza tus actividades."
        )
        self.etiqueta_perfil.setObjectName("subtitulo")

        encabezado.addWidget(titulo)
        encabezado.addWidget(self.etiqueta_perfil)

        principal.addLayout(encabezado)

        # FORMULARIO
        formulario = QFrame()
        formulario.setObjectName("tarjeta")

        layout_formulario = QVBoxLayout(formulario)
        layout_formulario.setContentsMargins(20, 20, 20, 20)
        layout_formulario.setSpacing(12)

        campos = QGridLayout()
        campos.setSpacing(12)

        # NOMBRE DE LA ACTIVIDAD
        campos.addWidget(
            QLabel("Nombre de la actividad"), 0, 0
        )

        self.campo_titulo = QLineEdit()
        self.campo_titulo.setPlaceholderText(
            "Ej. Estudiar programación"
        )
        campos.addWidget(self.campo_titulo, 1, 0)

        # PRIORIDAD
        campos.addWidget(QLabel("Prioridad"), 0, 1)

        self.campo_prioridad = QComboBox()
        self.campo_prioridad.addItems([
            "alta",
            "media",
            "baja"
        ])
        campos.addWidget(self.campo_prioridad, 1, 1)

        # URGENCIA
        campos.addWidget(QLabel("¿Es urgente?"), 2, 0)

        self.campo_urgente = QComboBox()
        self.campo_urgente.addItem("No", False)
        self.campo_urgente.addItem("Sí", True)
        campos.addWidget(self.campo_urgente, 3, 0)

        nota_urgente = QLabel(
            "Requiere atención pronto o tiene un plazo cercano."
        )
        nota_urgente.setObjectName("subtitulo")
        campos.addWidget(nota_urgente, 4, 0)

        # IMPORTANCIA
        campos.addWidget(QLabel("¿Es importante?"), 2, 1)

        self.campo_importante = QComboBox()
        self.campo_importante.addItem("No", False)
        self.campo_importante.addItem("Sí", True)
        campos.addWidget(self.campo_importante, 3, 1)

        nota_importante = QLabel(
            "Contribuye a tus objetivos o tiene consecuencias significativas."
        )
        nota_importante.setObjectName("subtitulo")
        campos.addWidget(nota_importante, 4, 1)

        # FECHA LÍMITE
        campos.addWidget(QLabel("Fecha límite"), 5, 0)

        self.campo_fecha = QDateEdit()
        self.campo_fecha.setCalendarPopup(True)
        self.campo_fecha.setDisplayFormat("yyyy-MM-dd")
        self.campo_fecha.setDate(QDate.currentDate())
        self.campo_fecha.setMinimumDate(QDate.currentDate())
        campos.addWidget(self.campo_fecha, 6, 0)

        # DURACIÓN
        campos.addWidget(
            QLabel("Duración estimada (minutos)"), 5, 1
        )

        self.campo_duracion = QSpinBox()
        self.campo_duracion.setRange(0, 100000)
        self.campo_duracion.setSpecialValueText(
            "Sin especificar"
        )
        campos.addWidget(self.campo_duracion, 6, 1)

        # ESTADO
        campos.addWidget(QLabel("Estado"), 7, 0)

        self.campo_estado = QComboBox()
        self.campo_estado.addItems([
            "pendiente",
            "en_proceso",
            "completada",
            "cancelada"
        ])
        campos.addWidget(self.campo_estado, 8, 0)

        # DESCRIPCIÓN
        campos.addWidget(QLabel("Descripción"), 7, 1)

        self.campo_descripcion = QTextEdit()
        self.campo_descripcion.setPlaceholderText(
            "Describe brevemente la actividad..."
        )
        self.campo_descripcion.setMaximumHeight(75)
        campos.addWidget(self.campo_descripcion, 8, 1)

        # BOTONES
        botones = QHBoxLayout()

        self.boton_guardar = QPushButton("Guardar actividad")
        self.boton_guardar.setObjectName("accion_principal")

        self.boton_limpiar = QPushButton("Limpiar formulario")
        self.boton_limpiar.setObjectName("boton_secundario")

        botones.addWidget(self.boton_guardar)
        botones.addWidget(self.boton_limpiar)
        botones.addStretch()

        layout_formulario.addLayout(campos)
        layout_formulario.addLayout(botones)

        principal.addWidget(formulario)
        principal.addStretch()

        # CONEXIONES
        self.boton_guardar.clicked.connect(
            self.guardar_actividad
        )
        self.boton_limpiar.clicked.connect(
            self.limpiar_formulario
        )

    # =====================================================
    # REGISTRAR ACTIVIDAD
    # =====================================================

    def guardar_actividad(self):
        """Registra una actividad en la base de datos."""

        titulo = self.campo_titulo.text().strip()
        descripcion = self.campo_descripcion.toPlainText().strip()
        prioridad = self.campo_prioridad.currentText()

        es_urgente = self.campo_urgente.currentData()
        es_importante = self.campo_importante.currentData()

        fecha_limite = self.campo_fecha.date().toString(
            "yyyy-MM-dd"
        )

        duracion = self.campo_duracion.value()

        if not titulo:
            QMessageBox.warning(
                self,
                "Dato obligatorio",
                "Ingresa el nombre de la actividad."
            )
            return

        try:
            registrar_actividad(
                titulo=titulo,
                prioridad=prioridad,
                es_urgente=es_urgente,
                es_importante=es_importante,
                descripcion=descripcion or None,
                fecha_limite=fecha_limite,
                duracion_minutos=duracion or None,
                estado=self.campo_estado.currentText()
            )

            QMessageBox.information(
                self,
                "Operación exitosa",
                "La actividad se registró correctamente."
            )

            self.limpiar_formulario()

        except sqlite3.IntegrityError:
            QMessageBox.warning(
                self,
                "Registro inválido",
                "La actividad está duplicada o no cumple "
                "las restricciones de la base de datos."
            )

        except (sqlite3.Error, ValueError) as error:
            QMessageBox.critical(
                self,
                "Error de base de datos",
                str(error)
            )

    # =====================================================
    # LIMPIAR FORMULARIO
    # =====================================================

    def limpiar_formulario(self):
        """Restablece los campos del formulario."""

        self.campo_titulo.clear()
        self.campo_descripcion.clear()

        self.campo_urgente.setCurrentIndex(0)
        self.campo_importante.setCurrentIndex(0)
        self.campo_estado.setCurrentIndex(0)

        self.aplicar_predeterminados()
    # =====================================================
    # PREFERENCIAS DEL PERFIL
    # =====================================================

    def aplicar_predeterminados(self):
        """Aplica la prioridad y duración habituales del perfil."""

        perfil = obtener_perfil_activo()

        prioridad = (
            perfil["prioridad_predeterminada"]
            if perfil is not None else "media"
        )
        duracion = (
            perfil["duracion_predeterminada"]
            if perfil is not None else 30
        )

        indice = self.campo_prioridad.findText(prioridad)

        if indice >= 0:
            self.campo_prioridad.setCurrentIndex(indice)

        self.campo_fecha.setDate(QDate.currentDate())
        self.campo_duracion.setValue(duracion)

    def al_mostrar(self):
        """Actualiza la información del perfil activo."""

        perfil = obtener_perfil_activo()

        if perfil is not None:
            self.etiqueta_perfil.setText(
                f"Registra y organiza las actividades del perfil "
                f"{perfil['nombre']}."
            )

        if (
            not self.campo_titulo.text().strip()
            and not self.campo_descripcion.toPlainText().strip()
        ):
            self.aplicar_predeterminados()
