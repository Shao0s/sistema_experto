import sqlite3

from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QProgressBar,
    QDialog,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QDateEdit,
    QSpinBox,
    QFormLayout,
    QDialogButtonBox,
    QMessageBox
)

from PyQt6.QtCore import Qt, QDate

from base_datos.BD import (
    obtener_actividades,
    actualizar_actividad,
    eliminar_actividad
)


class FilaActividad(QFrame):

    def __init__(self, actividad, callback):
        super().__init__()

        self.id_actividad = actividad["id_actividad"]
        self.callback = callback

        self.setObjectName("fila_actividad")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 9, 10, 9)
        layout.setSpacing(10)

        indicador = QLabel("●")
        indicador.setObjectName("indicador_actividad")

        informacion = QVBoxLayout()
        informacion.setSpacing(4)

        titulo = QLabel(actividad["titulo"])
        titulo.setObjectName("nombre_actividad")
        titulo.setWordWrap(True)

        fecha = actividad["fecha_limite"] or "Sin fecha límite"

        detalle = QLabel(fecha)
        detalle.setObjectName("detalle_actividad")

        informacion.addWidget(titulo)
        informacion.addWidget(detalle)

        prioridad = QLabel(
            actividad["prioridad"].capitalize()
        )
        prioridad.setObjectName("prioridad_actividad")

        estados = {
            "pendiente": "Pendiente",
            "en_proceso": "En proceso",
            "completada": "Completada",
            "cancelada": "Cancelada"
        }

        estado_original = actividad["estado"]

        estado = QLabel(
            estados.get(
                estado_original,
                estado_original.capitalize()
            )
        )
        estado.setObjectName("estado_actividad")

        duracion = actividad["duracion_minutos"]

        texto_duracion = (
            "—" if duracion is None
            else f"{duracion} min"
        )

        tiempo = QLabel(texto_duracion)
        tiempo.setObjectName("detalle_actividad")

        layout.addWidget(indicador)
        layout.addLayout(informacion, 1)
        layout.addWidget(prioridad)
        layout.addWidget(estado)
        layout.addWidget(tiempo)

        # Permite que el clic llegue a la fila.
        for etiqueta in (
            indicador,
            titulo,
            detalle,
            prioridad,
            estado,
            tiempo
        ):
            etiqueta.setAttribute(
                Qt.WidgetAttribute.WA_TransparentForMouseEvents
            )

    def mousePressEvent(self, evento):
        if evento.button() == Qt.MouseButton.LeftButton:
            self.callback(self.id_actividad, self)

        super().mousePressEvent(evento)


class Dashboard(QWidget):

    def __init__(self):
        super().__init__()

        self.indicadores = {}

        self.etiqueta_recomendacion = None
        self.etiqueta_estado_recomendacion = None

        self.lista_actividades = None

        self.etiqueta_progreso = None
        self.barra_progreso = None
        self.etiqueta_resumen_progreso = None

        self.id_actividad_seleccionada = None
        self.fila_seleccionada = None
        self.boton_editar = None
        self.boton_eliminar = None

        self.construir_interfaz()
        self.actualizar_dashboard()

    # =====================================================
    # CONSTRUCCIÓN GENERAL
    # =====================================================

    def construir_interfaz(self):

        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        principal.setSpacing(18)

        # ENCABEZADO
        encabezado = QHBoxLayout()

        informacion = QVBoxLayout()
        informacion.setSpacing(4)

        titulo = QLabel("Hola, organicemos tu día.")
        titulo.setObjectName("titulo")

        fecha = QLabel(
            QDate.currentDate().toString("dddd, dd/MM/yyyy")
        )
        fecha.setObjectName("subtitulo")

        informacion.addWidget(titulo)
        informacion.addWidget(fecha)

        encabezado.addLayout(informacion)
        encabezado.addStretch()

        self.boton_agregar = QPushButton("+ Agregar tarea")
        self.boton_agregar.setObjectName("accion_principal")
        self.boton_agregar.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        encabezado.addWidget(self.boton_agregar)

        principal.addLayout(encabezado)

        # INDICADORES
        principal.addLayout(self.crear_indicadores())

        # RECOMENDACIÓN
        principal.addWidget(self.crear_panel_recomendacion())

        # CONTENIDO INFERIOR
        contenido = QHBoxLayout()
        contenido.setSpacing(16)

        contenido.addWidget(
            self.crear_panel_actividades(),
            7
        )

        contenido.addWidget(
            self.crear_panel_progreso(),
            3
        )

        principal.addLayout(contenido, 1)

    # =====================================================
    # INDICADORES
    # =====================================================

    def crear_indicadores(self):

        grid = QGridLayout()
        grid.setSpacing(14)

        datos = [
            (
                "Pendientes",
                "0",
                "Por realizar",
                "pendientes"
            ),
            (
                "Completadas",
                "0",
                "Finalizadas",
                "completadas"
            ),
            (
                "Por vencer",
                "0",
                "Próximas a su fecha límite",
                "vencer"
            )
        ]

        for columna, dato in enumerate(datos):

            nombre, valor, descripcion, identificador = dato

            tarjeta = QFrame()
            tarjeta.setObjectName("tarjeta_dashboard")

            layout = QVBoxLayout(tarjeta)
            layout.setContentsMargins(16, 13, 16, 13)
            layout.setSpacing(5)

            etiqueta_nombre = QLabel(nombre)
            etiqueta_nombre.setObjectName("titulo_tarjeta")

            etiqueta_valor = QLabel(valor)
            etiqueta_valor.setObjectName("valor_tarjeta")

            etiqueta_descripcion = QLabel(descripcion)
            etiqueta_descripcion.setObjectName(
                "descripcion_tarjeta"
            )

            self.indicadores[identificador] = etiqueta_valor

            layout.addWidget(etiqueta_nombre)
            layout.addWidget(etiqueta_valor)
            layout.addWidget(etiqueta_descripcion)

            grid.addWidget(tarjeta, 0, columna)

        return grid

    # =====================================================
    # RECOMENDACIÓN DEL SISTEMA EXPERTO
    # =====================================================

    def crear_panel_recomendacion(self):

        panel = QFrame()
        panel.setObjectName("panel_recomendacion")

        layout = QHBoxLayout(panel)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(14)

        icono = QLabel("!")
        icono.setObjectName("icono_recomendacion")
        icono.setAlignment(Qt.AlignmentFlag.AlignCenter)

        informacion = QVBoxLayout()
        informacion.setSpacing(5)

        titulo = QLabel("Sistema experto")
        titulo.setObjectName("titulo_recomendacion")

        self.etiqueta_recomendacion = QLabel(
            "Las recomendaciones aparecerán aquí después "
            "de realizar un análisis de productividad."
        )
        self.etiqueta_recomendacion.setObjectName(
            "texto_recomendacion"
        )
        self.etiqueta_recomendacion.setWordWrap(True)

        self.etiqueta_estado_recomendacion = QLabel(
            "Esperando evaluación"
        )
        self.etiqueta_estado_recomendacion.setObjectName(
            "estado_recomendacion"
        )

        informacion.addWidget(titulo)
        informacion.addWidget(self.etiqueta_recomendacion)
        informacion.addWidget(self.etiqueta_estado_recomendacion)

        layout.addWidget(icono)
        layout.addLayout(informacion, 1)

        return panel

    # =====================================================
    # ACTIVIDADES
    # =====================================================

    def crear_panel_actividades(self):
        panel = QFrame()
        panel.setObjectName("panel_actividades")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        titulo = QLabel("Tus próximas actividades")
        titulo.setObjectName("titulo_panel")

        layout.addWidget(titulo)

        self.lista_actividades = QVBoxLayout()
        self.lista_actividades.setSpacing(8)

        layout.addLayout(self.lista_actividades)

        # Empuja los botones hacia la parte inferior.
        layout.addStretch()

        # BOTONES GENERALES
        acciones = QHBoxLayout()
        acciones.setSpacing(8)

        self.boton_editar = QPushButton("Editar seleccionada")
        self.boton_editar.setObjectName("boton_editar_seleccionada")
        self.boton_editar.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.boton_editar.setEnabled(False)

        self.boton_eliminar = QPushButton("Eliminar seleccionada")
        self.boton_eliminar.setObjectName(
            "boton_eliminar_seleccionada"
        )
        self.boton_eliminar.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.boton_eliminar.setEnabled(False)

        self.boton_editar.clicked.connect(
            self.editar_actividad_seleccionada
        )

        self.boton_eliminar.clicked.connect(
            self.eliminar_actividad_seleccionada
        )

        acciones.addWidget(self.boton_editar)
        acciones.addWidget(self.boton_eliminar)
        acciones.addStretch()

        layout.addLayout(acciones)

        return panel

    def seleccionar_actividad(self, id_actividad, fila):

        # Quitar selección anterior.
        if self.fila_seleccionada is not None:
            self.fila_seleccionada.setStyleSheet("")

        self.id_actividad_seleccionada = id_actividad
        self.fila_seleccionada = fila

        # Resaltar fila seleccionada.
        fila.setStyleSheet("""
            QFrame#fila_actividad {
                border: 2px solid #0D9488;
                background-color: #F0FDFA;
            }
        """)

        self.boton_editar.setEnabled(True)
        self.boton_eliminar.setEnabled(True)

    # =====================================================
    # EDICIÓN DE ACTIVIDADES
    # =====================================================

    def editar_actividad_seleccionada(self):

        if self.id_actividad_seleccionada is None:
            return

        try:
            actividades = obtener_actividades()

            actividad = next(
                (
                    registro
                    for registro in actividades
                    if registro["id_actividad"]
                    == self.id_actividad_seleccionada
                ),
                None
            )

            if actividad is None:
                QMessageBox.warning(
                    self,
                    "Actividad no encontrada",
                    "La actividad seleccionada ya no existe."
                )
                self.actualizar_dashboard()
                return

            # =====================================================
            # VENTANA DE EDICIÓN
            # =====================================================

            dialogo = QDialog(self)
            dialogo.setObjectName("dialogo_editar")
            dialogo.setWindowTitle("Editar actividad")
            dialogo.setMinimumWidth(480)
            dialogo.setModal(True)

            contenedor = QVBoxLayout(dialogo)
            contenedor.setContentsMargins(28, 25, 28, 25)
            contenedor.setSpacing(16)

            # =====================================================
            # ENCABEZADO
            # =====================================================

            titulo_dialogo = QLabel("Editar actividad")
            titulo_dialogo.setObjectName("titulo_dialogo")

            subtitulo_dialogo = QLabel(
                "Modifica la información de tu actividad."
            )
            subtitulo_dialogo.setObjectName("subtitulo_dialogo")

            contenedor.addWidget(titulo_dialogo)
            contenedor.addWidget(subtitulo_dialogo)

            # =====================================================
            # FORMULARIO
            # =====================================================

            formulario = QFormLayout()
            formulario.setHorizontalSpacing(18)
            formulario.setVerticalSpacing(13)
            formulario.setLabelAlignment(
                Qt.AlignmentFlag.AlignLeft
            )

            # TÍTULO
            campo_titulo = QLineEdit(actividad["titulo"])
            campo_titulo.setMinimumHeight(38)

            # DESCRIPCIÓN
            campo_descripcion = QTextEdit()
            campo_descripcion.setPlainText(
                actividad["descripcion"] or ""
            )
            campo_descripcion.setFixedHeight(85)

            # PRIORIDAD
            campo_prioridad = QComboBox()
            campo_prioridad.addItems([
                "Baja",
                "Media",
                "Alta"
            ])

            indice_prioridad = campo_prioridad.findText(
                actividad["prioridad"].capitalize()
            )

            if indice_prioridad >= 0:
                campo_prioridad.setCurrentIndex(indice_prioridad)

            # FECHA LÍMITE
            campo_fecha = QDateEdit()
            campo_fecha.setCalendarPopup(True)
            campo_fecha.setDisplayFormat("dd/MM/yyyy")
            campo_fecha.setMinimumHeight(38)

            fecha_actual = QDate.currentDate()

            if actividad["fecha_limite"]:
                fecha_actual = QDate.fromString(
                    actividad["fecha_limite"],
                    "yyyy-MM-dd"
                )

                if not fecha_actual.isValid():
                    fecha_actual = QDate.currentDate()

            campo_fecha.setDate(fecha_actual)

            # DURACIÓN
            campo_duracion = QSpinBox()
            campo_duracion.setRange(0, 1440)
            campo_duracion.setSuffix(" min")
            campo_duracion.setValue(
                actividad["duracion_minutos"] or 0
            )
            campo_duracion.setMinimumHeight(38)

            # ESTADO
            campo_estado = QComboBox()
            campo_estado.addItem("Pendiente", "pendiente")
            campo_estado.addItem("En proceso", "en_proceso")
            campo_estado.addItem("Completada", "completada")
            campo_estado.addItem("Cancelada", "cancelada")

            indice_estado = campo_estado.findData(
                actividad["estado"]
            )

            if indice_estado >= 0:
                campo_estado.setCurrentIndex(indice_estado)

            # AGREGAR CAMPOS
            campos = [
                ("Título:", campo_titulo),
                ("Descripción:", campo_descripcion),
                ("Prioridad:", campo_prioridad),
                ("Fecha límite:", campo_fecha),
                ("Duración:", campo_duracion),
                ("Estado:", campo_estado)
            ]

            for texto, campo in campos:
                etiqueta = QLabel(texto)
                etiqueta.setObjectName("etiqueta_formulario")
                formulario.addRow(etiqueta, campo)

            contenedor.addLayout(formulario)

            # =====================================================
            # BOTONES
            # =====================================================

            acciones = QHBoxLayout()
            acciones.addStretch()
            acciones.setSpacing(10)

            boton_cancelar = QPushButton("Cancelar")
            boton_cancelar.setObjectName(
                "boton_cancelar_dialogo"
            )

            boton_guardar = QPushButton("Guardar cambios")
            boton_guardar.setObjectName(
                "boton_guardar_dialogo"
            )

            boton_cancelar.clicked.connect(dialogo.reject)
            boton_guardar.clicked.connect(dialogo.accept)

            acciones.addWidget(boton_cancelar)
            acciones.addWidget(boton_guardar)

            contenedor.addLayout(acciones)

            # =====================================================
            # MOSTRAR VENTANA
            # =====================================================

            if dialogo.exec() != QDialog.DialogCode.Accepted:
                return

            # =====================================================
            # VALIDAR INFORMACIÓN
            # =====================================================

            titulo = campo_titulo.text().strip()

            if not titulo:
                QMessageBox.warning(
                    self,
                    "Dato obligatorio",
                    "El título de la actividad no puede estar vacío."
                )
                return

            # =====================================================
            # ACTUALIZAR BASE DE DATOS
            # =====================================================

            actualizado = actualizar_actividad(
                self.id_actividad_seleccionada,
                titulo=titulo,
                prioridad=campo_prioridad.currentText().strip().lower(),
                descripcion=(
                    campo_descripcion.toPlainText().strip() or None
                ),
                fecha_limite=campo_fecha.date().toString(
                    "yyyy-MM-dd"
                ),
                duracion_minutos=(
                    campo_duracion.value() or None
                ),
                estado=campo_estado.currentData()
            )

            if not actualizado:
                QMessageBox.warning(
                    self,
                    "Actualización",
                    "No se pudo actualizar la actividad."
                )
                return

            QMessageBox.information(
                self,
                "Operación exitosa",
                "La actividad se actualizó correctamente."
            )

            self.actualizar_dashboard()

        except (sqlite3.Error, ValueError) as error:
            QMessageBox.critical(
                self,
                "Error de base de datos",
                str(error)
            )

    # =====================================================
    # ELIMINACIÓN DE ACTIVIDADES
    # =====================================================

    def eliminar_actividad_seleccionada(self):

        if self.id_actividad_seleccionada is None:
            return

        respuesta = QMessageBox.question(
            self,
            "Confirmar eliminación",
            "¿Estás seguro de que deseas eliminar "
            "la actividad seleccionada?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if respuesta != QMessageBox.StandardButton.Yes:
            return

        try:
            eliminada = eliminar_actividad(
                self.id_actividad_seleccionada
            )

            if not eliminada:
                QMessageBox.warning(
                    self,
                    "Eliminación",
                    "No se pudo eliminar la actividad."
                )
                return

            QMessageBox.information(
                self,
                "Operación exitosa",
                "La actividad se eliminó correctamente."
            )

            self.actualizar_dashboard()

        except sqlite3.Error as error:
            QMessageBox.critical(
                self,
                "Error de base de datos",
                str(error)
            )

    # =====================================================
    # PROGRESO
    # =====================================================

    def crear_panel_progreso(self):

        panel = QFrame()
        panel.setObjectName("tarjeta_dashboard")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        titulo = QLabel("Tu progreso")
        titulo.setObjectName("titulo_panel")

        descripcion = QLabel(
            "Avance de tus actividades registradas."
        )
        descripcion.setObjectName("subtitulo")

        self.barra_progreso = QProgressBar()
        self.barra_progreso.setObjectName("barra_progreso")
        self.barra_progreso.setRange(0, 100)
        self.barra_progreso.setValue(0)
        self.barra_progreso.setTextVisible(False)
        self.barra_progreso.setFixedHeight(12)

        self.etiqueta_progreso = QLabel("0% completado")
        self.etiqueta_progreso.setObjectName("texto_progreso")

        self.etiqueta_resumen_progreso = QLabel(
            "0 de 0 actividades completadas"
        )
        self.etiqueta_resumen_progreso.setObjectName(
            "detalle_actividad"
        )
        self.etiqueta_resumen_progreso.setWordWrap(True)

        layout.addWidget(titulo)
        layout.addWidget(descripcion)
        layout.addSpacing(8)
        layout.addWidget(self.barra_progreso)
        layout.addWidget(self.etiqueta_progreso)
        layout.addWidget(self.etiqueta_resumen_progreso)
        layout.addStretch()

        return panel

    # =====================================================
    # CONSULTA DE DATOS
    # =====================================================

    def cargar_datos(self):

        actividades = obtener_actividades()

        pendientes = sum(
            actividad["estado"] == "pendiente"
            for actividad in actividades
        )

        completadas = sum(
            actividad["estado"] == "completada"
            for actividad in actividades
        )

        hoy = QDate.currentDate().toString("yyyy-MM-dd")

        limite = QDate.currentDate().addDays(3).toString(
            "yyyy-MM-dd"
        )

        por_vencer = sum(
            actividad["fecha_limite"] is not None
            and hoy <= actividad["fecha_limite"] <= limite
            and actividad["estado"] not in (
                "completada",
                "cancelada"
            )
            for actividad in actividades
        )

        activas = [
            actividad for actividad in actividades
            if actividad["estado"] not in (
                "completada",
                "cancelada"
            )
        ]

        return (
            actividades,
            pendientes,
            completadas,
            por_vencer,
            activas
        )

    # =====================================================
    # ACTUALIZACIÓN DEL DASHBOARD
    # =====================================================

    def actualizar_dashboard(self):

        (
            actividades,
            pendientes,
            completadas,
            por_vencer,
            activas
        ) = self.cargar_datos()

        # RESTABLECER SELECCIÓN
        self.id_actividad_seleccionada = None
        self.fila_seleccionada = None

        self.boton_editar.setEnabled(False)
        self.boton_eliminar.setEnabled(False)

        # INDICADORES
        self.indicadores["pendientes"].setText(
            str(pendientes)
        )

        self.indicadores["completadas"].setText(
            str(completadas)
        )

        self.indicadores["vencer"].setText(
            str(por_vencer)
        )

        # LIMPIAR LISTA
        while self.lista_actividades.count():

            elemento = self.lista_actividades.takeAt(0)
            widget = elemento.widget()

            if widget is not None:
                widget.deleteLater()

        activas.sort(
            key=lambda actividad: (
                actividad["fecha_limite"] is None,
                actividad["fecha_limite"] or ""
            )
        )

        # CARGAR ACTIVIDADES
        if not activas:

            mensaje = QLabel(
                "No tienes actividades pendientes. "
                "¡Buen trabajo!"
            )
            mensaje.setObjectName("subtitulo")
            mensaje.setWordWrap(True)

            self.lista_actividades.addWidget(mensaje)

        else:

            for actividad in activas[:5]:

                fila = FilaActividad(
                    actividad,
                    self.seleccionar_actividad
                )

                self.lista_actividades.addWidget(fila)

        # PROGRESO
        total = pendientes + completadas + sum(
            actividad["estado"] == "en_proceso"
            for actividad in actividades
        )

        porcentaje = (
            round((completadas / total) * 100)
            if total > 0 else 0
        )

        self.barra_progreso.setValue(porcentaje)

        self.etiqueta_progreso.setText(
            f"{porcentaje}% completado"
        )

        self.etiqueta_resumen_progreso.setText(
            f"{completadas} de {total} actividades completadas"
        )
