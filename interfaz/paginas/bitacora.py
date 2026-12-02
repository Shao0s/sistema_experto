
"""Bitácora del sistema experto: evaluaciones y recomendaciones."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QDialog,
    QProgressBar,
    QScrollArea,
    QMessageBox,
)

from base_datos.BD import (
    confirmar_eliminaciones,
    eliminar_analisis,
    obtener_analisis,
    obtener_hechos_analisis,
    obtener_recomendaciones_analisis,
)
from conocimiento.analisis import guardar_analisis
from conocimiento.areas import agrupar_recomendaciones
from conocimiento.preguntas import PREGUNTAS


def _fecha_legible(fecha):
    """Convierte una fecha SQLite en un texto legible."""

    if not fecha:
        return "Sin fecha"

    try:
        fecha_sola, hora = fecha.split(" ", 1)
        anio, mes, dia = fecha_sola.split("-")
        return f"{dia}/{mes}/{anio} · {hora[:5]}"
    except (ValueError, AttributeError):
        return fecha


def _vaciar_layout(layout):
    """Elimina todos los widgets de un layout."""

    while layout.count():
        elemento = layout.takeAt(0)
        widget = elemento.widget()

        if widget is not None:
            widget.hide()
            widget.setParent(None)
            widget.deleteLater()


# ============================================================================
# CUESTIONARIO DEL SISTEMA EXPERTO
# ============================================================================

class DialogoEvaluacion(QDialog):
    """Cuestionario guiado que ejecuta el motor de inferencia."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.indice = 0
        self.respuestas = {}
        self.id_analisis = None

        self.setObjectName("dialogo_editar")
        self.setWindowTitle("Nueva evaluación")
        self.setModal(True)
        self.setMinimumSize(640, 500)

        principal = QVBoxLayout(self)
        principal.setContentsMargins(30, 25, 30, 25)
        principal.setSpacing(16)

        encabezado = QHBoxLayout()

        informacion = QVBoxLayout()
        informacion.setSpacing(4)

        titulo = QLabel("Nueva evaluación")
        titulo.setObjectName("titulo_dialogo")

        subtitulo = QLabel(
            "Responde las preguntas para que el sistema experto "
            "genere recomendaciones personalizadas."
        )
        subtitulo.setObjectName("subtitulo_dialogo")
        subtitulo.setWordWrap(True)

        informacion.addWidget(titulo)
        informacion.addWidget(subtitulo)

        self.etiqueta_contador = QLabel("")
        self.etiqueta_contador.setObjectName("detalle_actividad")

        encabezado.addLayout(informacion, 1)
        encabezado.addWidget(
            self.etiqueta_contador,
            0,
            Qt.AlignmentFlag.AlignTop,
        )

        principal.addLayout(encabezado)

        self.barra = QProgressBar()
        self.barra.setObjectName("barra_progreso")
        self.barra.setRange(0, 100)
        self.barra.setTextVisible(False)
        self.barra.setFixedHeight(10)

        principal.addWidget(self.barra)

        tarjeta = QFrame()
        tarjeta.setObjectName("panel_pregunta")

        layout_tarjeta = QVBoxLayout(tarjeta)
        layout_tarjeta.setContentsMargins(24, 24, 24, 24)
        layout_tarjeta.setSpacing(12)

        self.etiqueta_pregunta = QLabel("")
        self.etiqueta_pregunta.setObjectName("pregunta_evaluacion")
        self.etiqueta_pregunta.setWordWrap(True)
        self.etiqueta_pregunta.setAlignment(
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignVCenter
        )

        self.etiqueta_respuesta = QLabel("")
        self.etiqueta_respuesta.setObjectName("detalle_actividad")

        layout_tarjeta.addWidget(self.etiqueta_pregunta, 1)
        layout_tarjeta.addWidget(self.etiqueta_respuesta)

        principal.addWidget(tarjeta, 1)

        respuestas = QHBoxLayout()
        respuestas.setSpacing(10)

        self.boton_si = QPushButton("Sí")
        self.boton_si.setObjectName("accion_principal")
        self.boton_si.setMinimumHeight(42)
        self.boton_si.clicked.connect(
            lambda: self._responder(True)
        )

        self.boton_no = QPushButton("No")
        self.boton_no.setObjectName("boton_secundario")
        self.boton_no.setMinimumHeight(42)
        self.boton_no.clicked.connect(
            lambda: self._responder(False)
        )

        self.boton_omitir = QPushButton("No lo sé")
        self.boton_omitir.setObjectName("boton_secundario")
        self.boton_omitir.setMinimumHeight(42)
        self.boton_omitir.clicked.connect(
            lambda: self._responder(None)
        )

        respuestas.addWidget(self.boton_si, 1)
        respuestas.addWidget(self.boton_no, 1)
        respuestas.addWidget(self.boton_omitir, 1)

        principal.addLayout(respuestas)

        pie = QHBoxLayout()
        pie.setSpacing(10)

        self.boton_atras = QPushButton("Anterior")
        self.boton_atras.setObjectName("boton_secundario")
        self.boton_atras.clicked.connect(self._atras)

        boton_cancelar = QPushButton("Cancelar")
        boton_cancelar.setObjectName("boton_cancelar_dialogo")
        boton_cancelar.clicked.connect(self.reject)

        pie.addWidget(self.boton_atras)
        pie.addStretch()
        pie.addWidget(boton_cancelar)

        principal.addLayout(pie)

        self._mostrar_pregunta()

    def _mostrar_pregunta(self):
        pregunta = PREGUNTAS[self.indice]

        self.etiqueta_contador.setText(
            f"Pregunta {self.indice + 1} de {len(PREGUNTAS)}"
        )
        self.etiqueta_pregunta.setText(pregunta["pregunta"])

        self.barra.setValue(
            round(((self.indice + 1) / len(PREGUNTAS)) * 100)
        )

        self.boton_atras.setEnabled(self.indice > 0)

        if pregunta["hecho"] in self.respuestas:
            valor = self.respuestas[pregunta["hecho"]]

            if valor is True:
                self.etiqueta_respuesta.setText(
                    "Respuesta actual: Sí"
                )
            elif valor is False:
                self.etiqueta_respuesta.setText(
                    "Respuesta actual: No"
                )
            else:
                self.etiqueta_respuesta.setText(
                    "Respuesta actual: No lo sé"
                )
        else:
            self.etiqueta_respuesta.setText(
                "Elige una opción para continuar."
            )

        self.boton_si.setFocus()

    def _responder(self, valor):
        pregunta = PREGUNTAS[self.indice]
        self.respuestas[pregunta["hecho"]] = valor

        if self.indice + 1 < len(PREGUNTAS):
            self.indice += 1
            self._mostrar_pregunta()
        else:
            self._finalizar()

    def _atras(self):
        if self.indice == 0:
            return

        self.indice -= 1
        self._mostrar_pregunta()

    def _finalizar(self):
        self.boton_si.setEnabled(False)
        self.boton_no.setEnabled(False)
        self.boton_omitir.setEnabled(False)
        self.boton_atras.setEnabled(False)

        try:
            resultado = guardar_analisis(self.respuestas)
        except Exception as error:
            QMessageBox.critical(
                self,
                "No se pudo guardar la evaluación",
                str(error),
            )
            self.boton_si.setEnabled(True)
            self.boton_no.setEnabled(True)
            self.boton_omitir.setEnabled(True)
            self.boton_atras.setEnabled(self.indice > 0)
            return

        self.id_analisis = resultado["id_analisis"]
        total = len(resultado["recomendaciones"])

        QMessageBox.information(
            self,
            "Evaluación completada",
            (
                "El análisis se guardó correctamente.\n\n"
                f"Reglas activadas: {len(resultado['reglas_activadas'])}\n"
                f"Recomendaciones generadas: {total}"
            ),
        )

        self.accept()


# ============================================================================
# PÁGINA DE BITÁCORA
# ============================================================================

class Bitacora(QWidget):

    def __init__(self):
        super().__init__()

        self.analisis = []
        self.id_seleccionado = None

        self.construir_interfaz()
        self.actualizar()

    def construir_interfaz(self):
        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        principal.setSpacing(18)

        encabezado = QHBoxLayout()

        informacion = QVBoxLayout()
        informacion.setSpacing(4)

        titulo = QLabel("Bitácora de evaluaciones")
        titulo.setObjectName("titulo")

        descripcion = QLabel(
            "Consulta el historial de análisis del sistema experto "
            "y las recomendaciones generadas."
        )
        descripcion.setObjectName("subtitulo")

        informacion.addWidget(titulo)
        informacion.addWidget(descripcion)

        self.boton_nueva = QPushButton("+ Nueva evaluación")
        self.boton_nueva.setObjectName("accion_principal")
        self.boton_nueva.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.boton_nueva.clicked.connect(self.nueva_evaluacion)

        encabezado.addLayout(informacion)
        encabezado.addStretch()
        encabezado.addWidget(self.boton_nueva)

        principal.addLayout(encabezado)

        contenido = QHBoxLayout()
        contenido.setSpacing(16)

        contenido.addWidget(self.crear_panel_historial(), 4)
        contenido.addWidget(self.crear_panel_detalle(), 7)

        principal.addLayout(contenido, 1)

    def crear_panel_historial(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        titulo = QLabel("Historial")
        titulo.setObjectName("titulo_panel")

        self.etiqueta_total = QLabel("0 evaluaciones")
        self.etiqueta_total.setObjectName("detalle_actividad")

        self.lista = QListWidget()
        self.lista.setObjectName("lista_analisis")
        self.lista.setSpacing(4)
        self.lista.currentItemChanged.connect(
            self._cambiar_seleccion
        )

        layout.addWidget(titulo)
        layout.addWidget(self.etiqueta_total)
        layout.addWidget(self.lista, 1)

        return panel

    def crear_panel_detalle(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        encabezado = QHBoxLayout()

        titulo = QLabel("Detalle del análisis")
        titulo.setObjectName("titulo_panel")

        self.boton_eliminar = QPushButton("Eliminar análisis")
        self.boton_eliminar.setObjectName("boton_peligro")
        self.boton_eliminar.setEnabled(False)
        self.boton_eliminar.clicked.connect(
            self.eliminar_seleccionado
        )

        encabezado.addWidget(titulo)
        encabezado.addStretch()
        encabezado.addWidget(self.boton_eliminar)

        layout.addLayout(encabezado)

        self.etiqueta_resumen = QLabel("")
        self.etiqueta_resumen.setObjectName("subtitulo")
        self.etiqueta_resumen.setWordWrap(True)

        layout.addWidget(self.etiqueta_resumen)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.contenido_detalle = QWidget()

        self.layout_detalle = QVBoxLayout(
            self.contenido_detalle
        )
        self.layout_detalle.setContentsMargins(0, 0, 6, 0)
        self.layout_detalle.setSpacing(10)

        scroll.setWidget(self.contenido_detalle)

        layout.addWidget(scroll, 1)

        return panel

    # ------------------------------------------------------------
    # DATOS
    # ------------------------------------------------------------

    def al_mostrar(self):
        self.actualizar()

    def actualizar(self, seleccionar=None):
        """Recarga el historial de análisis del perfil activo."""

        if seleccionar is None:
            seleccionar = self.id_seleccionado

        self.analisis = obtener_analisis()

        total = len(self.analisis)
        palabra = "evaluación" if total == 1 else "evaluaciones"
        self.etiqueta_total.setText(f"{total} {palabra}")

        self.lista.blockSignals(True)
        self.lista.clear()

        if not self.analisis:
            item = QListWidgetItem(
                "Aún no hay evaluaciones.\n"
                "Usa «Nueva evaluación» para comenzar."
            )
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            self.lista.addItem(item)

        for analisis in self.analisis:
            fecha = _fecha_legible(analisis["fecha_analisis"])
            cantidad = analisis["total_recomendaciones"]

            item = QListWidgetItem(
                f"{fecha}\n"
                f"{cantidad} recomendación(es)"
            )
            item.setData(
                Qt.ItemDataRole.UserRole,
                analisis["id_analisis"],
            )
            self.lista.addItem(item)

        indice = 0

        if seleccionar is not None:
            for posicion in range(self.lista.count()):
                item = self.lista.item(posicion)
                if (
                    item.data(Qt.ItemDataRole.UserRole)
                    == seleccionar
                ):
                    indice = posicion
                    break

        self.lista.blockSignals(False)

        if self.analisis:
            self.lista.setCurrentRow(indice)
            self.mostrar_detalle(
                self.lista.currentItem().data(
                    Qt.ItemDataRole.UserRole
                )
            )
        else:
            self.id_seleccionado = None
            self.boton_eliminar.setEnabled(False)
            self.etiqueta_resumen.setText(
                "El historial está vacío."
            )
            self._mostrar_mensaje_detalle(
                "Realiza tu primera evaluación para ver aquí "
                "las recomendaciones del sistema experto."
            )

    def _cambiar_seleccion(self, actual, _anterior):
        if actual is None:
            return

        id_analisis = actual.data(Qt.ItemDataRole.UserRole)

        if id_analisis is None:
            return

        self.mostrar_detalle(id_analisis)

    def _buscar_analisis(self, id_analisis):
        return next(
            (
                analisis
                for analisis in self.analisis
                if analisis["id_analisis"] == id_analisis
            ),
            None,
        )

    def _mostrar_mensaje_detalle(self, mensaje):
        _vaciar_layout(self.layout_detalle)

        etiqueta = QLabel(mensaje)
        etiqueta.setObjectName("subtitulo")
        etiqueta.setWordWrap(True)
        etiqueta.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layout_detalle.addStretch()
        self.layout_detalle.addWidget(etiqueta)
        self.layout_detalle.addStretch()

    def mostrar_detalle(self, id_analisis):
        """Muestra las recomendaciones de un análisis."""

        analisis = self._buscar_analisis(id_analisis)

        if analisis is None:
            return

        self.id_seleccionado = id_analisis
        self.boton_eliminar.setEnabled(True)

        recomendaciones = obtener_recomendaciones_analisis(
            id_analisis
        )
        hechos = obtener_hechos_analisis(id_analisis)

        reglas = [recomendacion["id_regla"] for recomendacion in recomendaciones]
        inferidos = [
            hecho for hecho in hechos
            if hecho["origen"] == "inferido"
        ]

        self.etiqueta_resumen.setText(
            f"Evaluación del {_fecha_legible(analisis['fecha_analisis'])} · "
            f"{len(recomendaciones)} recomendación(es) · "
            f"{len(inferidos)} conclusión(es) inferida(s)"
        )

        _vaciar_layout(self.layout_detalle)

        if reglas:
            etiqueta_reglas = QLabel(
                "Reglas activadas: " + ", ".join(reglas)
            )
            etiqueta_reglas.setObjectName("detalle_actividad")
            etiqueta_reglas.setWordWrap(True)
            self.layout_detalle.addWidget(etiqueta_reglas)

        if not recomendaciones:
            self._mostrar_mensaje_detalle(
                "Esta evaluación no activó ninguna regla. "
                "Prueba responder más preguntas la próxima vez."
            )
            return

        normalizadas = [
            {
                "regla": recomendacion["id_regla"],
                "nombre": recomendacion["nombre_regla"],
                "texto": recomendacion["texto_recomendacion"],
            }
            for recomendacion in recomendaciones
        ]

        for area, items in agrupar_recomendaciones(normalizadas):
            titulo_area = QLabel(area)
            titulo_area.setObjectName("titulo_area")
            self.layout_detalle.addWidget(titulo_area)

            for recomendacion in items:
                self.layout_detalle.addWidget(
                    self._crear_tarjeta_recomendacion(
                        recomendacion
                    )
                )

        self.layout_detalle.addStretch()

    def _crear_tarjeta_recomendacion(self, recomendacion):
        tarjeta = QFrame()
        tarjeta.setObjectName("fila_recomendacion")

        layout = QHBoxLayout(tarjeta)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(12)

        insignia = QLabel(recomendacion["regla"])
        insignia.setObjectName("insignia_regla")
        insignia.setAlignment(Qt.AlignmentFlag.AlignCenter)

        textos = QVBoxLayout()
        textos.setSpacing(4)

        nombre = QLabel(recomendacion["nombre"])
        nombre.setObjectName("nombre_recomendacion")
        nombre.setWordWrap(True)

        descripcion = QLabel(recomendacion["texto"])
        descripcion.setObjectName("texto_recomendacion_item")
        descripcion.setWordWrap(True)

        textos.addWidget(nombre)
        textos.addWidget(descripcion)

        layout.addWidget(
            insignia,
            0,
            Qt.AlignmentFlag.AlignTop,
        )
        layout.addLayout(textos, 1)

        return tarjeta

    # ------------------------------------------------------------
    # ACCIONES
    # ------------------------------------------------------------

    def nueva_evaluacion(self):
        dialogo = DialogoEvaluacion(self)

        if dialogo.exec() == QDialog.DialogCode.Accepted:
            self.actualizar(dialogo.id_analisis)

    def eliminar_seleccionado(self):
        if self.id_seleccionado is None:
            return

        if confirmar_eliminaciones():
            respuesta = QMessageBox.question(
                self,
                "Eliminar análisis",
                "¿Eliminar esta evaluación y sus recomendaciones?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )

            if respuesta != QMessageBox.StandardButton.Yes:
                return

        if eliminar_analisis(self.id_seleccionado):
            self.id_seleccionado = None
            self.actualizar()
        else:
            QMessageBox.warning(
                self,
                "No se pudo eliminar",
                "El análisis ya no existe.",
            )
