
"""Componentes compartidos para los perfiles de usuario."""

import sqlite3

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QFrame,
    QLabel,
    QLineEdit,
    QComboBox,
    QSpinBox,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
)

from base_datos.BD import (
    TIPOS_PERFIL,
    actualizar_perfil,
    contar_actividades_perfil,
    contar_analisis_perfil,
    eliminar_perfil,
    establecer_perfil_activo,
    obtener_id_perfil_activo,
    obtener_perfil,
    obtener_perfiles,
    registrar_perfil,
)


COLORES_PERFIL = (
    "#2DD4BF",
    "#818CF8",
    "#F472B6",
    "#FBBF24",
    "#34D399",
    "#60A5FA",
)


def iniciales_perfil(nombre):
    """Devuelve las iniciales visibles de un nombre."""

    partes = [
        parte for parte in (nombre or "").strip().split()
        if parte
    ]

    if not partes:
        return "U"

    if len(partes) == 1:
        return partes[0][:2].upper()

    return (partes[0][0] + partes[-1][0]).upper()


def color_perfil(perfil):
    """Devuelve un color estable para el avatar de un perfil."""

    id_perfil = (perfil or {}).get("id_perfil", 1)

    return COLORES_PERFIL[(int(id_perfil) - 1) % len(COLORES_PERFIL)]


def minutos_a_texto(minutos):
    """Convierte una cantidad de minutos a un texto legible."""

    if not minutos:
        return "Sin meta"

    horas, resto = divmod(int(minutos), 60)

    if horas and resto:
        return f"{horas} h {resto} min"

    if horas:
        return f"{horas} h"

    return f"{resto} min"


class PanelPerfil(QFrame):
    """Panel clicable que muestra el perfil activo."""

    clicked = pyqtSignal()

    def __init__(self, perfil=None, parent=None):
        super().__init__(parent)

        self.setObjectName("panel_perfil")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("Gestionar perfiles de usuario")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(9, 8, 9, 8)
        layout.setSpacing(9)

        self.avatar = QLabel("U")
        self.avatar.setObjectName("avatar_usuario")
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)

        informacion = QVBoxLayout()
        informacion.setSpacing(2)

        self.nombre = QLabel("Usuario")
        self.nombre.setObjectName("nombre_usuario")

        self.tipo = QLabel("Perfil personal")
        self.tipo.setObjectName("subtitulo_usuario")

        informacion.addWidget(self.nombre)
        informacion.addWidget(self.tipo)

        layout.addWidget(self.avatar)
        layout.addLayout(informacion, 1)

        if perfil is not None:
            self.actualizar(perfil)

    def actualizar(self, perfil):
        """Actualiza la información mostrada del perfil."""

        if perfil is None:
            return

        color = color_perfil(perfil)

        self.avatar.setText(iniciales_perfil(perfil["nombre"]))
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

        self.nombre.setText(perfil["nombre"])
        self.tipo.setText(f"{perfil['tipo_perfil']} · Cambiar")

    def mousePressEvent(self, evento):
        if evento.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

        super().mousePressEvent(evento)


class DialogoFormularioPerfil(QDialog):
    """Formulario para crear o editar un perfil."""

    def __init__(self, parent=None, perfil=None):
        super().__init__(parent)

        self.perfil = perfil
        self.id_perfil = (
            perfil["id_perfil"] if perfil is not None else None
        )

        titulo = "Editar perfil" if perfil else "Nuevo perfil"

        self.setObjectName("dialogo_editar")
        self.setWindowTitle(titulo)
        self.setModal(True)
        self.setMinimumWidth(460)

        contenedor = QVBoxLayout(self)
        contenedor.setContentsMargins(28, 24, 28, 24)
        contenedor.setSpacing(14)

        etiqueta_titulo = QLabel(titulo)
        etiqueta_titulo.setObjectName("titulo_dialogo")

        etiqueta_subtitulo = QLabel(
            "Cada perfil conserva sus propias actividades, "
            "análisis y preferencias."
        )
        etiqueta_subtitulo.setObjectName("subtitulo_dialogo")
        etiqueta_subtitulo.setWordWrap(True)

        contenedor.addWidget(etiqueta_titulo)
        contenedor.addWidget(etiqueta_subtitulo)

        formulario = QFormLayout()
        formulario.setHorizontalSpacing(18)
        formulario.setVerticalSpacing(12)
        formulario.setLabelAlignment(
            Qt.AlignmentFlag.AlignLeft
        )

        self.campo_nombre = QLineEdit()
        self.campo_nombre.setPlaceholderText(
            "Ej. Ana, Trabajo, Universidad..."
        )
        self.campo_nombre.setMinimumHeight(38)

        self.campo_tipo = QComboBox()
        self.campo_tipo.addItems(list(TIPOS_PERFIL))
        self.campo_tipo.setMinimumHeight(38)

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

        campos = [
            ("Nombre:", self.campo_nombre),
            ("Tipo de perfil:", self.campo_tipo),
            ("Meta diaria:", self.campo_objetivo),
            ("Prioridad habitual:", self.campo_prioridad),
            ("Duración habitual:", self.campo_duracion),
        ]

        for texto, campo in campos:
            etiqueta = QLabel(texto)
            etiqueta.setObjectName("etiqueta_formulario")
            formulario.addRow(etiqueta, campo)

        contenedor.addLayout(formulario)

        acciones = QHBoxLayout()
        acciones.addStretch()
        acciones.setSpacing(10)

        boton_cancelar = QPushButton("Cancelar")
        boton_cancelar.setObjectName("boton_cancelar_dialogo")
        boton_cancelar.clicked.connect(self.reject)

        boton_guardar = QPushButton(
            "Guardar cambios" if perfil else "Crear perfil"
        )
        boton_guardar.setObjectName("boton_guardar_dialogo")
        boton_guardar.clicked.connect(self.guardar)

        acciones.addWidget(boton_cancelar)
        acciones.addWidget(boton_guardar)

        contenedor.addLayout(acciones)

        self._cargar_datos()

    def _cargar_datos(self):
        if self.perfil is None:
            self.campo_objetivo.setValue(120)
            self.campo_prioridad.setCurrentIndex(
                self.campo_prioridad.findData("media")
            )
            self.campo_duracion.setValue(30)
            return

        self.campo_nombre.setText(self.perfil["nombre"])

        indice_tipo = self.campo_tipo.findText(
            self.perfil["tipo_perfil"]
        )
        if indice_tipo >= 0:
            self.campo_tipo.setCurrentIndex(indice_tipo)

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

    def datos_formulario(self):
        return {
            "nombre": self.campo_nombre.text().strip(),
            "tipo_perfil": self.campo_tipo.currentText(),
            "objetivo_diario": self.campo_objetivo.value(),
            "prioridad_predeterminada": (
                self.campo_prioridad.currentData()
            ),
            "duracion_predeterminada": (
                self.campo_duracion.value()
            ),
        }

    def guardar(self):
        datos = self.datos_formulario()

        if not datos["nombre"]:
            QMessageBox.warning(
                self,
                "Dato obligatorio",
                "Escribe un nombre para el perfil.",
            )
            return

        try:
            if self.perfil is None:
                self.id_perfil = registrar_perfil(**datos)
            else:
                actualizar_perfil(
                    self.perfil["id_perfil"],
                    **datos,
                )
                self.id_perfil = self.perfil["id_perfil"]

        except (sqlite3.Error, ValueError) as error:
            QMessageBox.critical(
                self,
                "No se pudo guardar el perfil",
                str(error),
            )
            return

        self.accept()


class DialogoGestionPerfiles(QDialog):
    """Ventana para crear, editar, cambiar y eliminar perfiles."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.hubo_cambios = False
        self.perfil_activo_cambiado = False

        self.setObjectName("dialogo_editar")
        self.setWindowTitle("Perfiles de usuario")
        self.setModal(True)
        self.setMinimumSize(520, 500)

        contenedor = QVBoxLayout(self)
        contenedor.setContentsMargins(28, 24, 28, 24)
        contenedor.setSpacing(14)

        titulo = QLabel("Perfiles de usuario")
        titulo.setObjectName("titulo_dialogo")

        subtitulo = QLabel(
            "Cada perfil conserva sus propias actividades, "
            "análisis y preferencias. Elige el que quieras usar."
        )
        subtitulo.setObjectName("subtitulo_dialogo")
        subtitulo.setWordWrap(True)

        contenedor.addWidget(titulo)
        contenedor.addWidget(subtitulo)

        self.lista = QListWidget()
        self.lista.setObjectName("lista_perfiles")
        self.lista.setAlternatingRowColors(False)
        self.lista.itemDoubleClicked.connect(
            lambda _item: self.cambiar_activo()
        )
        self.lista.currentItemChanged.connect(
            self._actualizar_botones
        )

        contenedor.addWidget(self.lista, 1)

        self.etiqueta_estado = QLabel("")
        self.etiqueta_estado.setObjectName("detalle_actividad")
        contenedor.addWidget(self.etiqueta_estado)

        acciones_superiores = QHBoxLayout()
        acciones_superiores.setSpacing(8)

        self.boton_usar = QPushButton("Usar este perfil")
        self.boton_usar.setObjectName("accion_principal")
        self.boton_usar.clicked.connect(self.cambiar_activo)

        self.boton_editar = QPushButton("Editar")
        self.boton_editar.setObjectName("boton_secundario")
        self.boton_editar.clicked.connect(self.editar_perfil)

        acciones_superiores.addWidget(self.boton_usar)
        acciones_superiores.addWidget(self.boton_editar)
        acciones_superiores.addStretch()

        acciones_inferiores = QHBoxLayout()
        acciones_inferiores.setSpacing(8)

        boton_nuevo = QPushButton("+ Nuevo perfil")
        boton_nuevo.setObjectName("boton_secundario")
        boton_nuevo.clicked.connect(self.nuevo_perfil)

        self.boton_eliminar = QPushButton("Eliminar")
        self.boton_eliminar.setObjectName("boton_peligro")
        self.boton_eliminar.clicked.connect(self.eliminar_seleccionado)

        boton_cerrar = QPushButton("Cerrar")
        boton_cerrar.setObjectName("boton_cancelar_dialogo")
        boton_cerrar.clicked.connect(self.reject)

        acciones_inferiores.addWidget(boton_nuevo)
        acciones_inferiores.addWidget(self.boton_eliminar)
        acciones_inferiores.addStretch()
        acciones_inferiores.addWidget(boton_cerrar)

        contenedor.addLayout(acciones_superiores)
        contenedor.addLayout(acciones_inferiores)

        self.cargar_perfiles()

    def cargar_perfiles(self, seleccionar=None):
        """Recarga la lista de perfiles."""

        id_activo = obtener_id_perfil_activo()

        if seleccionar is None:
            item_actual = self.lista.currentItem()
            if item_actual is not None:
                seleccionar = item_actual.data(
                    Qt.ItemDataRole.UserRole
                )

        self.lista.clear()

        for perfil in obtener_perfiles():
            marca = "  ·  activo" if perfil["id_perfil"] == id_activo else ""
            item = QListWidgetItem(
                f"{perfil['nombre']}  ·  {perfil['tipo_perfil']}{marca}"
            )
            item.setData(
                Qt.ItemDataRole.UserRole,
                perfil["id_perfil"],
            )
            self.lista.addItem(item)

        if self.lista.count():
            indice = 0

            if seleccionar is not None:
                for posicion in range(self.lista.count()):
                    item = self.lista.item(posicion)
                    if item.data(Qt.ItemDataRole.UserRole) == seleccionar:
                        indice = posicion
                        break
            else:
                for posicion in range(self.lista.count()):
                    item = self.lista.item(posicion)
                    if item.data(Qt.ItemDataRole.UserRole) == id_activo:
                        indice = posicion
                        break

            self.lista.setCurrentRow(indice)

        self.etiqueta_estado.setText(
            f"Perfil activo: {obtener_perfil(id_activo)['nombre']}"
        )

        self._actualizar_botones()

    def _id_seleccionado(self):
        item = self.lista.currentItem()

        if item is None:
            return None

        return item.data(Qt.ItemDataRole.UserRole)

    def _actualizar_botones(self, *_args):
        hay_seleccion = self._id_seleccionado() is not None

        self.boton_usar.setEnabled(hay_seleccion)
        self.boton_editar.setEnabled(hay_seleccion)
        self.boton_eliminar.setEnabled(
            hay_seleccion and self.lista.count() > 1
        )

    def cambiar_activo(self):
        id_perfil = self._id_seleccionado()

        if id_perfil is None:
            return

        if id_perfil == obtener_id_perfil_activo():
            self.accept()
            return

        if establecer_perfil_activo(id_perfil):
            self.hubo_cambios = True
            self.perfil_activo_cambiado = True
            self.accept()

    def editar_perfil(self):
        id_perfil = self._id_seleccionado()

        if id_perfil is None:
            return

        perfil = obtener_perfil(id_perfil)

        if perfil is None:
            return

        dialogo = DialogoFormularioPerfil(self, perfil)

        if dialogo.exec() == QDialog.DialogCode.Accepted:
            self.hubo_cambios = True
            self.cargar_perfiles(id_perfil)

    def nuevo_perfil(self):
        dialogo = DialogoFormularioPerfil(self)

        if dialogo.exec() != QDialog.DialogCode.Accepted:
            return

        self.hubo_cambios = True
        self.cargar_perfiles(dialogo.id_perfil)

        respuesta = QMessageBox.question(
            self,
            "Perfil creado",
            "¿Quieres usar este perfil ahora?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )

        if respuesta == QMessageBox.StandardButton.Yes:
            establecer_perfil_activo(dialogo.id_perfil)
            self.perfil_activo_cambiado = True
            self.accept()

    def eliminar_seleccionado(self):
        id_perfil = self._id_seleccionado()

        if id_perfil is None:
            return

        perfil = obtener_perfil(id_perfil)

        if perfil is None:
            return

        if self.lista.count() <= 1:
            QMessageBox.information(
                self,
                "Perfil necesario",
                "Debe existir al menos un perfil en la aplicación.",
            )
            return

        actividades = contar_actividades_perfil(id_perfil)
        analisis = contar_analisis_perfil(id_perfil)

        respuesta = QMessageBox.question(
            self,
            "Eliminar perfil",
            (
                f"¿Eliminar el perfil «{perfil['nombre']}»?\n\n"
                f"Se eliminarán también {actividades} actividad(es) "
                f"y {analisis} análisis. Esta acción no se puede deshacer."
            ),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if respuesta != QMessageBox.StandardButton.Yes:
            return

        era_activo = id_perfil == obtener_id_perfil_activo()

        if eliminar_perfil(id_perfil):
            self.hubo_cambios = True
            self.perfil_activo_cambiado = (
                self.perfil_activo_cambiado or era_activo
            )
            self.cargar_perfiles()
        else:
            QMessageBox.warning(
                self,
                "No se pudo eliminar",
                "El perfil no se pudo eliminar.",
            )
