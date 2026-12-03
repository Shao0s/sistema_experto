-- ============================================================================
-- Sistema Experto de Productividad
-- Diseño de la base de datos (SQLite)
--
-- Tablas: perfiles, configuracion, actividades, analisis, hechos_analisis,
--         recomendaciones, analisis_actividades
-- ============================================================================

PRAGMA foreign_keys = ON;


-- ----------------------------------------------------------------------------
-- 1. PERFILES DE USUARIO
-- Cada perfil conserva sus propias actividades, análisis y preferencias.
-- ----------------------------------------------------------------------------
CREATE TABLE perfiles (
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
                             CHECK (fecha_creacion GLOB
                                    '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9][0-9]:[0-9][0-9]:[0-9][0-9]')
);


-- ----------------------------------------------------------------------------
-- 2. CONFIGURACION
-- Preferencias generales de la aplicación (perfil activo, confirmaciones...).
-- ----------------------------------------------------------------------------
CREATE TABLE configuracion (
    clave TEXT PRIMARY KEY
          CHECK (TRIM(clave) <> ''),

    valor TEXT NOT NULL
);


-- ----------------------------------------------------------------------------
-- 3. ACTIVIDADES
-- Tareas del usuario: titulo, descripcion, fecha de creacion, fecha limite,
-- prioridad, estado y duracion. Cada actividad pertenece a un perfil.
-- ----------------------------------------------------------------------------
CREATE TABLE actividades (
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

    es_urgente       INTEGER NOT NULL
                     CHECK (es_urgente IN (0, 1)),

    es_importante    INTEGER NOT NULL
                     CHECK (es_importante IN (0, 1)),

    estado           TEXT    NOT NULL DEFAULT 'pendiente'
                     CHECK (estado IN ('pendiente', 'en_proceso', 'completada', 'cancelada')),

    duracion_minutos INTEGER
                     CHECK (duracion_minutos IS NULL OR duracion_minutos > 0),

    -- La fecha limite no puede ser anterior al dia en que se registro la actividad.
    CHECK (fecha_limite IS NULL OR fecha_limite >= date(fecha_creacion)),

    -- Evita registrar dos veces la misma actividad en un mismo perfil.
    UNIQUE (id_perfil, titulo, fecha_limite),

    FOREIGN KEY (id_perfil) REFERENCES perfiles (id_perfil)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE INDEX idx_actividades_perfil       ON actividades (id_perfil);
CREATE INDEX idx_actividades_estado       ON actividades (estado);
CREATE INDEX idx_actividades_prioridad    ON actividades (prioridad);
CREATE INDEX idx_actividades_fecha_limite ON actividades (fecha_limite);


-- ----------------------------------------------------------------------------
-- 4. ANALISIS
-- Un registro por cada ejecucion del sistema experto.
-- ----------------------------------------------------------------------------
CREATE TABLE analisis (
    id_analisis    INTEGER PRIMARY KEY AUTOINCREMENT,

    id_perfil      INTEGER NOT NULL DEFAULT 1,

    fecha_analisis TEXT    NOT NULL
                   DEFAULT (datetime('now', 'localtime'))
                   CHECK (fecha_analisis GLOB
                          '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9] [0-9][0-9]:[0-9][0-9]:[0-9][0-9]'),

    FOREIGN KEY (id_perfil) REFERENCES perfiles (id_perfil)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE INDEX idx_analisis_perfil ON analisis (id_perfil);
CREATE INDEX idx_analisis_fecha  ON analisis (fecha_analisis);


-- ----------------------------------------------------------------------------
-- 5. HECHOS_ANALISIS
-- Hechos usados y generados en cada analisis: nombre, valor y origen.
-- ----------------------------------------------------------------------------
CREATE TABLE hechos_analisis (
    id_hecho     INTEGER PRIMARY KEY AUTOINCREMENT,

    id_analisis  INTEGER NOT NULL,

    nombre_hecho TEXT    NOT NULL
                 CHECK (TRIM(nombre_hecho) <> ''),

    -- Los hechos del motor son booleanos: 0 = falso, 1 = verdadero.
    valor        INTEGER NOT NULL
                 CHECK (valor IN (0, 1)),

    origen       TEXT    NOT NULL
                 CHECK (origen IN ('inicial', 'inferido')),

    -- Un mismo hecho no puede aparecer dos veces dentro del mismo analisis.
    UNIQUE (id_analisis, nombre_hecho),

    FOREIGN KEY (id_analisis) REFERENCES analisis (id_analisis)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE INDEX idx_hechos_nombre ON hechos_analisis (nombre_hecho);
CREATE INDEX idx_hechos_origen ON hechos_analisis (origen);


-- ----------------------------------------------------------------------------
-- 6. RECOMENDACIONES
-- Recomendaciones generadas en cada analisis y la regla que las origino.
-- ----------------------------------------------------------------------------
CREATE TABLE recomendaciones (
    id_recomendacion    INTEGER PRIMARY KEY AUTOINCREMENT,

    id_analisis         INTEGER NOT NULL,

    -- Identificador de la regla del motor de inferencia (R1, R2, ... R18).
    id_regla            TEXT    NOT NULL
                        CHECK (id_regla GLOB 'R[1-9]' OR id_regla GLOB 'R[1-9][0-9]'),

    nombre_regla        TEXT    NOT NULL
                        CHECK (TRIM(nombre_regla) <> ''),

    texto_recomendacion TEXT    NOT NULL
                        CHECK (TRIM(texto_recomendacion) <> ''),

    -- Cada regla se activa una sola vez por analisis, por lo que no puede
    -- generar dos recomendaciones en la misma ejecucion.
    UNIQUE (id_analisis, id_regla),

    FOREIGN KEY (id_analisis) REFERENCES analisis (id_analisis)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE INDEX idx_recomendaciones_regla ON recomendaciones (id_regla);


-- ----------------------------------------------------------------------------
-- 7. ANALISIS_ACTIVIDADES
-- Relacion entre los analisis realizados y las actividades evaluadas.
-- ----------------------------------------------------------------------------
CREATE TABLE analisis_actividades (
    id_analisis   INTEGER NOT NULL,
    id_actividad  INTEGER NOT NULL,

    PRIMARY KEY (id_analisis, id_actividad),

    FOREIGN KEY (id_analisis) REFERENCES analisis (id_analisis)
        ON UPDATE CASCADE
        ON DELETE CASCADE,

    FOREIGN KEY (id_actividad) REFERENCES actividades (id_actividad)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE INDEX idx_analisis_actividades_actividad ON analisis_actividades (id_actividad);
