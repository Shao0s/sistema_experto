"""Configuración de perfiles, preferencias y datos."""

import csv
import shutil
from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QFrame,
    QLabel,
    QPushButton,
    QComboBox,
    QSpinBox,
    QCheckBox,
    QScrollArea,
    QMessageBox,
    QFileDialog,
    QDialog,
)

from base_datos.BD import (
    actualizar_perfil,
    confirmar_eliminaciones,
    contar_actividades_perfil,
    contar_analisis_perfil,
    guardar_configuracion,
    obtener_actividades,
    obtener_analisis,
    obtener_perfil_activo,
    obtener_recomendaciones_analisis,
)
from base_datos.conexion import RUTA_BD
from interfaz.perfiles import (
    DialogoFormularioPerfil,
    DialogoGestionPerfiles,
    color_perfil,
    iniciales_perfil,
    minutos_a_texto,
)


def _nombre_archivo_seguro(texto):
    permitidos = [
        caracter if caracter.isalnum() else "_"
        for caracter in (texto or "perfil").strip().lower()
    ]
    return "".join(permitidos).strip("_") or "perfil"


class Configuracion(QWidget):

    def __init__(self, al_cambiar=None):
        super().__init__()

        self.al_cambiar = al_cambiar
        self.perfil = None

        self.construir_interfaz()
        self.actualizar()

    # ------------------------------------------------------------
    # CONSTRUCCIÓN
    # ------------------------------------------------------------

    def construir_interfaz(self):
        principal = QVBoxLayout(self)
        principal.setContentsMargins(0, 0, 0, 0)
        principal.setSpacing(16)

        titulo = QLabel("Configuración")
        titulo.setObjectName("titulo")

        descripcion = QLabel(
            "Gestiona tus perfiles, preferencias y datos de la aplicación."
        )
        descripcion.setObjectName("subtitulo")

        principal.addWidget(titulo)
        principal.addWidget(descripcion)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        contenido = QWidget()
        layout = QVBoxLayout(contenido)
        layout.setContentsMargins(0, 0, 6, 8)
        layout.setSpacing(16)

        layout.addWidget(self.crear_panel_perfil())
        layout.addWidget(self.crear_panel_preferencias())
        layout.addWidget(self.crear_panel_datos())
        layout.addStretch()

        scroll.setWidget(contenido)
        principal.addWidget(scroll, 1)

    def crear_panel_perfil(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        titulo = QLabel("Perfil activo")
        titulo.setObjectName("titulo_panel")

        fila = QHBoxLayout()
        fila.setSpacing(14)

        self.avatar = QLabel("U")
        self.avatar.setObjectName("avatar_usuario")
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)

        datos = QVBoxLayout()
        datos.setSpacing(3)

        self.etiqueta_nombre = QLabel("Usuario")
        self.etiqueta_nombre.setObjectName("nombre_perfil_config")

        self.etiqueta_tipo = QLabel("")
        self.etiqueta_tipo.setObjectName("subtitulo")

        self.etiqueta_resumen = QLabel("")
        self.etiqueta_resumen.setObjectName("detalle_actividad")
        self.etiqueta_resumen.setWordWrap(True)

        datos.addWidget(self.etiqueta_nombre)
        datos.addWidget(self.etiqueta_tipo)
        datos.addWidget(self.etiqueta_resumen)

        acciones = QHBoxLayout()
        acciones.setSpacing(8)

        self.boton_gestionar = QPushButton("Administrar perfiles")
        self.boton_gestionar.setObjectName("accion_principal")
        self.boton_gestionar.clicked.connect(self.abrir_gestion)

        self.boton_editar = QPushButton("Editar este perfil")
        self.boton_editar.setObjectName("boton_secundario")
        self.boton_editar.clicked.connect(self.editar_perfil)

        acciones.addWidget(self.boton_gestionar)
        acciones.addWidget(self.boton_editar)
        acciones.addStretch()

        fila.addWidget(self.avatar)
        fila.addLayout(datos, 1)
        fila.addLayout(acciones)

        layout.addWidget(titulo)
        layout.addLayout(fila)

        return panel

    def crear_panel_preferencias(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        titulo = QLabel("Preferencias del perfil")
        titulo.setObjectName("titulo_panel")

        descripcion = QLabel(
            "Estos valores se usan como punto de partida al registrar "
            "nuevas actividades."
        )
        descripcion.setObjectName("subtitulo")
        descripcion.setWordWrap(True)

        formulario = QFormLayout()
        formulario.setHorizontalSpacing(22)
        formulario.setVerticalSpacing(12)
        formulario.setLabelAlignment(
            Qt.AlignmentFlag.AlignLeft
        )

        self.campo_objetivo = QSpinBox()
        self.campo_objetivo.setRange(0, 1440)
        self.campo_objetivo.setSingleStep(15)
        self.campo_objetivo.setSuffix(" min")
        self.campo_objetivo.setSpecialValueText("Sin meta")
        self.campo_objetivo.setMinimumHeight(38)

        self.campo_prioridad = QComboBox()
        self.campo_prioridad.addItem("Alta", "alta")
        self.campo_prioridad.addItem("Media", "media")
        self.campo_prioridad.addItem("Baja", "baja")
        self.campo_prioridad.setMinimumHeight(38)

        self.campo_duracion = QSpinBox()
        self.campo_duracion.setRange(5, 480)
        self.campo_duracion.setSingleStep(5)
        self.campo_duracion.setSuffix(" min")
        self.campo_duracion.setMinimumHeight(38)

        self.campo_confirmar = QCheckBox(
            "Pedir confirmación antes de eliminar actividades o análisis"
        )
        self.campo_confirmar.setObjectName("casilla_configuracion")

        for texto, campo in (
            ("Meta diaria:", self.campo_objetivo),
            ("Prioridad habitual:", self.campo_prioridad),
            ("Duración habitual:", self.campo_duracion),
        ):
            etiqueta = QLabel(texto)
            etiqueta.setObjectName("etiqueta_formulario")
            formulario.addRow(etiqueta, campo)

        formulario.addRow(QLabel(""), self.campo_confirmar)

        acciones = QHBoxLayout()
        acciones.addStretch()

        self.boton_guardar = QPushButton("Guardar preferencias")
        self.boton_guardar.setObjectName("accion_principal")
        self.boton_guardar.clicked.connect(self.guardar_preferencias)

        acciones.addWidget(self.boton_guardar)

        layout.addWidget(titulo)
        layout.addWidget(descripcion)
        layout.addLayout(formulario)
        layout.addLayout(acciones)

        return panel

    def crear_panel_datos(self):
        panel = QFrame()
        panel.setObjectName("tarjeta")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        titulo = QLabel("Datos y respaldo")
        titulo.setObjectName("titulo_panel")

        descripcion = QLabel(
            "Exporta tu información o crea una copia de seguridad "
            "de la base de datos."
        )
        descripcion.setObjectName("subtitulo")
        descripcion.setWordWrap(True)

        self.etiqueta_ruta = QLabel(str(RUTA_BD))
        self.etiqueta_ruta.setObjectName("ruta_base_datos")
        self.etiqueta_ruta.setWordWrap(True)
        self.etiqueta_ruta.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        acciones = QHBoxLayout()
        acciones.setSpacing(8)

        boton_actividades = QPushButton("Exportar actividades (CSV)")
        boton_actividades.setObjectName("boton_secundario")
        boton_actividades.clicked.connect(self.exportar_actividades)

        boton_bitacora = QPushButton("Exportar bitácora (CSV)")
        boton_bitacora.setObjectName("boton_secundario")
        boton_bitacora.clicked.connect(self.exportar_bitacora)

        boton_respaldo = QPushButton("Copia de seguridad")
        boton_respaldo.setObjectName("boton_secundario")
        boton_respaldo.clicked.connect(self.crear_respaldo)

        acciones.addWidget(boton_actividades)
        acciones.addWidget(boton_bitacora)
        acciones.addWidget(boton_respaldo)
        acciones.addStretch()

        layout.addWidget(titulo)
        layout.addWidget(descripcion)
        layout.addWidget(self.etiqueta_ruta)
        layout.addLayout(acciones)

        return panel

    # ------------------------------------------------------------
    # DATOS
    # ------------------------------------------------------------

    def al_mostrar(self):
        self.actualizar()

    def actualizar(self):
        self.perfil = obtener_perfil_activo()

        if self.perfil is None:
            return

        color = color_perfil(self.perfil)

        self.avatar.setText(
            iniciales_perfil(self.perfil["nombre"])
        )
        self.avatar.setStyleSheet(f"""
            QLabel#avatar_usuario {{
                background-color: {color};
                color: #1E1B4B;
                border-radius: 18px;
                min-width: 36px;
                max-width: 36px;
                min-height: 36px;
                max-height: 36px;
                font-weight: bold;
            }}
        """)

        self.etiqueta_nombre.setText(self.perfil["nombre"])
        self.etiqueta_tipo.setText(
            f"Perfil {self.perfil['tipo_perfil'].lower()}"
        )

        actividades = contar_actividades_perfil(
            self.perfil["id_perfil"]
        )
        analisis = contar_analisis_perfil(
            self.perfil["id_perfil"]
        )

        self.etiqueta_resumen.setText(
            f"{actividades} actividad(es) · {analisis} evaluación(es) · "
            f"Meta diaria: {minutos_a_texto(self.perfil['objetivo_diario'])}"
        )

        self.campo_objetivo.setValue(
            self.perfil["objetivo_diario"]
        )

        indice_prioridad = self.campo_prioridad.findData(
            self.perfil["prioridad_predeterminada"]
        )
        if indice_prioridad >= 0:
            self.campo_prioridad.setCurrentIndex(
                indice_prioridad
            )

        self.campo_duracion.setValue(
            self.perfil["duracion_predeterminada"]
        )

        self.campo_confirmar.setChecked(confirmar_eliminaciones())
        self.etiqueta_ruta.setText(str(RUTA_BD))

    # ------------------------------------------------------------
    # ACCIONES DE PERFIL
    # ------------------------------------------------------------

    def _notificar_cambio(self):
        if self.al_cambiar is not None:
            self.al_cambiar()

    def abrir_gestion(self):
        dialogo = DialogoGestionPerfiles(self)
        dialogo.exec()

        if dialogo.hubo_cambios:
            self.actualizar()
            self._notificar_cambio()

    def editar_perfil(self):
        if self.perfil is None:
            return

        dialogo = DialogoFormularioPerfil(
            self,
            self.perfil,
        )

        if dialogo.exec() == QDialog.DialogCode.Accepted:
            self.actualizar()
            self._notificar_cambio()

    def guardar_preferencias(self):
        if self.perfil is None:
            return

        try:
            actualizar_perfil(
                self.perfil["id_perfil"],
                objetivo_diario=self.campo_objetivo.value(),
                prioridad_predeterminada=(
                    self.campo_prioridad.currentData()
                ),
                duracion_predeterminada=(
                    self.campo_duracion.value()
                ),
            )

            guardar_configuracion(
                "confirmar_eliminacion",
                "1" if self.campo_confirmar.isChecked() else "0",
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "No se pudieron guardar las preferencias",
                str(error),
            )
            return

        QMessageBox.information(
            self,
            "Preferencias guardadas",
            "La configuración del perfil se actualizó correctamente.",
        )

        self.actualizar()
        self._notificar_cambio()

    # ------------------------------------------------------------
    # EXPORTACIONES
    # ------------------------------------------------------------

    def exportar_actividades(self):
        perfil = obtener_perfil_activo()
        sugerido = (
            f"actividades_{_nombre_archivo_seguro(perfil['nombre'])}.csv"
            if perfil else "actividades.csv"
        )

        ruta, _ = QFileDialog.getSaveFileName(
            self,
            "Exportar actividades",
            sugerido,
            "Archivos CSV (*.csv)",
            options=QFileDialog.Option.DontUseNativeDialog,
        )

        if not ruta:
            return

        if not ruta.lower().endswith(".csv"):
            ruta += ".csv"

        actividades = obtener_actividades()

        try:
            with open(
                ruta,
                "w",
                newline="",
                encoding="utf-8-sig",
            ) as archivo:
                escritor = csv.writer(
                    archivo,
                    delimiter=";",
                )

                escritor.writerow([
                    "ID",
                    "Título",
                    "Descripción",
                    "Prioridad",
                    "Estado",
                    "Fecha límite",
                    "Duración (min)",
                    "Fecha de creación",
                    "Fecha de finalización",
                ])

                for actividad in actividades:
                    escritor.writerow([
                        actividad["id_actividad"],
                        actividad["titulo"],
                        actividad["descripcion"] or "",
                        actividad["prioridad"],
                        actividad["estado"],
                        actividad["fecha_limite"] or "",
                        actividad["duracion_minutos"] or "",
                        actividad["fecha_creacion"] or "",
                        actividad["fecha_completado"] or "",
                    ])

        except OSError as error:
            QMessageBox.critical(
                self,
                "No se pudo exportar",
                str(error),
            )
            return

        QMessageBox.information(
            self,
            "Exportación completada",
            f"Se exportaron {len(actividades)} actividades.",
        )

    def exportar_bitacora(self):
        perfil = obtener_perfil_activo()
        sugerido = (
            f"bitacora_{_nombre_archivo_seguro(perfil['nombre'])}.csv"
            if perfil else "bitacora.csv"
        )

        ruta, _ = QFileDialog.getSaveFileName(
            self,
            "Exportar bitácora",
            sugerido,
            "Archivos CSV (*.csv)",
            options=QFileDialog.Option.DontUseNativeDialog,
        )

        if not ruta:
            return

        if not ruta.lower().endswith(".csv"):
            ruta += ".csv"

        analisis = obtener_analisis()

        try:
            with open(
                ruta,
                "w",
                newline="",
                encoding="utf-8-sig",
            ) as archivo:
                escritor = csv.writer(
                    archivo,
                    delimiter=";",
                )

                escritor.writerow([
                    "Análisis",
                    "Fecha",
                    "Regla",
                    "Nombre de la regla",
                    "Recomendación",
                ])

                for registro in analisis:
                    recomendaciones = (
                        obtener_recomendaciones_analisis(
                            registro["id_analisis"]
                        )
                    )

                    if not recomendaciones:
                        escritor.writerow([
                            registro["id_analisis"],
                            registro["fecha_analisis"],
                            "",
                            "",
                            "",
                        ])
                        continue

                    for recomendacion in recomendaciones:
                        escritor.writerow([
                            registro["id_analisis"],
                            registro["fecha_analisis"],
                            recomendacion["id_regla"],
                            recomendacion["nombre_regla"],
                            recomendacion["texto_recomendacion"],
                        ])

        except OSError as error:
            QMessageBox.critical(
                self,
                "No se pudo exportar",
                str(error),
            )
            return

        QMessageBox.information(
            self,
            "Exportación completada",
            f"Se exportaron {len(analisis)} evaluaciones.",
        )

    def crear_respaldo(self):
        marca = datetime.now().strftime("%Y%m%d_%H%M%S")
        sugerido = f"sistema_experto_{marca}.db"

        ruta, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar copia de seguridad",
            sugerido,
            "Base de datos SQLite (*.db)",
            options=QFileDialog.Option.DontUseNativeDialog,
        )

        if not ruta:
            return

        if not ruta.lower().endswith(".db"):
            ruta += ".db"

        try:
            shutil.copy2(RUTA_BD, ruta)
        except OSError as error:
            QMessageBox.critical(
                self,
                "No se pudo crear la copia",
                str(error),
            )
            return

        QMessageBox.information(
            self,
            "Copia creada",
            "La copia de seguridad se guardó correctamente.",
        )