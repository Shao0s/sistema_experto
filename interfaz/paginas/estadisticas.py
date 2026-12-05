"""Estadísticas de productividad del perfil activo."""

from collections import Counter
from datetime import date, timedelta

from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QProgressBar,
    QScrollArea,
)

from ..estilos import colores
from base_datos.BD import (
    obtener_actividades,
    obtener_perfil_activo,
)


COLORES_ESTADO = {
    "pendiente": "#F59E0B",
    "en_proceso": "#6366F1",
    "completada": "#2DD4BF",
    "cancelada": "#94A3B8",
}

COLORES_PRIORIDAD = {
    "alta": "#EF4444",
    "media": "#F59E0B",
    "baja": "#38BDF8",
}


def _fecha_iso_a_date(texto):
    if not texto:
        return None

    try:
        return date.fromisoformat(texto[:10])
    except (ValueError, TypeError):
        return None


class TarjetaEstadistica(QFrame):
    """Tarjeta con un indicador principal."""

    def __init__(self, titulo, descripcion="", parent=None):
        super().__init__(parent)

        self.setObjectName("tarjeta_dashboard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(4)

        self.etiqueta_titulo = QLabel(titulo)
        self.etiqueta_titulo.setObjectName("titulo_tarjeta")

        self.etiqueta_valor = QLabel("0")
        self.etiqueta_valor.setObjectName("valor_tarjeta")

        self.etiqueta_descripcion = QLabel(descripcion)
        self.etiqueta_descripcion.setObjectName("descripcion_tarjeta")
        self.etiqueta_descripcion.setWordWrap(True)

        layout.addWidget(self.etiqueta_titulo)
        layout.addWidget(self.etiqueta_valor)
        layout.addWidget(self.etiqueta_descripcion)

    def establecer(self, valor, descripcion=None):
        self.etiqueta_valor.setText(str(valor))

        if descripcion is not None:
            self.etiqueta_descripcion.setText(descripcion)


class BarraDistribucion(QWidget):
    """Fila con etiqueta, barra de progreso y cantidad."""

    def __init__(self, etiqueta, color, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        encabezado = QHBoxLayout()
        encabezado.setSpacing(8)

        self.etiqueta = QLabel(etiqueta)
        self.etiqueta.setObjectName("etiqueta_distribucion")

        self.valor = QLabel("0 · 0%")
        self.valor.setObjectName("valor_distribucion")
        self.valor.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        encabezado.addWidget(self.etiqueta)
        encabezado.addStretch()
        encabezado.addWidget(self.valor)

        self.barra = QProgressBar()
        self.barra.setObjectName("barra_distribucion")
        self.barra.setRange(0, 100)
        self.barra.setValue(0)
        self.barra.setTextVisible(False)
        self.barra.setFixedHeight(9)
        self.barra.setStyleSheet(f"""
            QProgressBar {{
                border: none;
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 4px;
            }}
        """)

        layout.addLayout(encabezado)
        layout.addWidget(self.barra)

    def establecer(self, cantidad, total):
        porcentaje = round((cantidad / total) * 100) if total else 0
        self.barra.setValue(porcentaje)
        self.valor.setText(f"{cantidad} · {porcentaje}%")


class GraficoActividad(QWidget):
    """Gráfico de barras de actividades creadas y completadas."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.datos = []
        self.setMinimumHeight(235)

    def establecer_datos(self, datos):
        self.datos = list(datos)
        self.update()

    def paintEvent(self, _evento):
        painter = QPainter(self)
        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        ancho = self.width()
        alto = self.height()

        margen_izquierdo = 38
        margen_derecho = 12
        margen_superior = 26
        margen_inferior = 32

        area_ancho = max(
            1, ancho - margen_izquierdo - margen_derecho
        )
        area_alto = max(
            1, alto - margen_superior - margen_inferior
        )

        pintor_fuente = QFont(painter.font())
        pintor_fuente.setPointSize(8)
        painter.setFont(pintor_fuente)

        if not self.datos:
            painter.setPen(QPen(QColor(colores()["texto_eje"])))
            painter.drawText(
                self.rect(),
                Qt.AlignmentFlag.AlignCenter,
                "Sin datos disponibles.",
            )
            return

        maximo = max(
            max(dato["creadas"], dato["completadas"])
            for dato in self.datos
        )

        # Líneas de referencia horizontales.
        for paso in range(5):
            proporcion = paso / 4
            y = (
                margen_superior
                + area_alto
                - area_alto * proporcion
            )

            painter.setPen(QPen(QColor(colores()["cuadricula"]), 1))
            painter.drawLine(
                margen_izquierdo,
                int(y),
                ancho - margen_derecho,
                int(y),
            )

            if maximo > 0:
                valor = round(maximo * proporcion)
                painter.setPen(QPen(QColor(colores()["texto_eje"])))
                painter.drawText(
                    QRectF(
                        0,
                        y - 9,
                        margen_izquierdo - 7,
                        18,
                    ),
                    Qt.AlignmentFlag.AlignRight
                    | Qt.AlignmentFlag.AlignVCenter,
                    str(valor),
                )

        if maximo == 0:
            painter.setPen(QPen(QColor(colores()["texto_eje"])))
            painter.drawText(
                QRectF(
                    margen_izquierdo,
                    margen_superior,
                    area_ancho,
                    area_alto,
                ),
                Qt.AlignmentFlag.AlignCenter,
                "Aún no hay actividad en este periodo.",
            )
            return

        ancho_grupo = area_ancho / len(self.datos)
        ancho_barra = min(16, max(6, ancho_grupo * 0.22))
        separacion = 3

        color_creadas = QColor("#6366F1")
        color_completadas = QColor("#2DD4BF")

        for indice, dato in enumerate(self.datos):
            centro = (
                margen_izquierdo
                + ancho_grupo * (indice + 0.5)
            )

            for posicion, valor, color in (
                (-1, dato["creadas"], color_creadas),
                (1, dato["completadas"], color_completadas),
            ):
                altura = (valor / maximo) * area_alto

                if valor > 0 and altura < 2:
                    altura = 2

                x = (
                    centro
                    + posicion * (ancho_barra / 2 + separacion / 2)
                    - ancho_barra / 2
                )
                y = margen_superior + area_alto - altura

                painter.fillRect(
                    QRectF(x, y, ancho_barra, altura),
                    color,
                )

                if valor > 0:
                    painter.setPen(QPen(QColor(colores()["texto_valor"])))
                    painter.drawText(
                        QRectF(
                            x - 5,
                            y - 16,
                            ancho_barra + 10,
                            14,
                        ),
                        Qt.AlignmentFlag.AlignHCenter
                        | Qt.AlignmentFlag.AlignBottom,
                        str(valor),
                    )

            painter.setPen(QPen(QColor(colores()["texto_valor"])))
            painter.drawText(
                QRectF(
                    centro - ancho_grupo / 2,
                    alto - margen_inferior + 8,
                    ancho_grupo,
                    18,
                ),
                Qt.AlignmentFlag.AlignHCenter
                | Qt.AlignmentFlag.AlignTop,
                dato["etiqueta"],
            )


class Estadisticas(QWidget):

    def __init__(self):
        super().__init__()

        self.indicadores = {}
        self.barras_estado = {}
        self.barras_prioridad = {}

        self.construir_interfaz()
        self.actualizar()

    # ------------------------------------------------------------
    # CONSTRUCCIÓN
    # ------------------------------------------------------------

    def construir_interfaz(self):
        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        principal.setSpacing(16)

        encabezado = QHBoxLayout()

        informacion = QVBoxLayout()
        informacion.setSpacing(4)

        titulo = QLabel("Estadísticas")
        titulo.setObjectName("titulo")

        descripcion = QLabel(
            "Analiza cómo distribuyes tus actividades y tu avance."
        )
        descripcion.setObjectName("subtitulo")

        informacion.addWidget(titulo)
        informacion.addWidget(descripcion)

        self.boton_actualizar = QPushButton("Actualizar datos")
        self.boton_actualizar.setObjectName("boton_secundario")
        self.boton_actualizar.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.boton_actualizar.clicked.connect(self.actualizar)

        encabezado.addLayout(informacion)
        encabezado.addStretch()
        encabezado.addWidget(self.boton_actualizar)

        principal.addLayout(encabezado)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        contenido = QWidget()
        layout = QVBoxLayout(contenido)
        layout.setContentsMargins(0, 0, 6, 8)
        layout.setSpacing(16)

        layout.addLayout(self.crear_indicadores())

        fila = QHBoxLayout()
        fila.setSpacing(16)
        fila.addWidget(self.crear_panel_estados(), 1)
        fila.addWidget(self.crear_panel_prioridades(), 1)
        layout.addLayout(fila)

        layout.addWidget(self.crear_panel_grafico())
        layout.addWidget(self.crear_panel_meta())

        scroll.setWidget(contenido)
        principal.addWidget(scroll, 1)

    def crear_indicadores(self):
        grid = QGridLayout()
        grid.setSpacing(14)

        definiciones = [
            ("Actividades", "total", "Registradas en el perfil"),
            ("Cumplimiento", "cumplimiento", "Actividades completadas"),
            ("Horas planificadas", "horas", "Tiempo estimado total"),
            ("Vencidas", "vencidas", "Fuera de fecha límite"),
        ]

        for columna, (titulo, clave, descripcion) in enumerate(
            definiciones
        ):
            tarjeta = TarjetaEstadistica(titulo, descripcion)
            self.indicadores[clave] = tarjeta
            grid.addWidget(tarjeta, 0, columna)

        return grid

    def crear_panel_distribucion(self, titulo):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        etiqueta = QLabel(titulo)
        etiqueta.setObjectName("titulo_panel")
        layout.addWidget(etiqueta)

        return panel, layout

    def crear_panel_estados(self):
        panel, layout = self.crear_panel_distribucion(
            "Distribución por estado"
        )

        for estado, etiqueta in (
            ("pendiente", "Pendientes"),
            ("en_proceso", "En proceso"),
            ("completada", "Completadas"),
            ("cancelada", "Canceladas"),
        ):
            barra = BarraDistribucion(
                etiqueta,
                COLORES_ESTADO[estado],
            )
            self.barras_estado[estado] = barra
            layout.addWidget(barra)

        layout.addStretch()

        return panel

    def crear_panel_prioridades(self):
        panel, layout = self.crear_panel_distribucion(
            "Distribución por prioridad"
        )

        for prioridad, etiqueta in (
            ("alta", "Alta"),
            ("media", "Media"),
            ("baja", "Baja"),
        ):
            barra = BarraDistribucion(
                etiqueta,
                COLORES_PRIORIDAD[prioridad],
            )
            self.barras_prioridad[prioridad] = barra
            layout.addWidget(barra)

        layout.addStretch()

        return panel

    def crear_panel_grafico(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(10)

        encabezado = QHBoxLayout()

        textos = QVBoxLayout()
        textos.setSpacing(3)

        titulo = QLabel("Actividad de los últimos 7 días")
        titulo.setObjectName("titulo_panel")

        descripcion = QLabel(
            "Comparación entre actividades creadas y completadas."
        )
        descripcion.setObjectName("detalle_actividad")

        textos.addWidget(titulo)
        textos.addWidget(descripcion)

        leyenda = QHBoxLayout()
        leyenda.setSpacing(14)

        for color, texto in (
            ("#6366F1", "Creadas"),
            ("#2DD4BF", "Completadas"),
        ):
            punto = QLabel()
            punto.setFixedSize(10, 10)
            punto.setStyleSheet(
                f"background-color: {color}; "
                "border-radius: 5px;"
            )

            etiqueta = QLabel(texto)
            etiqueta.setObjectName("detalle_actividad")

            leyenda.addWidget(punto)
            leyenda.addWidget(etiqueta)

        encabezado.addLayout(textos, 1)
        encabezado.addLayout(leyenda)

        layout.addLayout(encabezado)

        self.grafico = GraficoActividad()
        layout.addWidget(self.grafico)

        return panel

    def crear_panel_meta(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(9)

        titulo = QLabel("Meta diaria")
        titulo.setObjectName("titulo_panel")

        self.etiqueta_meta = QLabel("")
        self.etiqueta_meta.setObjectName("subtitulo")
        self.etiqueta_meta.setWordWrap(True)

        self.barra_meta = QProgressBar()
        self.barra_meta.setObjectName("barra_progreso")
        self.barra_meta.setRange(0, 100)
        self.barra_meta.setValue(0)
        self.barra_meta.setTextVisible(False)
        self.barra_meta.setFixedHeight(12)

        self.etiqueta_meta_detalle = QLabel("")
        self.etiqueta_meta_detalle.setObjectName("detalle_actividad")
        self.etiqueta_meta_detalle.setWordWrap(True)

        layout.addWidget(titulo)
        layout.addWidget(self.etiqueta_meta)
        layout.addWidget(self.barra_meta)
        layout.addWidget(self.etiqueta_meta_detalle)

        return panel

    # ------------------------------------------------------------
    # DATOS
    # ------------------------------------------------------------

    def al_mostrar(self):
        self.actualizar()

    def actualizar(self):
        actividades = obtener_actividades()
        perfil = obtener_perfil_activo()

        total = len(actividades)
        actividades_activas = [
            actividad
            for actividad in actividades
            if actividad["estado"] != "cancelada"
        ]
        total_activas = len(actividades_activas)

        conteo_estados = Counter(
            actividad["estado"] for actividad in actividades
        )
        conteo_prioridades = Counter(
            actividad["prioridad"] for actividad in actividades
        )

        completadas = conteo_estados["completada"]
        porcentaje = (
            round((completadas / total_activas) * 100)
            if total_activas else 0
        )

        minutos = sum(
            actividad["duracion_minutos"] or 0
            for actividad in actividades_activas
        )

        hoy = date.today()

        vencidas = sum(
            1
            for actividad in actividades
            if (
                _fecha_iso_a_date(actividad["fecha_limite"])
                is not None
                and _fecha_iso_a_date(actividad["fecha_limite"]) < hoy
                and actividad["estado"]
                not in ("completada", "cancelada")
            )
        )

        self.indicadores["total"].establecer(
            total,
            f"Perfil: {perfil['nombre']}" if perfil else "",
        )
        self.indicadores["cumplimiento"].establecer(
            f"{porcentaje}%",
            f"{completadas} de {total_activas} actividades no canceladas",
        )
        self.indicadores["horas"].establecer(
            f"{minutos / 60:.1f} h",
            "Tiempo estimado total",
        )
        self.indicadores["vencidas"].establecer(
            vencidas,
            "Requieren atención" if vencidas else "Todo al día",
        )

        for estado, barra in self.barras_estado.items():
            barra.establecer(conteo_estados[estado], total)

        for prioridad, barra in self.barras_prioridad.items():
            barra.establecer(conteo_prioridades[prioridad], total)

        self._actualizar_grafico(actividades)
        self._actualizar_meta(actividades, perfil, hoy)

    def _actualizar_grafico(self, actividades):
        conteo_creadas = Counter(
            actividad["fecha_creacion"][:10]
            for actividad in actividades
            if actividad.get("fecha_creacion")
        )
        conteo_completadas = Counter(
            actividad["fecha_completado"][:10]
            for actividad in actividades
            if actividad.get("fecha_completado")
        )

        hoy = date.today()
        nombres_dia = (
            "Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"
        )

        datos = []

        for desplazamiento in range(6, -1, -1):
            dia = hoy - timedelta(days=desplazamiento)
            clave = dia.isoformat()

            datos.append({
                "etiqueta": (
                    f"{nombres_dia[dia.weekday()]} "
                    f"{dia.day:02d}"
                ),
                "creadas": conteo_creadas[clave],
                "completadas": conteo_completadas[clave],
            })

        self.grafico.establecer_datos(datos)

    def _actualizar_meta(self, actividades, perfil, hoy):
        minutos_hoy = sum(
            actividad["duracion_minutos"] or 0
            for actividad in actividades
            if (
                actividad["estado"] == "completada"
                and actividad.get("fecha_completado")
                and actividad["fecha_completado"][:10]
                == hoy.isoformat()
            )
        )

        completadas_hoy = sum(
            1
            for actividad in actividades
            if (
                actividad["estado"] == "completada"
                and actividad.get("fecha_completado")
                and actividad["fecha_completado"][:10]
                == hoy.isoformat()
            )
        )

        meta = perfil["objetivo_diario"] if perfil else 0

        if meta > 0:
            porcentaje = min(
                100,
                round((minutos_hoy / meta) * 100),
            )

            self.etiqueta_meta.setText(
                f"{minutos_hoy} de {meta} minutos completados hoy."
            )
            self.barra_meta.setValue(porcentaje)
            self.etiqueta_meta_detalle.setText(
                f"{completadas_hoy} actividad(es) completada(s) hoy · "
                f"{porcentaje}% de la meta diaria."
            )
        else:
            self.etiqueta_meta.setText(
                "No tienes una meta diaria definida."
            )
            self.barra_meta.setValue(0)
            self.etiqueta_meta_detalle.setText(
                "Puedes configurarla en la sección Configuración."
            )