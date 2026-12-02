# Plan de Mejoras de Calidad (QA) - Sistema Experto de Productividad

Documento técnico que identifica deuda técnica, brechas de testing, riesgos de arquitectura y propone un plan de acción priorizado para elevar la calidad del sistema.

---

## 1. Resumen Ejecutivo

| Métrica | Estado Actual | Objetivo |
|---------|---------------|----------|
| Cobertura de tests (motor) | ~85% (7 pruebas unitarias) | ≥95% + property-based |
| Cobertura de tests (BD) | 0% | ≥80% |
| Cobertura de tests (interfaz) | 0% | Smoke tests + E2E críticos |
| Análisis estático | Ninguno | mypy strict + ruff |
| CI/CD | Ausente | GitHub Actions obligatorio |
| Documentación API | Parcial (docstrings) | Completa + ejemplos |
| Manejo de errores | Básico (try/except genérico) | Tipado, logging, recovery |
| Seguridad | Sin validación de entrada SQL | Parametrización completa + sanitización |
| **Funcionalidad UI** | **6/6 secciones implementadas** | **Completa** |

**✅ COMPLETADO (desde versión anterior):**
- Bitácora (cuestionario + historial + detalle agrupado)
- Estadísticas (gráficos 7 días, distribuciones, meta diaria)
- Configuración (perfiles CRUD, preferencias, export CSV, backup BD)
- Información (guía, explicación KB, detalles técnicos)
- Sistema de perfiles completo con PanelPerfil en sidebar
- Separación lógica análisis en `conocimiento/analisis.py`
- Agrupación por áreas en `conocimiento/areas.py`
- Tema QSS completo con recursos resueltos

---

## 2. Hallazgos por Componente

### 2.1 Motor de Inferencia (`motor_inferencia/`)

#### Fortalezas
- Algoritmo correcto de forward chaining con punto fijo
- Inmutabilidad de hechos de entrada (copia defensiva)
- Manejo correcto de hechos desconocidos (ausencia ≠ False)
- Prevención de re-ejecución de reglas (`reglas_ejecutadas` set)
- Suite de 7 pruebas que cubren casos principales

#### Debilidades Críticas

| ID | Problema | Impacto | Esfuerzo |
|----|----------|---------|----------|
| MI-01 | **Sin tipado estático** - funciones sin type hints | Refactorings riesgosos, bugs de tipo en runtime | Bajo |
| MI-02 | **Reglas como dicts sin validación** - typos en claves no detectados | Reglas rotas silenciosamente | Medio |
| MI-03 | **No hay test de regresión por performance** - O(n²) en reglas × iteraciones | Degradación silenciosa con + reglas | Bajo |
| MI-04 | **Falta property-based testing** - solo casos happy-path | Edge cases no cubiertos (ciclos, contradicciones) | Medio |
| MI-05 | **`reglas.py` hardcodeado** - no separa datos de lógica | Dificulta versiones, A/B testing, carga externa | Medio |

#### Acciones Recomendadas

```python
# MI-01: Tipado estricto
from typing import TypedDict

class Condicion(TypedDict):
    nombre_hecho: str
    valor_esperado: bool

class Regla(TypedDict):
    id: str
    nombre: str
    condiciones: dict[str, bool]
    conclusiones: dict[str, bool]
    recomendacion: str

def evaluar_sistema_experto(
    hechos_iniciales: dict[str, bool],
    base_reglas: list[Regla]
) -> tuple[dict[str, bool], list[str], list[dict[str, str]]]: ...
```

```python
# MI-02: Validación de esquema de reglas (pydantic o dataclass + validator)
from pydantic import BaseModel, field_validator

class ReglaModel(BaseModel):
    id: str
    nombre: str
    condiciones: dict[str, bool]
    conclusiones: dict[str, bool]
    recomendacion: str

    @field_validator("id")
    @classmethod
    def validar_id(cls, v: str) -> str:
        if not re.match(r"^R\d+$", v):
            raise ValueError("ID debe ser R + número")
        return v
```

```python
# MI-04: Property-based testing con hypothesis
from hypothesis import given, strategies as st

@given(st.dictionaries(st.text(min_size=1), st.booleans()))
def test_motor_idempotente(hechos_aleatorios):
    # Ejecutar dos veces debe dar mismo resultado
    r1 = evaluar_sistema_experto(hechos_aleatorios, REGLAS)
    r2 = evaluar_sistema_experto(hechos_aleatorios, REGLAS)
    assert r1 == r2
```

---

### 2.2 Base de Conocimiento (`conocimiento/`)

#### Hallazgos

| ID | Problema | Impacto |
|----|----------|---------|
| BC-01 | **Preguntas y reglas desacopladas** - no hay trazabilidad automática | Cambios en preguntas rompen reglas sin detectar |
| BC-02 | **Hechos "mágicos" en reglas** - `tiene_multiples_tareas`, `existen_tareas_urgentes_e_importantes` no están en preguntas | Reglas inactivables desde CLI (requieren hechos previos) |
| BC-03 | **Sin versionado de base de conocimiento** - no hay migraciones de reglas | Imposible reproducir análisis histórico con reglas antiguas |
| BC-04 | **✅ RESUELTO** - Duplicación eliminada, `interfaz/interfaz.py` es legacy |

#### Acciones

1. **Agregar hechos base a preguntas** o documentar que R1/R2 requieren pre-carga manual
2. **Esquema de trazabilidad**: `regla.id → [pregunta.hecho...]` en metadatos
3. **Versionar KB**: `reglas_v1.py`, `reglas_v2.py` + migración de análisis históricos

---

### 2.3 Base de Datos (`base_datos/`)

#### Fortalezas
- Esquema normalizado con FK, CHECK, UNIQUE, índices
- Migraciones automáticas al conectar (`_asegurar_esquema`)
- Row factory `sqlite3.Row` para acceso por nombre
- Validación de tipos en Python antes de INSERT
- **Nuevo**: Exportación CSV (actividades, bitácora) y backup BD

#### Debilidades Críticas

| ID | Problema | Impacto | Esfuerzo |
|----|----------|---------|----------|
| BD-01 | **Sin tests de integración** - 0% cobertura | Cambios en esquema rompen producción | Alto |
| BD-02 | **Conexiones no pooled** - `sqlite3.connect()` por operación | Contención bajo carga, leaks potenciales | Medio |
| BD-03 | **Transacciones implícitas** - `commit()` manual disperso | Inconsistencia si falla a mitad | Medio |
| BD-04 | **SQL raw en BD.py** - sin builder, propenso a typos | Mantenibilidad, inyección si hay concatenación | Medio |
| BD-05 | **Sin migraciones versionadas** - lógica en `_migrar_esquema_anterior` | Imposible rollback, auditoría | Alto |
| BD-06 | **`verificar_base_datos()` solo checkea existencia** - no valida integridad | Datos corruptos no detectados | Bajo |

#### Acciones Recomendadas

```python
# BD-02: Connection pool simple (sqlite3 no nativo, pero patrón)
class ConnectionPool:
    def __init__(self, max_connections: int = 5):
        self._pool: list[sqlite3.Connection] = []
        self._max = max_connections

    def acquire(self) -> sqlite3.Connection:
        if self._pool:
            return self._pool.pop()
        conn = sqlite3.connect(RUTA_BD)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def release(self, conn: sqlite3.Connection):
        if len(self._pool) < self._max:
            self._pool.append(conn)
        else:
            conn.close()
```

```python
# BD-03: Context manager transaccional
from contextlib import contextmanager

@contextmanager
def transaccion():
    conn = obtener_conexion()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

# Uso:
with transaccion() as conn:
    cursor = conn.execute("INSERT INTO analisis (id_perfil) VALUES (?)", (id_perfil,))
    id_analisis = cursor.lastrowid
    registrar_hechos_tx(conn, id_analisis, hechos, "inicial")
```

```python
# BD-05: Migraciones versionadas (estilo Alembic simplificado)
MIGRATIONS = [
    (1, "create_initial_schema", lambda c: c.executescript(ESQUEMA_INICIAL)),
    (2, "add_fecha_completado", lambda c: c.execute("ALTER TABLE actividades ADD COLUMN fecha_completado TEXT")),
    # ...
]

def aplicar_migraciones(conn):
    version_actual = obtener_version_esquema(conn)
    for version, nombre, fn in MIGRATIONS:
        if version > version_actual:
            fn(conn)
            establecer_version_esquema(conn, version)
```

**Tests de integración mínimos (BD-01):**
```python
# tests/test_bd.py
import pytest
from base_datos.BD import *

@pytest.fixture
def bd_memoria():
    # Override RUTA_BD a :memory: para tests
    original = conexion.RUTA_BD
    conexion.RUTA_BD = Path(":memory:")
    asegurar_base_datos()
    yield
    conexion.RUTA_BD = original

def test_crud_perfil(bd_memoria):
    id_p = registrar_perfil("Test", "Personal", 60, "alta", 15)
    perfil = obtener_perfil(id_p)
    assert perfil["nombre"] == "Test"
    assert perfil["objetivo_diario"] == 60

def test_fk_restrict_perfil_con_actividades(bd_memoria):
    id_p = registrar_perfil("Test")
    registrar_actividad("Tarea", "alta", id_perfil=id_p)
    assert eliminar_perfil(id_p) is False  # FK RESTRICT
```

---

### 2.4 Interfaz PyQt6 (`interfaz/`)

#### Fortalezas
- Arquitectura limpia: `VentanaPrincipal` + `QStackedWidget` + 6 páginas funcionales
- Separación de responsabilidades (dashboard, actividades, bitácora, estadísticas, configuración, información)
- QSS externo mantenible (`estilos/tema.qss`) con 900+ líneas bien organizadas
- Manejo de señales/slots correcto
- Diálogos modales con validación
- Componentes reutilizables en `perfiles.py` (PanelPerfil, DialogoFormularioPerfil, DialogoGestionPerfiles)
- Recursos resueltos dinámicamente (`__DIR_ESTILOS__` en `estilos/__init__.py`)

#### Debilidades Críticas

| ID | Problema | Impacto | Esfuerzo |
|----|----------|---------|----------|
| UI-01 | **Sin tests de UI** - 0% cobertura | Regresiones visuales/funcionales indetectables | Alto |
| UI-02 | **Lógica de negocio en widgets** - `Dashboard.cargar_datos()` llama BD directamente | Acoplamiento, imposibilita unit testing | Medio |
| UI-03 | **Operaciones BD en UI thread** - bloquea interfaz en operaciones lentas | Freeze en exportaciones/backups grandes | Medio |
| UI-04 | **Hardcoded strings** - sin i18n | No localizable | Bajo |
| UI-05 | **`interfaz/interfaz.py` legacy** - código muerto confuso | Mantenibilidad, onboarding | Bajo |
| UI-06 | **Sin manejo de errores de red/archivo en exportaciones** | UX pobre si falla disco/permisos | Bajo |

#### Acciones Recomendadas

**UI-02: Separar ViewModel (Patrón MVP/MVVM simplificado)**
```python
# interfaz/viewmodels/dashboard_vm.py
from dataclasses import dataclass
from base_datos.BD import obtener_actividades, obtener_perfil_activo, obtener_analisis, obtener_recomendaciones_analisis

@dataclass
class DashboardData:
    pendientes: int
    completadas: int
    por_vencer: int
    actividades: list[dict]
    progreso_pct: int
    ultima_recomendacion: dict | None
    meta_diaria: dict  # minutos_hoy, meta, pct

class DashboardViewModel:
    def cargar_datos(self) -> DashboardData:
        actividades = obtener_actividades()
        perfil = obtener_perfil_activo()
        analisis = obtener_analisis()
        # ... lógica pura, sin Qt ...
        return DashboardData(...)

# En Dashboard (View):
def actualizar_dashboard(self):
    data = self.viewmodel.cargar_datos()
    self.indicadores["pendientes"].setText(str(data.pendientes))
    # ... solo render ...
```

**UI-01: Tests con pytest-qt**
```python
# tests/test_dashboard.py
from interfaz.paginas.dashboard import Dashboard

def test_dashboard_muestra_actividades(qtbot, monkeypatch):
    monkeypatch.setattr("base_datos.BD.obtener_actividades", lambda: [
        {"id_actividad": 1, "titulo": "Test", "prioridad": "alta",
         "estado": "pendiente", "fecha_limite": None, "duracion_minutos": 30}
    ])
    widget = Dashboard()
    qtbot.addWidget(widget)
    widget.actualizar_dashboard()
    assert widget.indicadores["pendientes"].text() == "1"
```

**UI-03: Operaciones BD en QThread (exportaciones, backups)**
```python
from PyQt6.QtCore import QThread, pyqtSignal

class ExportWorker(QThread):
    finished = pyqtSignal(str)  # ruta archivo
    error = pyqtSignal(str)

    def __init__(self, tipo, ruta):
        super().__init__()
        self.tipo = tipo  # "actividades" | "bitacora" | "backup"
        self.ruta = ruta

    def run(self):
        try:
            if self.tipo == "actividades":
                # ... exportar ...
            elif self.tipo == "backup":
                shutil.copy2(RUTA_BD, self.ruta)
            self.finished.emit(self.ruta)
        except Exception as e:
            self.error.emit(str(e))
```

**UI-05: Eliminar `interfaz/interfaz.py`** (legacy Tkinter) o mover a `legacy/`

---

### 2.5 Interfaz CLI (`main.py`)

| ID | Problema | Acción |
|----|----------|--------|
| CLI-01 | **Sin validación de entrada robusta** - solo S/N/Enter | Añadir `argparse` para flags (--auto, --profile, --output) |
| CLI-02 | **Acoplamiento a BD** - guarda siempre en SQLite | Opción `--no-save` / `--output json` |
| CLI-03 | **Sin tests** | Añadir tests con `unittest.mock` para `input()` |

---

### 2.6 Testing General

#### Estado Actual
```
pruebas/
└── prueba_motor.py      # 7 tests unitarios motor (solo componente testado)
```

#### Brechas

| Capa | Tests Existentes | Tests Necesarios |
|------|------------------|------------------|
| Motor inferencia | 7 unitarios | Property-based, mutation testing |
| Base de datos | 0 | Integración (CRUD, FK, migraciones, transacciones) |
| Conocimiento | 0 | Trazabilidad preguntas↔reglas, versionado |
| CLI | 0 | E2E con mocks, arg parsing |
| PyQt6 UI | 0 | Smoke (pytest-qt), visual regression |
| E2E completo | 0 | CLI → Motor → BD → Verificar persistencia |

#### Estrategia de Testing

```text
┌─────────────────────────────────────────────────────────────┐
│                    PIRÁMIDE DE TESTS                        │
│                                                              │
│           ████████  E2E (1-2)  ████████                      │
│         ████████████  Integración (10-15)  ████████████      │
│       ████████████████  Unitarios (50+)  ████████████████    │
│                                                              │
│   Unitarios: motor, validadores, viewmodels, utils         │
│   Integración: BD, motor+KB, CLI+BD, UI+ViewModel          │
│   E2E: CLI completo, flujo UI crítico (registrar→analizar)  │
└─────────────────────────────────────────────────────────────┘
```

---

### 2.7 Análisis Estático y Calidad de Código

#### Herramientas Ausentes

| Herramienta | Propósito | Configuración Recomendada |
|-------------|-----------|---------------------------|
| **mypy** | Type checking estricto | `strict = true`, `disallow_untyped_defs = true` |
| **ruff** | Linting rápido (reemplaza flake8, isort, black) | `select = ["E", "F", "I", "UP", "B", "C4", "SIM", "T20"]` |
| **bandit** | Security linting | Perfil `medium` |
| **vulture** | Código muerto | Excluir `tests/`, `legacy/` |
| **interrogate** | Docstring coverage | `--fail-under=80` |

#### Configuración `pyproject.toml` Propuesta

```toml
[project]
name = "sistema-experto-productividad"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["PyQt6>=6.6"]

[project.optional-dependencies]
dev = [
    "pytest>=7.4",
    "pytest-qt>=4.2",
    "pytest-cov>=4.1",
    "hypothesis>=6.9",
    "mypy>=1.7",
    "ruff>=0.1",
    "bandit>=1.7",
    "vulture>=2.10",
    "interrogate>=1.5",
    "pre-commit>=3.6",
]

[tool.ruff]
line-length = 100
target-version = "py310"
select = ["E", "F", "I", "UP", "B", "C4", "SIM", "T20", "ARG", "PTH", "ERA", "PL"]
ignore = ["S101", "T201"]  # assert en tests, print en CLI
per-file-ignores = {"tests/*": ["S101", "T201"]}

[tool.mypy]
strict = true
warn_return_any = true
warn_unused_ignores = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
no_implicit_optional = true
python_version = "3.10"
namespace_packages = true
exclude = ["legacy/", ".venv/"]

[tool.bandit]
exclude_dirs = ["tests/", "legacy/", ".venv/"]
skips = ["B101", "B601"]  # assert, shell injection (no shell)

[tool.pytest.ini_options]
asyncio_mode = "auto"
testpaths = ["tests", "pruebas"]
python_files = ["test_*.py", "*_test.py"]
python_functions = ["test_*"]
addopts = "-v --cov=sistema_experto --cov-report=term-missing --cov-fail-under=80"

[tool.coverage.run]
source = ["sistema_experto", "conocimiento", "motor_inferencia", "base_datos", "interfaz"]
omit = ["*/tests/*", "*/pruebas/*", "*/legacy/*"]

[tool.interrogate]
ignore-init-module = false
ignore-init-method = false
ignore-magic = false
ignore-semiprivate = false
ignore-private = false
fail-under = 80
exclude = ["tests/", "pruebas/", "legacy/", "interfaz/interfaz.py"]
```

#### Pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.1.0
    hooks:
      - id: ruff
        args: [--fix, --exit-non-zero-on-fix]
      - id: ruff-format

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.7.0
    hooks:
      - id: mypy
        additional_dependencies: [PyQt6-stubs]

  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.5
    hooks:
      - id: bandit
        args: [-r, ., -x, tests, -x, legacy]

  - repo: https://github.com/jendrikseipp/vulture
    rev: v2.10
    hooks:
      - id: vulture
        args: [--min-confidence, "80", --exclude, "tests,legacy"]

  - repo: https://github.com/econchick/interrogate
    rev: 1.5.0
    hooks:
      - id: interrogate
        args: [--fail-under=80, --ignore-init-module=false]
```

---

### 2.8 CI/CD

#### Pipeline Mínima (GitHub Actions)

```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  lint-and-typecheck:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.10"
          cache: "pip"
      - name: Install deps
        run: |
          pip install -e .[dev]
          pip install PyQt6  # para type stubs
      - name: Ruff
        run: ruff check . --output-format=github
      - name: Ruff format
        run: ruff format --check .
      - name: MyPy
        run: mypy .
      - name: Bandit
        run: bandit -r . -x tests -x legacy -f json -o bandit-report.json || true

  test:
    runs-on: ubuntu-latest
    needs: lint-and-typecheck
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.10"
          cache: "pip"
      - name: Install deps
        run: pip install -e .[dev]
      - name: Run tests
        run: |
          xvfb-run -a pytest -v --cov --cov-report=xml
        env:
          QT_QPA_PLATFORM: offscreen
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage.xml

  build-docs:
    runs-on: ubuntu-latest
    needs: test
    steps:
      - uses: actions/checkout@v4
      - name: Build README check
        run: |
          test -f README.md
          grep -q "Instalación" README.md
          grep -q "Arquitectura" README.md
```

---

### 2.9 Documentación

#### Brechas Actuales

| Documento | Estado | Acción |
|-----------|--------|--------|
| README.md | ✅ Actualizado (este commit) | Mantener actualizado |
| API Reference | ❌ Ausente | Generar con `pdoc` o `sphinx` |
| Guía de contribución | ❌ Ausente | `CONTRIBUTING.md` |
| Changelog | ❌ Ausente | `CHANGELOG.md` (Keep a Changelog) |
| ADR (Architecture Decision Records) | ❌ Ausente | `docs/adr/` para decisiones clave |
| Diagramas arquitectura | ✅ ASCII en README | Mermaid.js en docs o PlantUML |

#### Configuración `pdoc` para API Docs

```bash
pip install pdoc
pdoc -o docs/api sistema_experto conocimiento motor_inferencia base_datos interfaz
```

---

### 2.10 Seguridad y Validación

| ID | Riesgo | Mitigación |
|----|--------|------------|
| SEC-01 | **SQL Injection potencial** - `BD.py` usa f-strings en `actualizar_actividad` | ✅ Ya usa parámetros `?` en casi todo; auditar `asignaciones = ", ".join(f"{campo} = ?" ...)` - seguro porque `campos_permitidos` valida |
| SEC-02 | **Path traversal** - `RUTA_BD` fija, sin input usuario | ✅ Bajo riesgo |
| SEC-03 | **Datos no sanitizados en UI** - `QLineEdit` → BD sin validación longitud | Añadir `maxLength` en campos, validar en ViewModel |
| SEC-04 | **Pickle/deserialización insegura** - No hay | ✅ No aplica |
| SEC-05 | **Logging de datos sensibles** - No hay logging | Implementar `logging` con filtros PII |

---

## 3. Plan de Acción Priorizado (Actualizado)

### Fase 1: Fundaciones (Semana 1-2) - **Crítico**

| Tarea | ID Relacionados | Esfuerzo |
|-------|-----------------|----------|
| Configurar `pyproject.toml` con deps dev, ruff, mypy, pytest | Todas | 2h |
| Configurar pre-commit hooks | Todas | 1h |
| Añadir type hints estrictos a `motor_inferencia/`, `conocimiento/`, `base_datos/BD.py` | MI-01, BD-04 | 8h |
| Corregir errores mypy/ruff existentes | MI-01, BD-04 | 4h |
| Eliminar `interfaz/interfaz.py` (legacy) o mover a `legacy/` | UI-05 | 1h |

### Fase 2: Testing Core (Semana 2-3) - **Alto**

| Tarea | ID Relacionados | Esfuerzo |
|-------|-----------------|----------|
| Tests de integración BD (CRUD, FK, migraciones, transacciones) | BD-01, BD-03, BD-06 | 16h |
| Property-based tests motor (hypothesis) | MI-04 | 8h |
| Tests de trazabilidad preguntas ↔ reglas | BC-01 | 4h |
| Smoke tests PyQt6 (pytest-qt + xvfb) | UI-01 | 8h |
| Configurar GitHub Actions CI | Todas | 4h |

### Fase 3: Arquitectura y Refactor (Semana 3-5) - **Medio**

| Tarea | ID Relacionados | Esfuerzo |
|-------|-----------------|----------|
| Separar ViewModels (MVP) en `interfaz/viewmodels/` | UI-02, UI-03 | 16h |
| Migrar BD a connection pool + context manager transaccional | BD-02, BD-03 | 8h |
| Migraciones versionadas (tabla `schema_version`) | BD-05 | 8h |
| Versionado de base de conocimiento (reglas v1, v2...) | BC-03 | 8h |
| CLI con `argparse` + flags (`--no-save`, `--json`, `--profile`) | CLI-01, CLI-02 | 4h |
| Exportaciones/backups en QThread | UI-03 | 8h |

### Fase 4: Observabilidad y Docs (Continuo)

| Tarea | Esfuerzo |
|-------|----------|
| Logging estructurado (`structlog` o `logging` + JSON) | 4h |
| Métricas básicas (latencia BD, reglas activadas, errores) | 4h |
| API docs con pdoc / sphinx | 4h |
| CONTRIBUTING.md, CHANGELOG.md, ADRs | 4h |

---

## 4. Métricas de Éxito (KPIs)

| Métrica | Baseline | Target 3 meses | Target 6 meses |
|---------|----------|----------------|----------------|
| Cobertura total | ~15% | 70% | 85% |
| Cobertura motor | 85% | 95% | 98% |
| Cobertura BD | 0% | 80% | 90% |
| Cobertura UI | 0% | 40% | 60% |
| MyPy errors | N/A (no config) | 0 (strict) | 0 (strict) |
| Ruff violations | N/A | 0 | 0 |
| Bandit high/medium | N/A | 0 | 0 |
| Tiempo CI | N/A | <5 min | <5 min |
| Bugs regresión/sprint | Desconocido | <2 | <1 |
| Tiempo deploy (manual → auto) | Manual | Auto PR merge | Auto + staging |

---

## 5. Riesgos y Mitigaciones

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Refactor ViewModels rompe UI existente | Alta | Alto | Tests de regresión visual (pytest-qt + screenshots), feature flags |
| Migraciones BD fallan en producción | Media | Crítico | Tests de migración up/down en CI, backup automático pre-migración |
| Type hints revelan bugs latentes | Alta | Medio | Fixear en Fase 1, no bloquear merge si `--ignore-missing-imports` temporal |
| Falta de tiempo para Fase 3 (arquitectura) | Media | Medio | Priorizar ViewModels + QThread exports (valor usuario) |
| Dependencia PyQt6 en CI headless | Baja | Medio | `xvfb-run -a` + `QT_QPA_PLATFORM=offscreen` validado localmente |

---

## 6. Decisiones Arquitectónicas Pendientes (ADRs)

Crear `docs/adr/` con:

1. **ADR-001**: Patrón de presentación (MVP vs MVVM vs MVC) para PyQt6
2. **ADR-002**: Estrategia de migraciones BD (embebidas vs Alembic vs custom)
3. **ADR-003**: Versionado de base de conocimiento (embedded vs external YAML/JSON)
4. **ADR-004**: Testing strategy (pyramid vs honeycomb, property-based adoption)
5. **ADR-005**: Packaging (src-layout vs flat, entry points, versión)

---

## 7. Referencias Rápidas

### Comandos Útiles

```bash
# Desarrollo
pip install -e .[dev]
pre-commit install
pre-commit run --all-files

# Testing
pytest -v --cov --cov-report=term-missing
pytest pruebas/ -v          # Solo motor
pytest tests/ -v            # Tests nuevos (crear carpeta)
xvfb-run -a pytest tests/test_ui.py -v  # UI tests

# Type checking
mypy .
mypy --strict conocimiento/ motor_inferencia/ base_datos/

# Linting
ruff check . --fix
ruff format .

# Security
bandit -r . -x tests -x legacy

# Dead code
vulture . --min-confidence 80 --exclude tests,legacy

# Docstrings
interrogate -v --fail-under=80 .

# Docs API
pdoc -o docs/api sistema_experto conocimiento motor_inferencia base_datos interfaz
```

### Estructura Tests Propuesta

```
tests/
├── unit/
│   ├── test_motor_inferencia.py      # Property-based, edge cases
│   ├── test_hechos.py
│   ├── test_reglas_validacion.py
│   └── test_viewmodels/
│       └── test_dashboard_vm.py
├── integration/
│   ├── test_bd_crud.py
│   ├── test_bd_migraciones.py
│   ├── test_motor_kb_integration.py
│   └── test_cli_e2e.py
├── ui/
│   ├── test_dashboard_smoke.py
│   ├── test_actividades_form.py
│   ├── test_bitacora_evaluacion.py
│   ├── test_estadisticas_graficos.py
│   ├── test_configuracion_perfiles.py
│   └── conftest.py          # qtbot fixture
├── e2e/
│   └── test_full_flow.py
├── conftest.py              # Fixtures globales (bd_memoria, etc.)
└── fixtures/
    └── sample_data.py
```

---

## 8. Conclusión

El sistema ha **completado todas las funcionalidades UI planificadas** (6/6 secciones). La base es sólida: motor de inferencia correcto, esquema BD robusto, arquitectura UI limpia con componentes reutilizables. La deuda técnica principal es **ausencia de testing automatizado, tipado estático y CI/CD**, lo que impide refactorings seguros y entrega continua.

**Próximos pasos inmediatos:**
1. `pyproject.toml` + `pre-commit` + `ruff` + `mypy` (Día 1)
2. Type hints en módulos core (Día 2-3)
3. Tests BD + CI (Semana 1)
4. ViewModels + QThread exports + UI tests (Semana 2-3)

Con esto, el proyecto pasa de "funciona en mi máquina" a "entregable con confianza".