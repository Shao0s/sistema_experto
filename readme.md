# Sistema Experto de Productividad Personal

Sistema experto basado en reglas para diagnosticar hábitos de productividad y generar recomendaciones personalizadas mediante encadenamiento hacia adelante (forward chaining). Incluye interfaz de consola, interfaz gráfica (PyQt6) y persistencia en SQLite.

---

## Tabla de Contenidos

- [Visión General](#visión-general)
- [Arquitectura del Sistema](#arquitectura-del-sistema)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Base de Conocimiento](#base-de-conocimiento)
- [Motor de Inferencia](#motor-de-inferencia)
- [Base de Datos](#base-de-datos)
- [Interfaces de Usuario](#interfaces-de-usuario)
- [Instalación y Ejecución](#instalación-y-ejecución)
- [Pruebas](#pruebas)
- [Extensibilidad](#extensibilidad)

---

## Visión General

El sistema evalúa la productividad personal mediante un cuestionario de 18 preguntas que alimentan una base de hechos inicial. Un motor de inferencia aplica 18 reglas de producción organizadas en 6 áreas temáticas para generar recomendaciones personalizadas. Los resultados se persisten en SQLite para histórico y análisis.

**Características principales:**

- **Motor de inferencia** con encadenamiento hacia adelante y detección de punto fijo
- **18 reglas de producción** en 6 áreas: Priorización, Organización, Gestión del tiempo, Concentración, Fatiga y descanso, Seguimiento
- **Persistencia completa** en SQLite con migraciones automáticas
- **Dos interfaces**: Consola (CLI) y Gráfica (PyQt6)
- **Sistema de perfiles** para múltiples usuarios con actividades, evaluaciones y preferencias independientes
- **Suite de pruebas** automatizadas para el motor de inferencia
- **Interfaz gráfica completa** con 6 secciones: Plan del día, Actividades, Bitácora, Estadísticas, Configuración, Información

---

## Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                      INTERFACES                                 │
│  ┌──────────────────┐         ┌────────────────────────────┐   │
│  │   CLI (main.py)  │         │   PyQt6 (interfaz/)        │   │
│  │  - Cuestionario  │         │  - Plan del día (Dashboard)│   │
│  │  - Resultados    │         │  - Actividades (CRUD)      │   │
│  └────────┬─────────┘         │  - Bitácora (evaluaciones) │   │
└───────────┼───────────────────│  - Estadísticas (gráficos) │   │
            │                   │  - Configuración (perfiles,│   │
            ▼                   │    exportación, backups)   │   │
┌───────────────────────────────│  - Información (guía, KB)  │   │
│                      NÚCLEO   └──────────────┬─────────────┘   │
│  ┌────────────────────┐  ┌──────────────────┼──────────────┐  │
│  │  Conocimiento      │  │  Motor Inferencia│  Perfiles/    │  │
│  │  - preguntas.py    │  │  - motor_        │  Estilos      │  │
│  │  - hechos.py       │  │    inferencia.py │  - perfiles.py│  │
│  │  - reglas.py (18)  │  │  - Forward Chain │  - estilos/   │  │
│  │  - analisis.py     │  │  - Punto fijo    │    __init__.py│  │
│  │  - areas.py        │  └──────────────────┘    tema.qss    │  │
│  └────────────────────┘                              ▲       │
└──────────────────────────────────────────────────────┼───────┘
            │                                          │
            ▼                                          │
┌─────────────────────────────────────────────────────────────────┐
│                      PERSISTENCIA                               │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  SQLite (base_datos/)                                    │   │
│  │  - conexión.py (inicialización, migraciones, pool)       │   │
│  │  - BD.py (operaciones CRUD, perfiles, actividades,       │   │
│  │     análisis, exportación CSV, backups)                  │   │
│  │  - esquema.sql (DDL: 7 tablas + índices + FKs + CHECKs)  │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Estructura del Proyecto

```
sistema_experto/
├── main.py                          # Punto de entrada CLI
├── test_qa.py                       # Placeholder para pruebas QA
├── create_test.py                   # Placeholder para generación de tests
├── README.md                        # (Este archivo)
├── QA_MEJORAS.md                    # Plan de mejoras de calidad
├── .gitignore
│
├── conocimiento/
│   ├── __init__.py
│   ├── preguntas.py                 # 18 preguntas del cuestionario
│   ├── hechos.py                    # Construcción de hechos iniciales
│   ├── analisis.py                  # Ejecución y guardado de análisis
│   └── areas.py                     # Áreas temáticas y agrupación
│
├── motor_inferencia/
│   ├── __init__.py
│   ├── reglas.py                    # 18 reglas de producción
│   └── motor_inferencia.py          # Forward chaining engine
│
├── base_datos/
│   ├── __init__.py
│   ├── conexion.py                  # Inicialización, migraciones, pool
│   ├── BD.py                        # Operaciones de alto nivel (CRUD)
│   └── esquema.sql                  # DDL de las 7 tablas
│
├── interfaz/
│   ├── __init__.py
│   ├── main.py                      # Entry point PyQt6
│   ├── ventana_principal.py         # Ventana principal con navegación
│   ├── interfaz.py                  # Interfaz legacy Tkinter (referencia)
│   ├── perfiles.py                  # Componentes compartidos de perfiles
│   ├── estilos/
│   │   ├── __init__.py              # cargar_tema() con rutas resueltas
│   │   ├── tema.qss                 # Hoja de estilos Qt (índigo/turquesa)
│   │   ├── chevron_abajo.png        # Flecha desplegable abajo
│   │   └── chevron_arriba.png       # Flecha desplegable arriba
│   └── paginas/
│       ├── __init__.py
│       ├── dashboard.py             # Plan del día + recomendación + progreso
│       ├── actividades.py           # Formulario registro actividades
│       ├── bitacora.py              # Cuestionario + historial evaluaciones
│       ├── estadisticas.py          # Gráficos + distribuciones + meta diaria
│       ├── configuracion.py         # Perfil, preferencias, export, backup
│       └── informacion.py           # Guía interfaz + explicación KB
│
└── pruebas/
    ├── __init__.py
    └── prueba_motor.py              # 7 pruebas automatizadas del motor
```

---

## Base de Conocimiento

### Preguntas del Cuestionario (`conocimiento/preguntas.py`)

18 preguntas mapeadas a hechos booleanos. El usuario responde **S** (sí/verdadero), **N** (no/falso) o **Enter** (desconocido/null).

| ID | Hecho | Pregunta |
|----|-------|----------|
| 1 | `tiene_dificultades_priorizacion` | ¿Tienes dificultades para decidir qué actividades debes realizar primero? |
| 2 | `planifica_actividades_diarias` | ¿Planificas diariamente las actividades que necesitas realizar? |
| 3 | `divide_tareas_grandes` | ¿Divides las tareas grandes en actividades más pequeñas? |
| 4 | `tiene_objetivos_definidos` | ¿Tienes objetivos claros y definidos para tus actividades? |
| 5 | `desconoce_uso_tiempo` | ¿Desconoces cuánto tiempo dedicas a tus diferentes actividades? |
| 6 | `estima_incorrectamente_duracion` | ¿Calculas incorrectamente cuánto tiempo necesitas para completar tus tareas? |
| 7 | `posponer_actividades_afecta_cumplimiento` | ¿Posponer actividades afecta el cumplimiento de tus tareas? |
| 8 | `sufre_interrupciones_frecuentes` | ¿Sufres interrupciones frecuentes mientras realizas tus actividades? |
| 9 | `se_distrae_facilmente` | ¿Te distraes fácilmente mientras trabajas o estudias? |
| 10 | `tiene_dificultades_concentracion` | ¿Tienes dificultades para mantener la concentración? |
| 11 | `experimenta_fatiga_mental` | ¿Experimentas fatiga mental durante tu jornada? |
| 12 | `trabaja_sin_pausas_suficientes` | ¿Trabajas durante periodos prolongados sin realizar suficientes pausas? |
| 13 | `disminuye_rendimiento_jornada` | ¿Disminuye tu rendimiento conforme avanza la jornada? |
| 14 | `revisa_cumplimiento_actividades` | ¿Revisas al final del día qué actividades completaste y cuáles quedaron pendientes? |
| 15 | `incumple_planificacion_frecuentemente` | ¿Incumples frecuentemente las actividades que habías planificado? |
| 16 | `ajusta_planificacion_ante_imprevistos` | ¿Ajustas tu planificación cuando surgen imprevistos? |

### Hechos Iniciales (`conocimiento/hechos.py`)

```python
def obtener_hechos_iniciales(respuestas_usuario=None):
    """
    Construye la base de hechos iniciales a partir de las respuestas.
    Los hechos sin respuesta (None) NO se agregan a la base de conocimiento.
    """
```

**Diseño clave**: Los hechos desconocidos se omiten (no se asumen falsos), permitiendo que el motor solo active reglas cuando tiene evidencia suficiente.

---

### Análisis del Sistema Experto (`conocimiento/analisis.py`)

Nueva capa que separa la lógica de ejecución del motor de la persistencia:

```python
def ejecutar_analisis(respuestas):
    """Ejecuta el motor de inferencia a partir de las respuestas."""
    hechos_iniciales = obtener_hechos_iniciales(respuestas)
    hechos_finales, activadas, recomendaciones = evaluar_sistema_experto(
        hechos_iniciales, REGLAS
    )
    return hechos_iniciales, hechos_finales, activadas, recomendaciones

def guardar_analisis(respuestas, id_perfil=None, relacionar_actividades=True):
    """
    Ejecuta el sistema experto y guarda el resultado en la base de datos.
    Devuelve dict con: id_analisis, hechos_iniciales, hechos_finales,
    reglas_activadas, recomendaciones
    """
```

---

### Áreas Temáticas (`conocimiento/areas.py`)

```python
AREAS = [
    ("Priorización", ["R1", "R2"]),
    ("Organización", ["R3", "R4", "R5"]),
    ("Gestión del tiempo", ["R6", "R7", "R8"]),
    ("Concentración", ["R9", "R10", "R11"]),
    ("Fatiga y descanso", ["R12", "R13", "R14", "R15"]),
    ("Seguimiento", ["R16", "R17", "R18"]),
]

def agrupar_recomendaciones(recomendaciones):
    """Agrupa por área conservando orden de AREAS."""
```

---

### Reglas de Producción (`motor_inferencia/reglas.py`)

18 reglas organizadas en 6 áreas temáticas. Cada regla tiene:
- `id`: Identificador único (R1–R18)
- `nombre`: Nombre descriptivo
- `condiciones`: Diccionario `hecho: valor_esperado`
- `conclusiones`: Hechos nuevos que genera al activarse
- `recomendacion`: Texto de recomendación para el usuario

#### Área A1: Priorización (2 reglas)
| Regla | Condiciones | Conclusiones | Recomendación |
|-------|-------------|--------------|---------------|
| R1 | `tiene_multiples_tareas`, `existen_tareas_urgentes_e_importantes`, `tiene_dificultades_priorizacion` | `requiere_priorizacion` | Organiza tus tareas según urgencia e importancia |
| R2 | `requiere_priorizacion` | `requiere_matriz_eisenhower` | Usa la matriz de Eisenhower (hacer, programar, delegar, eliminar) |

#### Área A2: Organización (3 reglas)
| Regla | Condiciones | Conclusiones | Recomendación |
|-------|-------------|--------------|---------------|
| R3 | `planifica_actividades_diarias == False` | `requiere_planificacion` | Establece planificación diaria |
| R4 | `divide_tareas_grandes == False` | `requiere_division_tareas` | Divide tareas grandes en actividades pequeñas |
| R5 | `tiene_objetivos_definidos == False` | `requiere_definicion_objetivos` | Define objetivos claros y específicos |

#### Área A3: Gestión del Tiempo (3 reglas)
| Regla | Condiciones | Conclusiones | Recomendación |
|-------|-------------|--------------|---------------|
| R6 | `desconoce_uso_tiempo` | `requiere_registro_tiempo` | Registra tiempo dedicado a cada actividad |
| R7 | `estima_incorrectamente_duracion` | `requiere_mejor_estimacion` | Estima duración considerando complejidad y margen |
| R8 | `posponer_actividades_afecta_cumplimiento` | `requiere_control_procrastinacion` | Divide actividades pospuestas en acciones pequeñas |

#### Área A4: Concentración (3 reglas)
| Regla | Condiciones | Conclusiones | Recomendación |
|-------|-------------|--------------|---------------|
| R9 | `sufre_interrupciones_frecuentes` | `requiere_control_distracciones` | Reduce interrupciones, desactiva notificaciones |
| R10 | `se_distrae_facilmente` | `requiere_tecnicas_concentracion` | Usa técnicas de concentración, una tarea a la vez |
| R11 | `tiene_dificultades_concentracion` | `requiere_tecnicas_concentracion` | Establece periodos de trabajo enfocado |

#### Área A5: Fatiga y Descanso (4 reglas)
| Regla | Condiciones | Conclusiones | Recomendación |
|-------|-------------|--------------|---------------|
| R12 | `experimenta_fatiga_mental` | `requiere_descansos` | Incorpora descansos para recuperación mental |
| R13 | `trabaja_sin_pausas_suficientes` | `requiere_descansos` | Programa pausas periódicas |
| R14 | `experimenta_fatiga_mental` + `trabaja_sin_pausas_suficientes` | `requiere_tecnica_pomodoro` | Prueba Pomodoro: 25 min trabajo / 5 min descanso |
| R15 | `disminuye_rendimiento_jornada` | `requiere_descansos` | Alterna tareas exigentes con menor demanda |

#### Área A6: Seguimiento (3 reglas)
| Regla | Condiciones | Conclusiones | Recomendación |
|-------|-------------|--------------|---------------|
| R16 | `revisa_cumplimiento_actividades == False` | `requiere_evaluacion_diaria` | Revisa actividades completadas y pendientes al final del día |
| R17 | `incumple_planificacion_frecuentemente` | `requiere_ajuste_planificacion` | Identifica causas de incumplimiento y reorganiza |
| R18 | `ajusta_planificacion_ante_imprevistos == False` | `requiere_ajuste_planificacion` | Reserva tiempo para ajustar planificación ante imprevistos |

**Encadenamiento**: R1 → R2 (la conclusión de R1 activa R2). R14 requiere dos condiciones simultáneas.

---

## Motor de Inferencia

### Algoritmo: Forward Chaining con Punto Fijo

`motor_inferencia/motor_inferencia.py` implementa encadenamiento hacia adelante iterativo:

```python
def evaluar_sistema_experto(hechos_iniciales, base_reglas):
    """
    Ejecuta las reglas aplicables hasta alcanzar un punto fijo.
    Retorna: (hechos_finales, reglas_activadas, recomendaciones)
    """
    hechos = hechos_iniciales.copy()
    reglas_activadas = []
    recomendaciones = []
    reglas_ejecutadas = set()
    hubo_inferencia = True

    while hubo_inferencia:
        hubo_inferencia = False
        for regla in base_reglas:
            if regla["id"] in reglas_ejecutadas:
                continue
            condiciones_cumplidas = all(
                nombre_hecho in hechos and hechos[nombre_hecho] == valor_esperado
                for nombre_hecho, valor_esperado in regla["condiciones"].items()
            )
            if not condiciones_cumplidas:
                continue
            # Activar regla
            reglas_ejecutadas.add(regla["id"])
            reglas_activadas.append(regla["id"])
            recomendaciones.append({...})
            for nombre_hecho, valor in regla["conclusiones"].items():
                if nombre_hecho not in hechos:
                    hechos[nombre_hecho] = valor
                    hubo_inferencia = True
    return hechos, reglas_activadas, recomendaciones
```

**Propiedades:**
- **Idempotencia**: Una regla se ejecuta máximo una vez por análisis
- **Conservación**: Los hechos iniciales nunca se modifican (copia defensiva)
- **Punto fijo**: Itera hasta que ninguna regla nueva genera hechos
- **Hechos desconocidos**: Ausencia de hecho ≠ False (evita activaciones espurias)

---

## Base de Datos

### Esquema (`base_datos/esquema.sql`)

7 tablas con integridad referencial completa:

| Tabla | Propósito | Claves |
|-------|-----------|--------|
| `perfiles` | Usuarios con preferencias | PK `id_perfil` |
| `configuracion` | Preferencias globales (perfil activo, confirmaciones) | PK `clave` |
| `actividades` | Tareas del usuario | PK `id_actividad`, FK `id_perfil` |
| `analisis` | Ejecuciones del sistema experto | PK `id_analisis`, FK `id_perfil` |
| `hechos_analisis` | Hechos por análisis (iniciales/inferidos) | PK `id_hecho`, FK `id_analisis`, UNIQUE(`id_analisis`, `nombre_hecho`) |
| `recomendaciones` | Recomendaciones generadas por regla | PK `id_recomendacion`, FK `id_analisis`, UNIQUE(`id_analisis`, `id_regla`) |
| `analisis_actividades` | Relación N:M análisis-actividades | PK(`id_analisis`, `id_actividad`) |

**Migraciones automáticas** (`conexion.py`): Al conectar, verifica esquema y aplica migraciones (agregar columnas, reconstruir `actividades`, índices).

### Operaciones Principales (`base_datos/BD.py`)

```python
# Perfiles
registrar_perfil(nombre, tipo_perfil, objetivo_diario, prioridad_predeterminada, duracion_predeterminada)
obtener_perfiles(), obtener_perfil_activo(), establecer_perfil_activo(id_perfil)
contar_actividades_perfil(), contar_analisis_perfil(), eliminar_perfil()

# Actividades
registrar_actividad(titulo, prioridad, descripcion, fecha_limite, duracion_minutos, estado)
obtener_actividades(estado, id_perfil), actualizar_actividad(), eliminar_actividad()

# Análisis experto
registrar_analisis(id_perfil)
registrar_hechos(id_analisis, hechos, origen="inicial|inferido")
registrar_recomendacion(id_analisis, id_regla, nombre_regla, texto)
relacionar_actividad_analisis(id_analisis, id_actividad)
obtener_analisis(id_perfil), obtener_hechos_analisis(), obtener_recomendaciones_analisis()

# Exportación y respaldo
exportar_actividades_csv(), exportar_bitacora_csv(), crear_respaldo_db()
```

---

## Interfaces de Usuario

### 1. Interfaz de Consola (`main.py`)

```bash
python main.py
```

Flujo:
1. Cuestionario interactivo (18 preguntas, S/N/Enter)
2. Ejecución del motor de inferencia
3. Guardado automático en SQLite
4. Visualización: hechos iniciales, reglas activadas, recomendaciones, base de hechos final

---

### 2. Interfaz Gráfica PyQt6 (`interfaz/main.py`)

```bash
python -m interfaz.main
# o desde raíz: python interfaz/main.py
```

**Arquitectura:**
- `VentanaPrincipal`: QMainWindow con sidebar + QStackedWidget (6 páginas)
- Navegación lateral con 6 secciones + panel de perfil clicable
- `recargar_todo()`: Refresca sidebar y todas las páginas tras cambios de perfil

**Secciones implementadas:**

| Sección | Clave | Funcionalidad |
|---------|-------|---------------|
| **Plan del día** | PD | Dashboard: indicadores, recomendación experto, próximas actividades (top 5), progreso global + meta diaria |
| **Actividades** | AC | Formulario completo CRUD: título, prioridad, fecha límite, duración, estado, descripción |
| **Bitácora** | BI | Cuestionario guiado (18 preguntas), historial de evaluaciones, detalle con recomendaciones agrupadas por área |
| **Estadísticas** | ES | Gráfico 7 días (creadas vs completadas), distribución estado/prioridad, cumplimiento, horas, vencidas, meta diaria |
| **Configuración** | CO | Gestión perfiles (crear/editar/cambiar/eliminar), preferencias (meta, prioridad, duración), exportar CSV (actividades/bitácora), backup BD |
| **Información** | IN | Guía de uso, explicación motor experto (3 pasos), áreas de conocimiento, detalles técnicos, consejos |

**Componentes compartidos (`interfaz/perfiles.py`):**
- `PanelPerfil`: Widget clicable en sidebar para cambiar perfil
- `DialogoFormularioPerfil`: Crear/editar perfil
- `DialogoGestionPerfiles`: Lista completa con acciones
- Utilidades: `iniciales_perfil()`, `color_perfil()`, `minutos_a_texto()`

**Estilos (`interfaz/estilos/tema.qss`):**
- Tema índigo/turquesa/blanco/gris con:
  - Sidebar oscura (#1E194B) con acento turquesa (#2DD4BF)
  - Tarjetas blancas con bordes sutiles, hover states
  - Botones: principal (turquesa), secundario (índigo), peligro (rojo)
  - Combobox/DateEdit/SpinBox con flechas SVG (chevron_abajo/arriba.png)
  - ListWidget estilizado para historial/perfiles
  - Scrollbars personalizadas, paneles específicos por sección
  - Variables de ruta resueltas via `__DIR_ESTILOS__` en `estilos/__init__.py`

**Dependencias**: `PyQt6`

---

### 3. Interfaz Legacy Tkinter (`interfaz/interfaz.py`)

Versión anterior en Tkinter mantenida como referencia. Incluye:
- 3 pantallas: Bienvenida, Cuestionario, Resultados
- Navegación por teclado (S/N/O/Backspace)
- Agrupación de recomendaciones por área temática
- Resultado demo hardcodeado (`_RESULTADO_DEMO`)

---

## Instalación y Ejecución

### Requisitos

- Python 3.10+
- PyQt6 (para interfaz gráfica)

```bash
# Crear entorno virtual
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/macOS

# Instalar dependencias
pip install PyQt6
```

### Ejecución

```bash
# Interfaz de consola (CLI)
python main.py

# Interfaz gráfica (PyQt6)
python -m interfaz.main
# o
python interfaz/main.py

# Ejecutar pruebas del motor
python -m pruebas.prueba_motor
```

---

## Pruebas

### Suite de Pruebas del Motor (`pruebas/prueba_motor.py`)

7 pruebas automatizadas que validan el comportamiento del motor de inferencia:

| Prueba | Descripción |
|--------|-------------|
| `probar_encadenamiento` | R1 genera hecho que activa R2 |
| `probar_hechos_desconocidos` | Hechos ausentes no se interpretan como False |
| `probar_ausencia_de_reglas` | Sin hechos iniciales → sin activaciones |
| `probar_las_18_reglas` | Escenario completo activa todas las 18 reglas |
| `probar_reglas_individualmente` | Cada regla se activa con sus condiciones exactas |
| `probar_condiciones_no_cumplidas` | Condiciones falsas no activan reglas |
| `probar_integridad_hechos_iniciales` | Motor no muta hechos de entrada |

```bash
python -m pruebas.prueba_motor
# Salida esperada:
# PRUEBA 1: Encadenamiento R1 -> R2: CORRECTA
# PRUEBA 2: Manejo de hechos desconocidos: CORRECTA
# PRUEBA 3: Ausencia de hechos iniciales: CORRECTA
# PRUEBA 4: Activación de las 18 reglas: CORRECTA
# PRUEBA 5: Activación individual de las 18 reglas: CORRECTA
# PRUEBA 6: Condiciones no cumplidas: CORRECTA
# PRUEBA 7: Integridad de los hechos iniciales: CORRECTA
# Todas las pruebas finalizaron correctamente.
```

---

## Extensibilidad

### Agregar Nuevas Reglas

1. Editar `motor_inferencia/reglas.py`:
```python
{
    "id": "R19",
    "nombre": "Nueva regla",
    "condiciones": {"hecho_existente": True},
    "conclusiones": {"nuevo_hecho": True},
    "recomendacion": "Texto de recomendación",
}
```

2. Agregar pregunta si requiere nuevo hecho inicial en `conocimiento/preguntas.py`

3. Registrar en `conocimiento/areas.py` en la tupla `AREAS` correspondiente

4. Ejecutar pruebas para verificar integración

### Agregar Nueva Área Temática

1. Definir reglas con IDs secuenciales
2. Añadir tupla `(nombre_area, ["R...", "R..."])` a `AREAS` en `areas.py`
3. Considerar panel dedicado en Dashboard/Estadísticas

### Migraciones de Base de Datos

El sistema aplica migraciones automáticas al conectar (`conexion.py:_asegurar_esquema`):
- Crea tablas si no existen
- Detecta esquema anterior y migra (agrega columnas, reconstruye `actividades`)
- Sembrado de datos iniciales (perfil por defecto, configuración)

Para migraciones manuales, editar `esquema.sql` y agregar lógica en `_migrar_esquema_anterior`.

---

## Licencia

Proyecto educativo / uso personal.