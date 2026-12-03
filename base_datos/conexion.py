
import sqlite3
from pathlib import Path


RUTA_BD = Path(__file__).resolve().parent / "sistema_experto.db"
RUTA_ESQUEMA = Path(__file__).resolve().parent / "esquema.sql"

_esquema_asegurado = False


# ============================================================================
# INICIALIZACIÓN Y MIGRACIONES
# ============================================================================

def _tabla_existe(conexion, nombre):
    fila = conexion.execute("""
        SELECT 1
        FROM sqlite_master
        WHERE type = 'table' AND name = ?
    """, (nombre,)).fetchone()

    return fila is not None


def _columnas(conexion, tabla):
    return {
        fila[1]
        for fila in conexion.execute(f"PRAGMA table_info({tabla})")
    }


def _crear_tablas_nuevas(conexion):
    conexion.executescript("""
        CREATE TABLE IF NOT EXISTS perfiles (
            id_perfil                INTEGER PRIMARY KEY AUTOINCREMENT,

            nombre                   TEXT    NOT NULL
                                     CHECK (TRIM(nombre) <> ''),

            tipo_perfil              TEXT    NOT NULL DEFAULT 'Personal'
                                     CHECK (tipo_perfil IN (
                                         'Personal', 'Estudiante', 'Profesional',
                                         'Emprendedor', 'Otro'
                                     )),

            objetivo_diario          INTEGER NOT NULL DEFAULT 120
                                     CHECK (objetivo_diario BETWEEN 0 AND 1440),

            prioridad_predeterminada TEXT    NOT NULL DEFAULT 'media'
                                     CHECK (prioridad_predeterminada IN ('alta', 'media', 'baja')),

            duracion_predeterminada  INTEGER NOT NULL DEFAULT 30
                                     CHECK (duracion_predeterminada BETWEEN 1 AND 1440),

            fecha_creacion           TEXT    NOT NULL
                                     DEFAULT (datetime('now', 'localtime'))
        );

        CREATE TABLE IF NOT EXISTS configuracion (
            clave TEXT PRIMARY KEY
                  CHECK (TRIM(clave) <> ''),

            valor TEXT NOT NULL
        );
    """)


def _sembrar_datos_iniciales(conexion):
    total_perfiles = conexion.execute(
        "SELECT COUNT(*) FROM perfiles"
    ).fetchone()[0]

    if total_perfiles == 0:
        conexion.execute("""
            INSERT INTO perfiles (
                id_perfil,
                nombre,
                tipo_perfil,
                objetivo_diario,
                prioridad_predeterminada,
                duracion_predeterminada
            )
            VALUES (1, 'Usuario', 'Personal', 120, 'media', 30)
        """)

    tiene_activo = conexion.execute("""
        SELECT 1
        FROM configuracion
        WHERE clave = 'perfil_activo'
    """).fetchone()

    if tiene_activo is None:
        primero = conexion.execute("""
            SELECT id_perfil
            FROM perfiles
            ORDER BY id_perfil
            LIMIT 1
        """).fetchone()

        if primero is not None:
            conexion.execute("""
                INSERT OR REPLACE INTO configuracion (clave, valor)
                VALUES ('perfil_activo', ?)
            """, (str(primero[0]),))

    conexion.execute("""
        INSERT OR IGNORE INTO configuracion (clave, valor)
        VALUES ('confirmar_eliminacion', '1')
    """)


def _reconstruir_actividades(conexion):
    """
    Reconstruye la tabla de actividades para agregar el perfil y la fecha de
    finalización. También cambia la restricción de unicidad para que dos
    perfiles puedan registrar una actividad con el mismo nombre.
    """

    columnas = _columnas(conexion, "actividades")
    tiene_fecha_completado = "fecha_completado" in columnas

    expresion_fecha = (
        "fecha_completado"
        if tiene_fecha_completado
        else "CASE WHEN estado = 'completada' THEN fecha_creacion ELSE NULL END"
    )

    primero = conexion.execute("""
        SELECT id_perfil
        FROM perfiles
        ORDER BY id_perfil
        LIMIT 1
    """).fetchone()

    id_perfil_principal = primero[0] if primero is not None else 1

    # Las sentencias anteriores de la migración pueden haber abierto una
    # transacción. PRAGMA foreign_keys no se aplica dentro de una transacción.
    conexion.commit()
    conexion.execute("PRAGMA foreign_keys = OFF")
    conexion.execute("BEGIN IMMEDIATE")

    try:
        conexion.execute("""
            CREATE TABLE actividades_nueva (
                id_actividad     INTEGER PRIMARY KEY AUTOINCREMENT,

                id_perfil        INTEGER NOT NULL DEFAULT 1,

                titulo           TEXT    NOT NULL
                                 CHECK (TRIM(titulo) <> ''),

                descripcion      TEXT
                                 CHECK (descripcion IS NULL OR TRIM(descripcion) <> ''),

                fecha_creacion   TEXT    NOT NULL
                                 DEFAULT (datetime('now', 'localtime'))
                                 CHECK (fecha_creacion GLOB
                                        '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9][0-9]:[0-9][0-9]:[0-9][0-9]'),

                fecha_limite     TEXT
                                 CHECK (fecha_limite IS NULL OR
                                        fecha_limite GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),

                fecha_completado TEXT
                                 CHECK (fecha_completado IS NULL OR
                                        fecha_completado GLOB
                                        '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9][0-9]:[0-9][0-9]:[0-9][0-9]'),

                prioridad        TEXT    NOT NULL
                                 CHECK (prioridad IN ('alta', 'media', 'baja')),

                estado           TEXT    NOT NULL DEFAULT 'pendiente'
                                 CHECK (estado IN ('pendiente', 'en_proceso', 'completada', 'cancelada')),

                duracion_minutos INTEGER
                                 CHECK (duracion_minutos IS NULL OR duracion_minutos > 0),

                CHECK (fecha_limite IS NULL OR fecha_limite >= date(fecha_creacion)),

                UNIQUE (id_perfil, titulo, fecha_limite),

                FOREIGN KEY (id_perfil) REFERENCES perfiles (id_perfil)
                    ON UPDATE CASCADE
                    ON DELETE RESTRICT
            )
        """)

        conexion.execute(f"""
            INSERT INTO actividades_nueva (
                id_actividad,
                id_perfil,
                titulo,
                descripcion,
                fecha_creacion,
                fecha_limite,
                fecha_completado,
                prioridad,
                estado,
                duracion_minutos
            )
            SELECT
                id_actividad,
                ?,
                titulo,
                descripcion,
                fecha_creacion,
                fecha_limite,
                {expresion_fecha},
                prioridad,
                estado,
                duracion_minutos
            FROM actividades
        """, (id_perfil_principal,))

        conexion.execute("DROP TABLE actividades")
        conexion.execute(
            "ALTER TABLE actividades_nueva RENAME TO actividades"
        )

        conexion.execute(
            "CREATE INDEX idx_actividades_estado "
            "ON actividades (estado)"
        )
        conexion.execute(
            "CREATE INDEX idx_actividades_prioridad "
            "ON actividades (prioridad)"
        )
        conexion.execute(
            "CREATE INDEX idx_actividades_fecha_limite "
            "ON actividades (fecha_limite)"
        )

        problemas = conexion.execute("PRAGMA foreign_key_check").fetchall()

        if problemas:
            raise RuntimeError(
                "La migración de actividades dejó referencias inválidas."
            )

        conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.execute("PRAGMA foreign_keys = ON")


def _migrar_esquema_anterior(conexion):
    _crear_tablas_nuevas(conexion)
    _sembrar_datos_iniciales(conexion)

    columnas_actividades = _columnas(conexion, "actividades")

    if "id_perfil" not in columnas_actividades:
        _reconstruir_actividades(conexion)
    elif "fecha_completado" not in columnas_actividades:
        conexion.execute(
            "ALTER TABLE actividades ADD COLUMN fecha_completado TEXT"
        )
        conexion.execute("""
            UPDATE actividades
            SET fecha_completado = fecha_creacion
            WHERE estado = 'completada' AND fecha_completado IS NULL
        """)

    # Agrega los indicadores de urgencia e importancia a bases existentes.
    # Los registros anteriores quedan inicialmente como False.
    columnas_actividades = _columnas(conexion, "actividades")

    if "es_urgente" not in columnas_actividades:
        conexion.execute("""
            ALTER TABLE actividades
            ADD COLUMN es_urgente INTEGER NOT NULL DEFAULT 0
            CHECK (es_urgente IN (0, 1))
        """)

    if "es_importante" not in columnas_actividades:
        conexion.execute("""
            ALTER TABLE actividades
            ADD COLUMN es_importante INTEGER NOT NULL DEFAULT 0
            CHECK (es_importante IN (0, 1))
        """)

    columnas_analisis = _columnas(conexion, "analisis")

    if "id_perfil" not in columnas_analisis:
        conexion.execute(
            "ALTER TABLE analisis "
            "ADD COLUMN id_perfil INTEGER NOT NULL DEFAULT 1"
        )

    conexion.executescript("""
        CREATE INDEX IF NOT EXISTS idx_actividades_perfil
            ON actividades (id_perfil);
        CREATE INDEX IF NOT EXISTS idx_analisis_perfil
            ON analisis (id_perfil);
    """)


def _asegurar_esquema(conexion):
    if not _tabla_existe(conexion, "actividades"):
        contenido = RUTA_ESQUEMA.read_text(encoding="utf-8")
        conexion.executescript(contenido)
        _sembrar_datos_iniciales(conexion)
        return

    _migrar_esquema_anterior(conexion)


def asegurar_base_datos():
    """Crea la base de datos o aplica las migraciones necesarias."""

    global _esquema_asegurado

    if _esquema_asegurado:
        return

    RUTA_BD.parent.mkdir(parents=True, exist_ok=True)

    conexion = sqlite3.connect(RUTA_BD)

    try:
        conexion.execute("PRAGMA foreign_keys = ON")
        _asegurar_esquema(conexion)
        conexion.commit()
    finally:
        conexion.close()

    _esquema_asegurado = True


def obtener_conexion():
    """Establece una conexión con la base de datos SQLite."""

    asegurar_base_datos()

    conexion = sqlite3.connect(RUTA_BD)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")

    return conexion
