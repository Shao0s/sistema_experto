"""Página de evaluación del sistema experto de productividad."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
    QPushButton,
    QDialog,
    QProgressBar,
    QScrollArea,
    QMessageBox,
)

from conocimiento.preguntas import PREGUNTAS
from conocimiento.areas import agrupar_recomendaciones
from motor_inferencia.reglas import REGLAS
from servicios.analisis import guardar_analisis
from interfaz.paginas.bitacora import Bitacora


# ============================================================================
# PREGUNTAS COMPLEMENTARIAS
# ============================================================================

# Se utilizan cuando el usuario responde "No lo sé".
# Buscan ayudarle a recordar situaciones concretas sin asignar
# automáticamente una respuesta afirmativa o negativa.

PREGUNTAS_COMPLEMENTARIAS = {
    "tiene_multiples_tareas":
        "Piensa en los últimos días: ¿has tenido que atender varias "
        "actividades pendientes al mismo tiempo?",

    "existen_tareas_urgentes_e_importantes":
        "¿Has tenido alguna actividad que necesitabas atender pronto "
        "y que además era importante para ti?",

    "tiene_dificultades_priorizacion":
        "Cuando tienes varias actividades pendientes, ¿te cuesta "
        "decidir cuál debes realizar primero?",

    "planifica_actividades_diarias":
        "Antes de comenzar tu jornada, ¿sueles establecer qué "
        "actividades vas a realizar?",

    "divide_tareas_grandes":
        "Cuando una actividad es extensa, ¿acostumbras separarla "
        "en pasos más pequeños?",

    "tiene_objetivos_definidos":
        "Cuando comienzas una actividad, ¿tienes claro qué resultado "
        "quieres conseguir?",

    "desconoce_uso_tiempo":
        "¿Puedes identificar aproximadamente cuánto tiempo dedicas "
        "a tus actividades durante el día?",

    "estima_incorrectamente_duracion":
        "¿Te sucede que una actividad termina tomando más o menos "
        "tiempo del que habías calculado?",

    "posponer_actividades_afecta_cumplimiento":
        "¿Has tenido que retrasar o dejar pendientes actividades "
        "por haberlas pospuesto?",

    "sufre_interrupciones_frecuentes":
        "Mientras trabajas o estudias, ¿otras personas, notificaciones "
        "o situaciones interrumpen frecuentemente lo que haces?",

    "se_distrae_facilmente":
        "¿Te sucede que pierdes la atención y comienzas a hacer "
        "algo diferente de la actividad que realizabas?",

    "tiene_dificultades_concentracion":
        "¿Te cuesta mantener la atención en una misma actividad "
        "durante un periodo de tiempo?",

    "experimenta_fatiga_mental":
        "¿Terminas algunas jornadas sintiendo cansancio mental "
        "que dificulta continuar con tus actividades?",

    "trabaja_sin_pausas_suficientes":
        "¿Pasas varias horas realizando actividades sin detenerte "
        "a descansar?",

    "disminuye_rendimiento_jornada":
        "¿Notas que conforme avanza el día te cuesta más realizar "
        "tus actividades?",

    "revisa_cumplimiento_actividades":
        "Al terminar tu jornada, ¿compruebas cuáles actividades "
        "lograste completar y cuáles quedaron pendientes?",

    "incumple_planificacion_frecuentemente":
        "¿Te sucede repetidamente que no completas las actividades "
        "que habías planeado?",

    "ajusta_planificacion_ante_imprevistos":
        "Cuando aparece una actividad inesperada, ¿modificas "
        "el orden o los horarios de tu planificación?",
}


# ============================================================================
# UTILIDADES
# ============================================================================

ETIQUETAS_HECHOS = {
    "requiere_priorizacion": "Necesita mejorar la priorización",
    "requiere_matriz_eisenhower": "Puede utilizar la matriz de Eisenhower",
    "requiere_planificacion": "Necesita mejorar su planificación",
    "requiere_division_tareas": "Necesita dividir tareas grandes",
    "requiere_definicion_objetivos": "Necesita definir objetivos",
    "requiere_registro_tiempo": "Necesita registrar el uso del tiempo",
    "requiere_mejor_estimacion": "Necesita mejorar la estimación de duración",
    "requiere_control_procrastinacion": "Necesita controlar la postergación",
    "requiere_control_distracciones": "Necesita controlar las interrupciones",
    "requiere_tecnicas_concentracion": "Necesita mejorar la concentración",
    "requiere_descansos": "Necesita incorporar descansos",
    "requiere_tecnica_pomodoro": "Puede aplicar la técnica Pomodoro",
    "requiere_evaluacion_diaria": "Necesita revisar sus actividades diariamente",
    "requiere_ajuste_planificacion": "Necesita ajustar su planificación",
}


def etiqueta_hecho(nombre):
    """Obtiene un nombre comprensible para un identificador de hecho."""

    if nombre in ETIQUETAS_HECHOS:
        return ETIQUETAS_HECHOS[nombre]

    for pregunta in PREGUNTAS:
        if pregunta["hecho"] == nombre:
            return pregunta["pregunta"]

    return nombre.replace("_", " ").capitalize()


def vaciar_layout(layout):
    """Elimina los widgets existentes de un layout."""

    while layout.count():
        elemento = layout.takeAt(0)
        widget = elemento.widget()

        if widget is not None:
            widget.hide()
            widget.setParent(None)
            widget.deleteLater()


def crear_tarjeta(titulo, descripcion=None):
    """Construye una tarjeta visual reutilizable."""

    tarjeta = QFrame()
    tarjeta.setObjectName("tarjeta")

    layout = QVBoxLayout(tarjeta)
    layout.setContentsMargins(18, 16, 18, 16)
    layout.setSpacing(8)

    etiqueta_titulo = QLabel(titulo)
    etiqueta_titulo.setObjectName("titulo_panel")
    etiqueta_titulo.setWordWrap(True)

    layout.addWidget(etiqueta_titulo)

    if descripcion:
        etiqueta_descripcion = QLabel(descripcion)
        etiqueta_descripcion.setObjectName("subtitulo")
        etiqueta_descripcion.setWordWrap(True)
        layout.addWidget(etiqueta_descripcion)

    return tarjeta, layout


# ============================================================================
# DIÁLOGO DEL CUESTIONARIO
# ============================================================================

class DialogoEvaluacion(QDialog):
    """Cuestionario que recopila hechos y ejecuta el sistema experto."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.indice = 0
        self.respuestas = {}
        self.id_analisis = None

        self.pasos = [
            {
                "tipo": "principal",
                "hecho": pregunta["hecho"],
                "pregunta": pregunta["pregunta"],
            }
            for pregunta in PREGUNTAS
        ]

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

        titulo = QLabel("Evaluación de productividad")
        titulo.setObjectName("titulo_dialogo")

        subtitulo = QLabel(
            "Responde las preguntas para identificar hábitos "
            "y posibles dificultades de productividad."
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

        self.etiqueta_tipo = QLabel("")
        self.etiqueta_tipo.setObjectName("detalle_actividad")

        self.etiqueta_pregunta = QLabel("")
        self.etiqueta_pregunta.setObjectName("pregunta_evaluacion")
        self.etiqueta_pregunta.setWordWrap(True)
        self.etiqueta_pregunta.setAlignment(
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignVCenter
        )

        self.etiqueta_respuesta = QLabel("")
        self.etiqueta_respuesta.setObjectName("detalle_actividad")

        layout_tarjeta.addWidget(self.etiqueta_tipo)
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

        self.boton_desconocido = QPushButton("No lo sé")
        self.boton_desconocido.setObjectName("boton_secundario")
        self.boton_desconocido.setMinimumHeight(42)
        self.boton_desconocido.clicked.connect(
            lambda: self._responder(None)
        )

        respuestas.addWidget(self.boton_si, 1)
        respuestas.addWidget(self.boton_no, 1)
        respuestas.addWidget(self.boton_desconocido, 1)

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
        """Actualiza la pregunta visible y el progreso."""

        paso = self.pasos[self.indice]
        total = len(self.pasos)

        if paso["tipo"] == "principal":
            self.etiqueta_tipo.setText("PREGUNTA PRINCIPAL")
        else:
            self.etiqueta_tipo.setText("PREGUNTA COMPLEMENTARIA")

        self.etiqueta_contador.setText(
            f"Pregunta {self.indice + 1} de {total}"
        )

        self.etiqueta_pregunta.setText(paso["pregunta"])

        self.barra.setValue(
            round(((self.indice + 1) / total) * 100)
        )

        self.boton_atras.setEnabled(self.indice > 0)

        hecho = paso["hecho"]

        if hecho in self.respuestas:
            valor = self.respuestas[hecho]

            if valor is True:
                texto = "Respuesta actual: Sí"
            elif valor is False:
                texto = "Respuesta actual: No"
            else:
                texto = "Respuesta actual: No lo sé"
        else:
            texto = "Selecciona una respuesta para continuar."

        self.etiqueta_respuesta.setText(texto)
        self.boton_si.setFocus()

    def _buscar_complementaria(self, hecho):
        """Localiza una pregunta complementaria de un hecho."""

        for posicion, paso in enumerate(self.pasos):
            if (
                paso["tipo"] == "complementaria"
                and paso["hecho"] == hecho
            ):
                return posicion

        return None

    def _responder(self, valor):
        """Registra la respuesta y administra las preguntas adicionales."""

        paso = self.pasos[self.indice]
        hecho = paso["hecho"]

        if paso["tipo"] == "principal":
            self.respuestas[hecho] = valor

            posicion_complementaria = self._buscar_complementaria(
                hecho
            )

            if valor is None:
                if posicion_complementaria is None:
                    pregunta = PREGUNTAS_COMPLEMENTARIAS.get(hecho)

                    if pregunta:
                        self.pasos.insert(
                            self.indice + 1,
                            {
                                "tipo": "complementaria",
                                "hecho": hecho,
                                "pregunta": pregunta,
                            },
                        )

            elif posicion_complementaria is not None:
                self.pasos.pop(posicion_complementaria)

        else:
            # Si continúa sin saber la respuesta, el hecho permanece
            # desconocido y no se convierte automáticamente en False.
            self.respuestas[hecho] = valor

        if self.indice + 1 < len(self.pasos):
            self.indice += 1
            self._mostrar_pregunta()
        else:
            self._finalizar()

    def _atras(self):
        """Regresa a la pregunta anterior."""

        if self.indice > 0:
            self.indice -= 1
            self._mostrar_pregunta()

    def _finalizar(self):
        """Guarda y ejecuta el análisis."""

        self.boton_si.setEnabled(False)
        self.boton_no.setEnabled(False)
        self.boton_desconocido.setEnabled(False)
        self.boton_atras.setEnabled(False)

        try:
            resultado = guardar_analisis(self.respuestas)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Error al guardar",
                f"No se pudo completar la evaluación:\n\n{error}",
            )

            self.boton_si.setEnabled(True)
            self.boton_no.setEnabled(True)
            self.boton_desconocido.setEnabled(True)
            self.boton_atras.setEnabled(self.indice > 0)
            return

        self.id_analisis = resultado["id_analisis"]

        QMessageBox.information(
            self,
            "Evaluación completada",
            (
                "La evaluación se guardó correctamente.\n\n"
                f"Reglas activadas: "
                f"{len(resultado['reglas_activadas'])}\n"
                f"Recomendaciones generadas: "
                f"{len(resultado['recomendaciones'])}"
            ),
        )

        self.accept()


# ============================================================================
# PÁGINA PRINCIPAL DE EVALUACIÓN
# ============================================================================

class Evaluacion(QWidget):
    """Presenta el proceso y los resultados del sistema experto."""

    def __init__(self):
        super().__init__()

        self.resultado_actual = None

        self.construir_interfaz()

    def construir_interfaz(self):
        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        principal.setSpacing(18)

        encabezado = QHBoxLayout()

        informacion = QVBoxLayout()
        informacion.setSpacing(4)

        titulo = QLabel("Evaluación")
        titulo.setObjectName("titulo")

        descripcion = QLabel(
            "Analiza tus hábitos de productividad y consulta "
            "las conclusiones del sistema experto."
        )
        descripcion.setObjectName("subtitulo")
        descripcion.setWordWrap(True)

        informacion.addWidget(titulo)
        informacion.addWidget(descripcion)

        self.boton_historial = QPushButton("Consultar historial")
        self.boton_historial.setObjectName("boton_secundario")
        self.boton_historial.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.boton_historial.clicked.connect(
            self.abrir_historial
        )

        self.boton_nueva = QPushButton("+ Nueva evaluación")
        self.boton_nueva.setObjectName("accion_principal")
        self.boton_nueva.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.boton_nueva.clicked.connect(
            self.nueva_evaluacion
        )

        encabezado.addLayout(informacion, 1)
        encabezado.addWidget(self.boton_historial)
        encabezado.addWidget(self.boton_nueva)

        principal.addLayout(encabezado)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.contenido = QWidget()

        self.layout_resultados = QVBoxLayout(self.contenido)
        self.layout_resultados.setContentsMargins(0, 0, 6, 0)
        self.layout_resultados.setSpacing(14)

        self.scroll.setWidget(self.contenido)

        principal.addWidget(self.scroll, 1)

        self.mostrar_bienvenida()

    def mostrar_bienvenida(self):
        """Presenta la pantalla inicial de evaluación."""

        vaciar_layout(self.layout_resultados)

        tarjeta, layout = crear_tarjeta(
            "Analiza tu productividad",
            (
                "El sistema experto realizará una serie de preguntas "
                "sobre tus hábitos de organización, gestión del tiempo, "
                "concentración, descanso y seguimiento de actividades."
            ),
        )

        indicaciones = QLabel(
            "Al finalizar, el motor de inferencia analizará tus respuestas "
            "mediante encadenamiento hacia adelante (Forward Chaining) "
            "y presentará las reglas activadas y sus recomendaciones."
        )
        indicaciones.setObjectName("subtitulo")
        indicaciones.setWordWrap(True)

        layout.addWidget(indicaciones)

        self.layout_resultados.addWidget(tarjeta)
        self.layout_resultados.addStretch()

    # ------------------------------------------------------------------------
    # EJECUCIÓN
    # ------------------------------------------------------------------------

    def nueva_evaluacion(self):
        """Abre el cuestionario y muestra el resultado al terminar."""

        dialogo = DialogoEvaluacion(self)

        if dialogo.exec() == QDialog.DialogCode.Accepted:
            self.mostrar_resultado(dialogo.id_analisis)

    def mostrar_resultado(self, id_analisis):
        """Recupera y presenta el resultado de la evaluación."""

        try:
            resultado = guardar_analisis
            from servicios.analisis import ejecutar_analisis
            from base_datos.BD import (
                obtener_hechos_analisis,
                obtener_recomendaciones_analisis,
                obtener_analisis,
            )

            analisis = next(
                (
                    item for item in obtener_analisis()
                    if item["id_analisis"] == id_analisis
                ),
                None,
            )

            hechos_guardados = obtener_hechos_analisis(id_analisis)
            recomendaciones_guardadas = (
                obtener_recomendaciones_analisis(id_analisis)
            )

        except Exception as error:
            QMessageBox.warning(
                self,
                "No se pudo cargar el resultado",
                str(error),
            )
            return

        if analisis is None:
            return

        hechos_iniciales = {
            hecho["nombre_hecho"]: hecho["valor"]
            for hecho in hechos_guardados
            if hecho["origen"] == "inicial"
        }

        hechos_inferidos = {
            hecho["nombre_hecho"]: hecho["valor"]
            for hecho in hechos_guardados
            if hecho["origen"] == "inferido"
        }

        hechos_finales = {
            **hechos_iniciales,
            **hechos_inferidos,
        }

        reglas_activadas = [
            recomendacion["id_regla"]
            for recomendacion in recomendaciones_guardadas
        ]

        recomendaciones = [
            {
                "regla": recomendacion["id_regla"],
                "nombre": recomendacion["nombre_regla"],
                "texto": recomendacion["texto_recomendacion"],
            }
            for recomendacion in recomendaciones_guardadas
        ]

        self.resultado_actual = {
            "id_analisis": id_analisis,
            "hechos_iniciales": hechos_iniciales,
            "hechos_finales": hechos_finales,
            "reglas_activadas": reglas_activadas,
            "recomendaciones": recomendaciones,
        }

        self._construir_resultado(self.resultado_actual)

    # ------------------------------------------------------------------------
    # PRESENTACIÓN DE RESULTADOS
    # ------------------------------------------------------------------------

    def _construir_resultado(self, resultado):
        """Construye las secciones del resultado."""

        vaciar_layout(self.layout_resultados)

        hechos_iniciales = resultado["hechos_iniciales"]
        hechos_finales = resultado["hechos_finales"]
        reglas_activadas = resultado["reglas_activadas"]
        recomendaciones = resultado["recomendaciones"]

        desconocidos = len(PREGUNTAS) - len(hechos_iniciales)

        tarjeta, layout = crear_tarjeta(
            "Resultado del análisis",
            (
                f"Se analizaron {len(hechos_iniciales)} hechos conocidos. "
                f"Se mantuvieron {desconocidos} respuestas sin determinar."
            ),
        )

        resumen = QLabel(
            f"Reglas activadas: {len(reglas_activadas)}\n"
            f"Conclusiones inferidas: "
            f"{len(hechos_finales) - len(hechos_iniciales)}\n"
            f"Recomendaciones: {len(recomendaciones)}"
        )
        resumen.setObjectName("detalle_actividad")
        resumen.setWordWrap(True)

        layout.addWidget(resumen)
        self.layout_resultados.addWidget(tarjeta)

        self._mostrar_conclusiones(hechos_finales, hechos_iniciales)

        self._mostrar_reglas(
            reglas_activadas,
            hechos_iniciales,
            hechos_finales,
        )

        self._mostrar_recomendaciones(recomendaciones)

        if not recomendaciones:
            tarjeta, layout = crear_tarjeta(
                "Sin recomendaciones",
                (
                    "Con las respuestas disponibles no se activó ninguna "
                    "regla. Esto no significa necesariamente que no existan "
                    "dificultades; puede haber información insuficiente."
                ),
            )
            self.layout_resultados.addWidget(tarjeta)

        self.layout_resultados.addStretch()

    def _mostrar_conclusiones(self, hechos_finales, hechos_iniciales):
        """Presenta los hechos derivados por el motor."""

        inferidos = {
            nombre: valor
            for nombre, valor in hechos_finales.items()
            if nombre not in hechos_iniciales
        }

        tarjeta, layout = crear_tarjeta(
            "Conclusiones obtenidas",
            "Información nueva derivada mediante las reglas de producción.",
        )

        if not inferidos:
            mensaje = QLabel(
                "No se obtuvieron conclusiones nuevas en esta evaluación."
            )
            mensaje.setObjectName("subtitulo")
            mensaje.setWordWrap(True)
            layout.addWidget(mensaje)

        else:
            for nombre, valor in inferidos.items():
                etiqueta = QLabel(
                    f"• {etiqueta_hecho(nombre)}: "
                    f"{'Sí' if valor else 'No'}"
                )
                etiqueta.setObjectName("texto_recomendacion_item")
                etiqueta.setWordWrap(True)
                layout.addWidget(etiqueta)

        self.layout_resultados.addWidget(tarjeta)

    def _mostrar_reglas(
        self,
        reglas_activadas,
        hechos_iniciales,
        hechos_finales,
    ):
        """Explica las condiciones que permitieron activar cada regla."""

        tarjeta, layout = crear_tarjeta(
            "Reglas activadas y razonamiento",
            (
                "Cada regla se activa cuando todas sus condiciones "
                "coinciden con los hechos disponibles."
            ),
        )

        if not reglas_activadas:
            mensaje = QLabel(
                "No se activaron reglas durante el proceso de inferencia."
            )
            mensaje.setObjectName("subtitulo")
            mensaje.setWordWrap(True)
            layout.addWidget(mensaje)

        for id_regla in reglas_activadas:
            regla = next(
                (
                    item for item in REGLAS
                    if item["id"] == id_regla
                ),
                None,
            )

            if regla is None:
                continue

            separador = QFrame()
            separador.setFrameShape(QFrame.Shape.HLine)
            separador.setObjectName("separador")

            layout.addWidget(separador)

            titulo = QLabel(
                f"{regla['id']} · {regla['nombre']}"
            )
            titulo.setObjectName("nombre_recomendacion")
            titulo.setWordWrap(True)

            layout.addWidget(titulo)

            for nombre, esperado in regla["condiciones"].items():
                valor = hechos_finales.get(nombre)

                origen = (
                    "Hecho inicial"
                    if nombre in hechos_iniciales
                    else "Conclusión inferida"
                )

                condicion = QLabel(
                    f"✓ {etiqueta_hecho(nombre)}\n"
                    f"Valor requerido: "
                    f"{'Sí' if esperado else 'No'} · "
                    f"Valor obtenido: "
                    f"{'Sí' if valor else 'No'} · "
                    f"{origen}"
                )
                condicion.setObjectName("detalle_actividad")
                condicion.setWordWrap(True)

                layout.addWidget(condicion)

            conclusion = ", ".join(
                etiqueta_hecho(nombre)
                for nombre in regla["conclusiones"]
            )

            etiqueta_conclusion = QLabel(
                f"Conclusión generada: {conclusion}"
            )
            etiqueta_conclusion.setObjectName("texto_recomendacion_item")
            etiqueta_conclusion.setWordWrap(True)

            layout.addWidget(etiqueta_conclusion)

        self.layout_resultados.addWidget(tarjeta)

    def _mostrar_recomendaciones(self, recomendaciones):
        """Agrupa las recomendaciones por área temática."""

        tarjeta, layout = crear_tarjeta(
            "Recomendaciones",
            "Estrategias sugeridas a partir de las reglas activadas.",
        )

        if not recomendaciones:
            mensaje = QLabel(
                "No hay recomendaciones disponibles para esta evaluación."
            )
            mensaje.setObjectName("subtitulo")
            mensaje.setWordWrap(True)
            layout.addWidget(mensaje)

        for area, elementos in agrupar_recomendaciones(
            recomendaciones
        ):
            titulo_area = QLabel(area)
            titulo_area.setObjectName("titulo_area")

            layout.addWidget(titulo_area)

            for recomendacion in elementos:
                etiqueta = QLabel(
                    f"{recomendacion['regla']} · "
                    f"{recomendacion['nombre']}\n"
                    f"{recomendacion['texto']}"
                )
                etiqueta.setObjectName("texto_recomendacion_item")
                etiqueta.setWordWrap(True)

                layout.addWidget(etiqueta)

        self.layout_resultados.addWidget(tarjeta)

    # ------------------------------------------------------------------------
    # HISTORIAL
    # ------------------------------------------------------------------------

    def abrir_historial(self):
        """Abre la bitácora para consultar evaluaciones anteriores."""

        dialogo = QDialog(self)
        dialogo.setWindowTitle("Historial de evaluaciones")
        dialogo.setMinimumSize(1050, 650)

        layout = QVBoxLayout(dialogo)

        bitacora = Bitacora()
        layout.addWidget(bitacora)

        boton_cerrar = QPushButton("Cerrar")
        boton_cerrar.setObjectName("boton_secundario")
        boton_cerrar.clicked.connect(dialogo.accept)

        layout.addWidget(
            boton_cerrar,
            0,
            Qt.AlignmentFlag.AlignRight,
        )

        dialogo.exec()

    def al_mostrar(self):
        """Método compatible con la navegación principal."""

        pass