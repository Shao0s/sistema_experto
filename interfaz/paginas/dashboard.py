
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QProgressBar,
)

from PyQt6.QtCore import Qt, QDate

from base_datos.BD import (
    obtener_actividades,
    obtener_analisis,
    obtener_perfil_activo,
    obtener_recomendaciones_analisis,
)


def _fecha_breve(fecha):
    """Convierte una fecha SQLite en un texto breve."""

    if not fecha:
        return "Sin fecha"

    try:
        return f"{fecha[8:10]}/{fecha[5:7]}/{fecha[0:4]} {fecha[11:16]}"
    except (IndexError, TypeError):
        return fecha


class FilaActividad(QFrame):
    """Representación informativa de una actividad."""

    def __init__(self, actividad):
        super().__init__()

        self.setObjectName("fila_actividad")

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
            (actividad["prioridad"] or "Baja").capitalize()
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

        self.etiqueta_saludo = QLabel(
            "Hola, organicemos tu día."
        )
        self.etiqueta_saludo.setObjectName("titulo")

        fecha = QLabel(
            QDate.currentDate().toString("dddd, dd/MM/yyyy")
        )
        fecha.setObjectName("subtitulo")

        informacion.addWidget(self.etiqueta_saludo)
        informacion.addWidget(fecha)

        encabezado.addLayout(informacion)
        encabezado.addStretch()

        principal.addLayout(encabezado)

        # INDICADORES
        principal.addLayout(self.crear_indicadores())

        # RECOMENDACIÓN
        principal.addWidget(
            self.crear_panel_recomendacion()
        )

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
        informacion.addWidget(
            self.etiqueta_estado_recomendacion
        )

        self.boton_recomendacion = QPushButton("Ver bitácora")
        self.boton_recomendacion.setObjectName("boton_secundario")
        self.boton_recomendacion.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        layout.addWidget(icono)
        layout.addLayout(informacion, 1)
        layout.addWidget(
            self.boton_recomendacion,
            0,
            Qt.AlignmentFlag.AlignVCenter,
        )

        return panel

    # =====================================================
    # PRÓXIMAS ACTIVIDADES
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
        layout.addStretch()

        return panel

    # =====================================================
    # PROGRESO DIARIO
    # =====================================================

    def crear_panel_progreso(self):

        panel = QFrame()
        panel.setObjectName("tarjeta_dashboard")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        titulo = QLabel("Tu progreso de hoy")
        titulo.setObjectName("titulo_panel")

        descripcion = QLabel(
            "Avance de tus actividades durante el día."
        )
        descripcion.setObjectName("subtitulo")
        descripcion.setWordWrap(True)

        self.barra_progreso = QProgressBar()
        self.barra_progreso.setObjectName("barra_progreso")
        self.barra_progreso.setRange(0, 100)
        self.barra_progreso.setValue(0)
        self.barra_progreso.setTextVisible(False)
        self.barra_progreso.setFixedHeight(12)

        self.etiqueta_progreso = QLabel(
            "Sin meta diaria configurada."
        )
        self.etiqueta_progreso.setObjectName("texto_progreso")
        self.etiqueta_progreso.setWordWrap(True)

        self.etiqueta_resumen_progreso = QLabel(
            "0 actividades completadas hoy."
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
    # ACTUALIZACIÓN DEL PLAN DEL DÍA
    # =====================================================

    def actualizar_dashboard(self):

        (
            actividades,
            pendientes,
            completadas,
            por_vencer,
            activas
        ) = self.cargar_datos()

        perfil = obtener_perfil_activo()

        # SALUDO
        if perfil is not None:
            self.etiqueta_saludo.setText(
                f"Hola, {perfil['nombre']}. Organicemos tu día."
            )

        # RECOMENDACIÓN DE LA ÚLTIMA EVALUACIÓN
        analisis = obtener_analisis()

        if analisis:

            ultimo = analisis[0]

            recomendaciones = obtener_recomendaciones_analisis(
                ultimo["id_analisis"]
            )

            if recomendaciones:

                primera = recomendaciones[0]

                self.etiqueta_recomendacion.setText(
                    f"{primera['nombre_regla']}: "
                    f"{primera['texto_recomendacion']}"
                )

            else:

                self.etiqueta_recomendacion.setText(
                    "La última evaluación no generó recomendaciones. "
                    "Puedes realizar una nueva evaluación."
                )

            self.etiqueta_estado_recomendacion.setText(
                f"{len(recomendaciones)} recomendación(es) · "
                f"Última evaluación: "
                f"{_fecha_breve(ultimo['fecha_analisis'])}"
            )

        else:

            self.etiqueta_recomendacion.setText(
                "Aún no has realizado una evaluación. "
                "Responde el cuestionario para recibir recomendaciones."
            )

            self.etiqueta_estado_recomendacion.setText(
                "Sin evaluaciones registradas"
            )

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

        # LIMPIAR LISTA DE ACTIVIDADES
        while self.lista_actividades.count():

            elemento = self.lista_actividades.takeAt(0)
            widget = elemento.widget()

            if widget is not None:
                widget.hide()
                widget.setParent(None)
                widget.deleteLater()

               # ORDENAR POR URGENCIA, IMPORTANCIA,
        # PRIORIDAD Y FECHA LÍMITE

        niveles_prioridad = {
            "alta": 3,
            "media": 2,
            "baja": 1
        }

        activas.sort(
            key=lambda actividad: (
                (
                    not bool(actividad["es_urgente"])
                    and not bool(actividad["es_importante"])
                ),
                (
                    not bool(actividad["es_importante"])
                ),
                (
                    not bool(actividad["es_urgente"])
                ),
                -niveles_prioridad.get(
                    (actividad["prioridad"] or "baja").lower(),
                    1
                ),
                actividad["fecha_limite"] is None,
                actividad["fecha_limite"] or ""
            )
        )

        # MOSTRAR HASTA CINCO ACTIVIDADES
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

                fila = FilaActividad(actividad)

                self.lista_actividades.addWidget(fila)

        # PROGRESO DEL DÍA
        hoy_iso = QDate.currentDate().toString("yyyy-MM-dd")

        actividades_completadas_hoy = [
            actividad
            for actividad in actividades
            if (
                actividad["estado"] == "completada"
                and (actividad.get("fecha_completado") or "")
                .startswith(hoy_iso)
            )
        ]

        cantidad_completadas_hoy = len(
            actividades_completadas_hoy
        )

        minutos_hoy = sum(
            actividad["duracion_minutos"] or 0
            for actividad in actividades_completadas_hoy
        )

        self.etiqueta_resumen_progreso.setText(
            f"{cantidad_completadas_hoy} "
            f"actividad(es) completada(s) hoy. "
            f"Duración estimada: {minutos_hoy} minutos."
        )

                # META DIARIA DEL PERFIL
        meta = perfil["objetivo_diario"] if perfil else 0

        if meta and meta > 0:

            porcentaje_real = round(
                (minutos_hoy / meta) * 100
            )

            porcentaje_barra = min(100, porcentaje_real)

            self.barra_progreso.setValue(porcentaje_barra)

            if porcentaje_real >= 100:
                self.etiqueta_progreso.setText(
                    f"¡Meta diaria alcanzada! "
                    f"{minutos_hoy} de {meta} minutos estimados."
                )
            else:
                self.etiqueta_progreso.setText(
                    f"{porcentaje_real}% de tu meta diaria "
                    f"({minutos_hoy} de {meta} minutos estimados)."
                )

        else:

            self.barra_progreso.setValue(0)

            self.etiqueta_progreso.setText(
                "No tienes una meta diaria configurada. "
                "Puedes establecerla en Configuración."
            )

    # =====================================================
    # ACTUALIZACIÓN AL MOSTRAR LA PÁGINA
    # =====================================================

    def al_mostrar(self):
        """Actualiza la información cada vez que se muestra."""

        self.actualizar_dashboard()
