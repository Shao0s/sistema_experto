
import sqlite3

from PyQt6.QtWidgets import (
    QWidget,
    QDialog,
    QFormLayout,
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
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QAbstractItemView,
    QHeaderView,
    QScrollArea,
    QSizePolicy,
)

from PyQt6.QtCore import QDate, Qt

from base_datos.BD import (
    obtener_perfil_activo,
    registrar_actividad,
    obtener_actividades,
    actualizar_actividad,
    eliminar_actividad,
    obtener_actividad,
)


class DialogoEditarActividad(QDialog):
    """Diálogo independiente para editar una actividad existente."""

    def __init__(self, id_actividad, actividad, parent=None):
        super().__init__(parent)

        self.id_actividad = id_actividad
        self.actividad = actividad

        self.setObjectName("dialogo_editar")
        self.setWindowTitle("Editar actividad")
        self.setMinimumWidth(520)
        self.resize(600, 650)

        self.construir_interfaz()
        self.cargar_datos(actividad)

    def construir_interfaz(self):
        principal = QVBoxLayout(self)
        principal.setContentsMargins(28, 24, 28, 24)
        principal.setSpacing(16)

        titulo = QLabel("Editar actividad")
        titulo.setObjectName("titulo_dialogo")

        subtitulo = QLabel(
            "Modifica la información de la actividad seleccionada."
        )
        subtitulo.setObjectName("subtitulo_dialogo")

        principal.addWidget(titulo)
        principal.addWidget(subtitulo)

        separador = QFrame()
        separador.setObjectName("separador_horizontal")
        separador.setFrameShape(QFrame.Shape.HLine)
        principal.addWidget(separador)

        formulario = QFormLayout()
        formulario.setSpacing(12)
        formulario.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        def crear_etiqueta(texto):
            etiqueta = QLabel(texto)
            etiqueta.setObjectName("etiqueta_formulario")
            return etiqueta

        self.campo_titulo = QLineEdit()
        self.campo_titulo.setPlaceholderText("Nombre de la actividad")
        formulario.addRow(
            crear_etiqueta("Nombre de la actividad"),
            self.campo_titulo
        )

        self.campo_descripcion = QTextEdit()
        self.campo_descripcion.setPlaceholderText(
            "Describe brevemente la actividad..."
        )
        self.campo_descripcion.setMaximumHeight(90)
        formulario.addRow(
            crear_etiqueta("Descripción"),
            self.campo_descripcion
        )

        self.campo_prioridad = QComboBox()
        self.campo_prioridad.addItems(["alta", "media", "baja"])
        formulario.addRow(
            crear_etiqueta("Prioridad"),
            self.campo_prioridad
        )

        self.campo_urgente = QComboBox()
        self.campo_urgente.addItem("No", False)
        self.campo_urgente.addItem("Sí", True)
        formulario.addRow(
            crear_etiqueta("¿Es urgente?"),
            self.campo_urgente
        )

        self.campo_importante = QComboBox()
        self.campo_importante.addItem("No", False)
        self.campo_importante.addItem("Sí", True)
        formulario.addRow(
            crear_etiqueta("¿Es importante?"),
            self.campo_importante
        )

        self.campo_fecha = QDateEdit()
        self.campo_fecha.setCalendarPopup(True)
        self.campo_fecha.setDisplayFormat("yyyy-MM-dd")
        self.campo_fecha.setMinimumDate(QDate(1900, 1, 1))
        formulario.addRow(
            crear_etiqueta("Fecha límite"),
            self.campo_fecha
        )

        self.campo_duracion = QSpinBox()
        self.campo_duracion.setRange(0, 100000)
        self.campo_duracion.setSpecialValueText("Sin especificar")
        formulario.addRow(
            crear_etiqueta("Duración (minutos)"),
            self.campo_duracion
        )

        self.campo_estado = QComboBox()
        self.campo_estado.addItems([
            "pendiente",
            "en_proceso",
            "completada",
            "cancelada"
        ])
        formulario.addRow(
            crear_etiqueta("Estado"),
            self.campo_estado
        )

        principal.addLayout(formulario)

        separador_final = QFrame()
        separador_final.setObjectName("separador_horizontal")
        separador_final.setFrameShape(QFrame.Shape.HLine)
        principal.addWidget(separador_final)

        botones = QHBoxLayout()
        botones.addStretch()

        self.boton_cancelar = QPushButton("Cancelar")
        self.boton_cancelar.setObjectName("boton_cancelar_dialogo")

        self.boton_guardar = QPushButton("Guardar cambios")
        self.boton_guardar.setObjectName("boton_guardar_dialogo")

        botones.addWidget(self.boton_cancelar)
        botones.addWidget(self.boton_guardar)
        principal.addLayout(botones)

        self.boton_cancelar.clicked.connect(self.reject)
        self.boton_guardar.clicked.connect(self.guardar_cambios)

    def cargar_datos(self, actividad):
        self.campo_titulo.setText(actividad["titulo"] or "")
        self.campo_descripcion.setPlainText(
            actividad["descripcion"] or ""
        )
        self.campo_prioridad.setCurrentText(actividad["prioridad"])
        self.campo_urgente.setCurrentIndex(
            self.campo_urgente.findData(bool(actividad["es_urgente"]))
        )
        self.campo_importante.setCurrentIndex(
            self.campo_importante.findData(bool(actividad["es_importante"]))
        )
        self.campo_estado.setCurrentText(actividad["estado"])

        fecha_texto = actividad["fecha_limite"]
        fecha = QDate.fromString(fecha_texto, "yyyy-MM-dd") if fecha_texto else QDate.currentDate()
        self.campo_fecha.setDate(
            fecha if fecha.isValid() else QDate.currentDate()
        )
        self.campo_duracion.setValue(actividad["duracion_minutos"] or 0)

    def guardar_cambios(self):
        titulo = self.campo_titulo.text().strip()
        if not titulo:
            QMessageBox.warning(
                self,
                "Dato obligatorio",
                "Ingresa el nombre de la actividad."
            )
            return

        datos = {
            "titulo": titulo,
            "descripcion": self.campo_descripcion.toPlainText().strip() or None,
            "prioridad": self.campo_prioridad.currentText(),
            "es_urgente": self.campo_urgente.currentData(),
            "es_importante": self.campo_importante.currentData(),
            "fecha_limite": self.campo_fecha.date().toString("yyyy-MM-dd"),
            "duracion_minutos": self.campo_duracion.value() or None,
            "estado": self.campo_estado.currentText(),
        }

        try:
            actualizado = actualizar_actividad(self.id_actividad, **datos)
            if not actualizado:
                QMessageBox.warning(
                    self,
                    "Actividad no encontrada",
                    "No fue posible actualizar la actividad."
                )
                return

            QMessageBox.information(
                self,
                "Operación exitosa",
                "La actividad se actualizó correctamente."
            )
            self.accept()

        except sqlite3.IntegrityError:
            QMessageBox.warning(
                self,
                "Registro inválido",
                "La actividad no cumple las restricciones de la base de datos."
            )
        except (sqlite3.Error, ValueError) as error:
            QMessageBox.critical(
                self,
                "Error de base de datos",
                str(error)
            )


class Actividades(QWidget):

    def __init__(self):
        super().__init__()

        self.id_actividad_editando = None

        self.construir_interfaz()
        self.aplicar_predeterminados()
        self.cargar_actividades()

    # =====================================================
    # CONSTRUIR INTERFAZ
    # =====================================================

    def construir_interfaz(self):

        # CONTENEDOR PRINCIPAL

        contenedor = QVBoxLayout(self)
        contenedor.setContentsMargins(0, 0, 0, 0)
        contenedor.setSpacing(0)

        # ÁREA DE DESPLAZAMIENTO

        self.area_desplazamiento = QScrollArea()
        self.area_desplazamiento.setWidgetResizable(True)
        self.area_desplazamiento.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.area_desplazamiento.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.area_desplazamiento.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        contenido = QWidget()

        contenido.setMinimumWidth(0)

        contenido.setSizePolicy(
            QSizePolicy.Policy.Ignored,
            QSizePolicy.Policy.Preferred
        )

        principal = QVBoxLayout(contenido)
        principal.setContentsMargins(5, 5, 5, 5)
        principal.setSpacing(16)

        # =====================================================
        # ENCABEZADO
        # =====================================================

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

        # =====================================================
        # FORMULARIO
        # =====================================================

        formulario = QFrame()
        formulario.setObjectName("tarjeta")

        formulario.setMinimumWidth(0)

        layout_formulario = QVBoxLayout(formulario)
        layout_formulario.setContentsMargins(20, 20, 20, 20)
        layout_formulario.setSpacing(12)

        campos = QGridLayout()
        campos.setSpacing(12)

        campos.setColumnStretch(0, 1)
        campos.setColumnStretch(1, 1)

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
        self.campo_fecha.setMinimumDate(QDate(1900, 1, 1))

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

        # BOTONES DEL FORMULARIO

        botones = QHBoxLayout()

        self.boton_guardar = QPushButton("Guardar actividad")
        self.boton_guardar.setObjectName("accion_principal")

        self.boton_limpiar = QPushButton("Limpiar formulario")
        self.boton_limpiar.setObjectName("boton_secundario")

        self.boton_cancelar_edicion = QPushButton(
            "Cancelar edición"
        )
        self.boton_cancelar_edicion.setObjectName(
            "boton_secundario"
        )
        self.boton_cancelar_edicion.hide()

        botones.addWidget(self.boton_guardar)
        botones.addWidget(self.boton_limpiar)
        botones.addWidget(self.boton_cancelar_edicion)
        botones.addStretch()

        layout_formulario.addLayout(campos)
        layout_formulario.addLayout(botones)

        principal.addWidget(formulario)

        # =====================================================
        # TABLA DE ACTIVIDADES
        # =====================================================

        panel_lista = QFrame()
        panel_lista.setObjectName("tarjeta")
        panel_lista.setMinimumWidth(0)

        layout_lista = QVBoxLayout(panel_lista)
        layout_lista.setContentsMargins(20, 20, 20, 20)
        layout_lista.setSpacing(12)

        titulo_lista = QLabel("Actividades registradas")
        titulo_lista.setObjectName("titulo_panel")

        self.tabla_actividades = QTableWidget()
        self.tabla_actividades.setColumnCount(7)

        self.tabla_actividades.setHorizontalHeaderLabels([
            "Actividad",
            "Prioridad",
            "Urgente",
            "Importante",
            "Fecha límite",
            "Duración",
            "Estado",
        ])

        self.tabla_actividades.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.tabla_actividades.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.tabla_actividades.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.tabla_actividades.setAlternatingRowColors(True)
        self.tabla_actividades.setWordWrap(False)
        self.tabla_actividades.setMinimumHeight(220)
        self.tabla_actividades.setMinimumWidth(0)

        self.tabla_actividades.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        self.tabla_actividades.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        encabezado_tabla = (
            self.tabla_actividades.horizontalHeader()
        )

        encabezado_tabla.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch
        )

        anchos = {
            1: 85,
            2: 65,
            3: 85,
            4: 105,
            5: 110,
            6: 110,
        }

        for columna, ancho in anchos.items():

            encabezado_tabla.setSectionResizeMode(
                columna,
                QHeaderView.ResizeMode.Fixed
            )

            self.tabla_actividades.setColumnWidth(
                columna,
                ancho
            )

        self.tabla_actividades.verticalHeader().setVisible(
            False
        )

        # BOTONES DE GESTIÓN

        botones_lista = QHBoxLayout()

        self.boton_editar = QPushButton("Editar actividad")
        self.boton_editar.setObjectName("boton_secundario")
        self.boton_editar.setEnabled(False)

        self.boton_eliminar = QPushButton("Eliminar actividad")
        self.boton_eliminar.setObjectName("boton_secundario")
        self.boton_eliminar.setEnabled(False)

        botones_lista.addWidget(self.boton_editar)
        botones_lista.addWidget(self.boton_eliminar)
        botones_lista.addStretch()

        layout_lista.addWidget(titulo_lista)
        layout_lista.addWidget(self.tabla_actividades)
        layout_lista.addLayout(botones_lista)

        principal.addWidget(panel_lista)
        principal.addStretch()

        # INCORPORAR CONTENIDO AL ÁREA DESPLAZABLE

        self.area_desplazamiento.setWidget(contenido)
        contenedor.addWidget(self.area_desplazamiento)

        # =====================================================
        # CONEXIONES
        # =====================================================

        self.boton_guardar.clicked.connect(
            self.guardar_actividad
        )

        self.boton_limpiar.clicked.connect(
            self.limpiar_formulario
        )

        self.boton_cancelar_edicion.clicked.connect(
            self.limpiar_formulario
        )

        self.boton_editar.clicked.connect(
            self.editar_actividad
        )

        self.boton_eliminar.clicked.connect(
            self.eliminar_actividad_seleccionada
        )

        self.tabla_actividades.itemSelectionChanged.connect(
            self.actualizar_estado_botones
        )

    # =====================================================
    # CARGAR ACTIVIDADES
    # =====================================================

    def cargar_actividades(self):
        """Carga las actividades del perfil activo en la tabla."""

        actividades = obtener_actividades()

        self.tabla_actividades.setRowCount(0)

        for actividad in actividades:

            fila = self.tabla_actividades.rowCount()
            self.tabla_actividades.insertRow(fila)

            fecha = actividad["fecha_limite"] or "Sin fecha"

            duracion = (
                f'{actividad["duracion_minutos"]} min'
                if actividad["duracion_minutos"] is not None
                else "Sin especificar"
            )

            valores = [
                actividad["titulo"],
                actividad["prioridad"].capitalize(),
                "Sí" if actividad["es_urgente"] else "No",
                "Sí" if actividad["es_importante"] else "No",
                fecha,
                duracion,
                actividad["estado"].replace(
                    "_", " "
                ).capitalize(),
            ]

            for columna, valor in enumerate(valores):

                elemento = QTableWidgetItem(str(valor))

                if columna == 0:
                    elemento.setData(
                        Qt.ItemDataRole.UserRole,
                        actividad["id_actividad"]
                    )

                self.tabla_actividades.setItem(
                    fila,
                    columna,
                    elemento
                )

        self.actualizar_estado_botones()

    # =====================================================
    # SELECCIÓN DE ACTIVIDADES
    # =====================================================

    def actualizar_estado_botones(self):
        """Activa los botones cuando existe una fila seleccionada."""

        seleccion = (
            self.tabla_actividades
            .selectionModel()
            .selectedRows()
        )

        hay_seleccion = bool(seleccion)

        self.boton_editar.setEnabled(hay_seleccion)
        self.boton_eliminar.setEnabled(hay_seleccion)

    def obtener_id_seleccionado(self):

        fila = self.tabla_actividades.currentRow()

        if fila < 0:
            return None

        elemento = self.tabla_actividades.item(fila, 0)

        if elemento is None:
            return None

        return elemento.data(Qt.ItemDataRole.UserRole)

    # =====================================================
    # REGISTRAR O ACTUALIZAR ACTIVIDAD
    # =====================================================

    def guardar_actividad(self):
        """Registra una actividad o guarda los cambios de una edición."""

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

        datos = {
            "titulo": titulo,
            "descripcion": descripcion or None,
            "prioridad": prioridad,
            "es_urgente": es_urgente,
            "es_importante": es_importante,
            "fecha_limite": fecha_limite,
            "duracion_minutos": duracion or None,
            "estado": self.campo_estado.currentText(),
        }

        try:

            if self.id_actividad_editando is not None:

                actualizado = actualizar_actividad(
                    self.id_actividad_editando,
                    **datos
                )

                if not actualizado:
                    QMessageBox.warning(
                        self,
                        "Actividad no encontrada",
                        "No fue posible actualizar la actividad."
                    )
                    return

                mensaje = (
                    "La actividad se actualizó correctamente."
                )

            else:

                registrar_actividad(**datos)

                mensaje = (
                    "La actividad se registró correctamente."
                )

            QMessageBox.information(
                self,
                "Operación exitosa",
                mensaje
            )

            self.limpiar_formulario()
            self.cargar_actividades()

        except sqlite3.IntegrityError:

            QMessageBox.warning(
                self,
                "Registro inválido",
                "La actividad no cumple las restricciones "
                "de la base de datos."
            )

        except (sqlite3.Error, ValueError) as error:

            QMessageBox.critical(
                self,
                "Error de base de datos",
                str(error)
            )

    # =====================================================
    # EDITAR ACTIVIDAD
    # =====================================================

    def editar_actividad(self):
        """Abre el diálogo para editar la actividad seleccionada."""

        id_actividad = self.obtener_id_seleccionado()

        if id_actividad is None:
            return

        actividad = obtener_actividad(id_actividad)

        if actividad is None:
            QMessageBox.warning(
                self,
                "Actividad no encontrada",
                "La actividad seleccionada ya no existe."
            )
            self.cargar_actividades()
            return

        dialogo = DialogoEditarActividad(
            id_actividad,
            actividad,
            self
        )

        if dialogo.exec() == QDialog.DialogCode.Accepted:
            self.cargar_actividades()

    # =====================================================
    # ELIMINAR ACTIVIDAD
    # =====================================================

    def eliminar_actividad_seleccionada(self):
        """Elimina la actividad seleccionada previa confirmación."""

        id_actividad = self.obtener_id_seleccionado()

        if id_actividad is None:
            return

        fila = self.tabla_actividades.currentRow()
        titulo = self.tabla_actividades.item(fila, 0).text()

        respuesta = QMessageBox.question(
            self,
            "Confirmar eliminación",
            f'¿Estás seguro de eliminar la actividad "{titulo}"?',
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if respuesta != QMessageBox.StandardButton.Yes:
            return

        try:

            eliminada = eliminar_actividad(id_actividad)

            if eliminada:

                QMessageBox.information(
                    self,
                    "Operación exitosa",
                    "La actividad se eliminó correctamente."
                )

                if self.id_actividad_editando == id_actividad:
                    self.limpiar_formulario()

                self.cargar_actividades()

            else:

                QMessageBox.warning(
                    self,
                    "No se pudo eliminar",
                    "La actividad está vinculada a un análisis "
                    "o ya no existe. No se eliminó ningún registro."
                )

        except sqlite3.Error as error:

            QMessageBox.critical(
                self,
                "Error de base de datos",
                str(error)
            )

    # =====================================================
    # LIMPIAR FORMULARIO
    # =====================================================

    def limpiar_formulario(self):
        """Restablece el formulario y cancela cualquier edición."""

        self.id_actividad_editando = None

        self.campo_titulo.clear()
        self.campo_descripcion.clear()

        self.campo_urgente.setCurrentIndex(0)
        self.campo_importante.setCurrentIndex(0)
        self.campo_estado.setCurrentIndex(0)

        self.boton_guardar.setText("Guardar actividad")
        self.boton_cancelar_edicion.hide()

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

    # =====================================================
    # ACTUALIZACIÓN AL MOSTRAR LA PÁGINA
    # =====================================================

    def al_mostrar(self):
        """Actualiza la información del perfil y la tabla."""

        perfil = obtener_perfil_activo()

        if perfil is not None:
            self.etiqueta_perfil.setText(
                f"Registra y organiza las actividades del perfil "
                f"{perfil['nombre']}."
            )

        self.cargar_actividades()

        if (
            not self.campo_titulo.text().strip()
            and not self.campo_descripcion.toPlainText().strip()
            and self.id_actividad_editando is None
        ):
            self.aplicar_predeterminados()
