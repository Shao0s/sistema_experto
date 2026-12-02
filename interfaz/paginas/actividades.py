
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

from base_datos.BD import registrar_actividad


class Actividades(QWidget):

    def __init__(self):
        super().__init__()

        self.construir_interfaz()

    def construir_interfaz(self):

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        principal.setSpacing(20)

        # ENCABEZADO
        encabezado = QVBoxLayout()

        titulo = QLabel("Gestión de actividades")
        titulo.setObjectName("titulo")

        descripcion = QLabel(
            "Registra y organiza tus actividades."
        )
        descripcion.setObjectName("subtitulo")

        encabezado.addWidget(titulo)
        encabezado.addWidget(descripcion)

        principal.addLayout(encabezado)

        # FORMULARIO
        formulario = QFrame()
        formulario.setObjectName("tarjeta")

        layout_formulario = QVBoxLayout(formulario)
        layout_formulario.setContentsMargins(20, 20, 20, 20)
        layout_formulario.setSpacing(12)

        campos = QGridLayout()
        campos.setSpacing(12)

        # TÍTULO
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

        # FECHA LÍMITE
        campos.addWidget(QLabel("Fecha límite"), 2, 0)

        self.campo_fecha = QDateEdit()
        self.campo_fecha.setCalendarPopup(True)
        self.campo_fecha.setDisplayFormat("yyyy-MM-dd")
        self.campo_fecha.setDate(QDate.currentDate())
        self.campo_fecha.setMinimumDate(QDate.currentDate())
        campos.addWidget(self.campo_fecha, 3, 0)

        # DURACIÓN
        campos.addWidget(
            QLabel("Duración estimada (minutos)"), 2, 1
        )

        self.campo_duracion = QSpinBox()
        self.campo_duracion.setRange(0, 100000)
        self.campo_duracion.setSpecialValueText(
            "Sin especificar"
        )
        campos.addWidget(self.campo_duracion, 3, 1)

        # ESTADO
        campos.addWidget(QLabel("Estado"), 4, 0)

        self.campo_estado = QComboBox()
        self.campo_estado.addItems([
            "pendiente",
            "en_proceso",
            "completada",
            "cancelada"
        ])
        campos.addWidget(self.campo_estado, 5, 0)

        # DESCRIPCIÓN
        campos.addWidget(QLabel("Descripción"), 4, 1)

        self.campo_descripcion = QTextEdit()
        self.campo_descripcion.setPlaceholderText(
            "Describe brevemente la actividad..."
        )
        self.campo_descripcion.setMaximumHeight(75)
        campos.addWidget(self.campo_descripcion, 5, 1)

        # BOTONES
        botones = QHBoxLayout()

        self.boton_guardar = QPushButton("Guardar actividad")
        self.boton_guardar.setObjectName("accion_principal")

        botones.addWidget(self.boton_guardar)
        botones.addStretch()

        layout_formulario.addLayout(campos)
        layout_formulario.addLayout(botones)

        principal.addWidget(formulario)
        principal.addStretch()

        # CONEXIONES
        self.boton_guardar.clicked.connect(
            self.guardar_actividad
        )


    # =====================================================
    # REGISTRAR ACTIVIDAD
    # =====================================================

    def guardar_actividad(self):
        """Registra una actividad en la base de datos."""

        titulo = self.campo_titulo.text().strip()
        descripcion = self.campo_descripcion.toPlainText().strip()
        prioridad = self.campo_prioridad.currentText()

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
                descripcion=descripcion or None,
                fecha_limite=fecha_limite,
                duracion_minutos=duracion or None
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
        self.campo_prioridad.setCurrentIndex(0)
        self.campo_fecha.setDate(QDate.currentDate())
        self.campo_duracion.setValue(0)
        self.campo_estado.setCurrentIndex(0)
