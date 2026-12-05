"""Base de conocimiento: reglas de producción del sistema experto."""

REGLAS = [
    # A1. PRIORIZACIÓN
    {
        "id": "R1",
        "nombre": "Detección de necesidad de priorización",
        "condiciones": {
            "tiene_multiples_tareas": True,
            "existen_tareas_urgentes_e_importantes": True,
            "tiene_dificultades_priorizacion": True,
        },
        "conclusiones": {"requiere_priorizacion": True},
        "recomendacion": (
            "Acción: reúne tus tareas pendientes en una sola lista. Marca cada "
            "una según su urgencia e importancia y comienza por la que sea "
            "urgente e importante. No empieces una tarea nueva hasta definir "
            "qué ocurrirá con la que tiene mayor prioridad. "
            "Objetivo: evitar que varias tareas compitan por tu atención."
        ),
    },
    {
        "id": "R2",
        "nombre": "Aplicación de la matriz de Eisenhower",
        "condiciones": {"requiere_priorizacion": True},
        "conclusiones": {"requiere_matriz_eisenhower": True},
        "recomendacion": (
            "Acción: clasifica cada pendiente en cuatro grupos: (1) urgente e "
            "importante: hazlo primero; (2) importante, pero no urgente: "
            "asigna fecha y hora; (3) urgente, pero poco importante: delégalo "
            "si es posible o limita el tiempo que le dedicarás; (4) ni urgente "
            "ni importante: elimínalo o déjalo al final. Revisa la clasificación "
            "al comenzar cada jornada."
        ),
    },

    # A2. ORGANIZACIÓN
    {
        "id": "R3",
        "nombre": "Planificación de actividades",
        "condiciones": {"planifica_actividades_diarias": False},
        "conclusiones": {"requiere_planificacion": True},
        "recomendacion": (
            "Acción: antes de iniciar tu jornada, escribe las actividades que "
            "necesitas completar. Elige tres prioridades principales, ordénalas "
            "y asigna a cada una un horario realista. Deja un espacio libre "
            "para imprevistos y consulta la lista durante el día."
        ),
    },
    {
        "id": "R4",
        "nombre": "División de tareas",
        "condiciones": {"divide_tareas_grandes": False},
        "conclusiones": {"requiere_division_tareas": True},
        "recomendacion": (
            "Acción: toma la tarea más extensa que tengas pendiente y "
            "descompónla en pasos que puedas terminar en aproximadamente "
            "15 a 30 minutos. Escribe cada paso como una acción verificable, "
            "por ejemplo: buscar información, elaborar un esquema y redactar "
            "un apartado. Empieza por el primer paso, no por toda la tarea."
        ),
    },
    {
        "id": "R5",
        "nombre": "Definición de objetivos",
        "condiciones": {"tiene_objetivos_definidos": False},
        "conclusiones": {"requiere_definicion_objetivos": True},
        "recomendacion": (
            "Acción: convierte tu actividad principal en un objetivo concreto. "
            "Describe qué resultado debes obtener, cómo comprobarás que está "
            "terminado y cuál es su fecha límite. Evita objetivos vagos como "
            "'avanzar en el trabajo'; utiliza resultados observables, como "
            "'terminar el apartado de metodología y revisarlo'."
        ),
    },

    # A3. GESTIÓN DEL TIEMPO
    {
        "id": "R6",
        "nombre": "Registro del tiempo",
        "condiciones": {"desconoce_uso_tiempo": True},
        "conclusiones": {"requiere_registro_tiempo": True},
        "recomendacion": (
            "Acción: durante los próximos tres días, registra la hora de "
            "inicio, la hora de término y la actividad realizada. Anota también "
            "las interrupciones. Al finalizar cada día, compara el tiempo "
            "estimado con el real e identifica en qué tipo de actividad se "
            "concentran las diferencias. Usa esos datos para ajustar tu agenda."
        ),
    },
    {
        "id": "R7",
        "nombre": "Mejora de estimación de duración",
        "condiciones": {"estima_incorrectamente_duracion": True},
        "conclusiones": {"requiere_mejor_estimacion": True},
        "recomendacion": (
            "Acción: antes de iniciar una tarea, estima cuánto tardarás y "
            "anótalo. Divide el trabajo en pasos, calcula la duración de cada "
            "uno y agrega un margen del 20 por ciento para revisiones o "
            "imprevistos. Al terminar, registra el tiempo real y utiliza esa "
            "comparación para estimar tareas similares."
        ),
    },
    {
        "id": "R8",
        "nombre": "Control de procrastinación",
        "condiciones": {"posponer_actividades_afecta_cumplimiento": True},
        "conclusiones": {"requiere_control_procrastinacion": True},
        "recomendacion": (
            "Acción: identifica una actividad que hayas estado posponiendo y "
            "define el primer paso que puedas completar en menos de 10 minutos. "
            "Retira lo que te distraiga, inicia ese paso y trabaja durante "
            "25 minutos sin cambiar de actividad. Al terminar, registra el "
            "avance y decide cuál será el siguiente paso. Si la pospones por "
            "ser demasiado extensa, divídela antes de volver a programarla."
        ),
    },

    # A4. CONCENTRACIÓN
    {
        "id": "R9",
        "nombre": "Control de interrupciones",
        "condiciones": {"sufre_interrupciones_frecuentes": True},
        "conclusiones": {"requiere_control_distracciones": True},
        "recomendacion": (
            "Acción: identifica qué te interrumpe con mayor frecuencia. Antes "
            "de comenzar una tarea, silencia notificaciones no esenciales, "
            "cierra pestañas ajenas al trabajo y comunica que necesitas un "
            "periodo sin interrupciones. Programa un bloque inicial de "
            "25 minutos y revisa mensajes al terminar, salvo emergencias."
        ),
    },
    {
        "id": "R10",
        "nombre": "Técnicas de concentración",
        "condiciones": {"se_distrae_facilmente": True},
        "conclusiones": {"requiere_tecnicas_concentracion": True},
        "recomendacion": (
            "Acción: antes de cada bloque de trabajo, escribe una sola tarea "
            "y el resultado que quieres alcanzar. Mantén visible únicamente "
            "el material necesario, trabaja 25 minutos en esa tarea y anota "
            "las ideas pendientes en una lista para atenderlas después. "
            "Al finalizar, toma 5 minutos para descansar."
        ),
    },
    {
        "id": "R11",
        "nombre": "Mejora del enfoque",
        "condiciones": {"tiene_dificultades_concentracion": True},
        "conclusiones": {"requiere_tecnicas_concentracion": True},
        "recomendacion": (
            "Acción: evita alternar entre varias actividades. Selecciona una "
            "tarea, prepara los recursos que necesitas y establece un bloque "
            "de concentración de 20 a 25 minutos. Si pierdes el hilo, anota "
            "qué te distrajo y retoma desde el último paso completado. "
            "Aumenta la duración gradualmente si el bloque resulta manejable."
        ),
    },

    # A5. FATIGA Y DESCANSO
    {
        "id": "R12",
        "nombre": "Detección de fatiga mental",
        "condiciones": {"experimenta_fatiga_mental": True},
        "conclusiones": {"requiere_descansos": True},
        "recomendacion": (
            "Acción: cuando notes cansancio mental, detén brevemente la tarea, "
            "aléjate de la pantalla y realiza una pausa de 5 a 10 minutos. "
            "Después, retoma con una actividad de menor exigencia si todavía "
            "te cuesta concentrarte. Evita compensar la fatiga extendiendo "
            "la jornada sin descanso."
        ),
    },
    {
        "id": "R13",
        "nombre": "Pausas durante la jornada",
        "condiciones": {"trabaja_sin_pausas_suficientes": True},
        "conclusiones": {"requiere_descansos": True},
        "recomendacion": (
            "Acción: programa una pausa breve después de cada bloque de "
            "trabajo de 25 a 50 minutos. Levántate, cambia de postura, toma "
            "agua o descansa la vista durante 5 minutos. Coloca un recordatorio "
            "si sueles olvidar las pausas y evita utilizar todo el descanso "
            "para continuar trabajando."
        ),
    },
    {
        "id": "R14",
        "nombre": "Aplicación de la técnica Pomodoro",
        "condiciones": {
            "experimenta_fatiga_mental": True,
            "trabaja_sin_pausas_suficientes": True,
        },
        "conclusiones": {"requiere_tecnica_pomodoro": True},
        "recomendacion": (
            "Acción: prueba tres ciclos Pomodoro: trabaja 25 minutos en una "
            "sola actividad y descansa 5 minutos al terminar cada ciclo. "
            "Después de los tres ciclos, realiza una pausa más larga de "
            "15 a 20 minutos. Si 25 minutos te resultan excesivos, comienza "
            "con bloques de 15 minutos y ajústalos según tu respuesta."
        ),
    },
    {
        "id": "R15",
        "nombre": "Distribución de actividades",
        "condiciones": {"disminuye_rendimiento_jornada": True},
        "conclusiones": {"requiere_descansos": True},
        "recomendacion": (
            "Acción: coloca las tareas que requieren mayor concentración en "
            "el periodo del día en que normalmente tienes más energía. "
            "Alterna después con actividades rutinarias o de menor exigencia. "
            "Registra durante varios días cuándo disminuye tu rendimiento "
            "y ajusta los horarios con base en ese patrón."
        ),
    },

    # A6. SEGUIMIENTO
    {
        "id": "R16",
        "nombre": "Evaluación diaria",
        "condiciones": {"revisa_cumplimiento_actividades": False},
        "conclusiones": {"requiere_evaluacion_diaria": True},
        "recomendacion": (
            "Acción: reserva 5 minutos al final de cada jornada para revisar "
            "tu lista. Marca las actividades terminadas, identifica cuáles "
            "siguen pendientes y anota por qué no se completaron. Reprograma "
            "cada pendiente con una fecha y un horario concretos, en lugar "
            "de trasladarlo automáticamente al día siguiente."
        ),
    },
    {
        "id": "R17",
        "nombre": "Ajuste por incumplimiento",
        "condiciones": {"incumple_planificacion_frecuentemente": True},
        "conclusiones": {"requiere_ajuste_planificacion": True},
        "recomendacion": (
            "Acción: revisa las últimas actividades que no lograste completar "
            "y clasifica la causa: tiempo insuficiente, prioridad incorrecta, "
            "interrupciones o tarea demasiado extensa. Corrige la causa "
            "principal: reduce la cantidad de tareas programadas, divide las "
            "extensas o reserva bloques sin interrupciones. No llenes de nuevo "
            "el horario hasta dejar margen para imprevistos."
        ),
    },
    {
        "id": "R18",
        "nombre": "Adaptación ante imprevistos",
        "condiciones": {"ajusta_planificacion_ante_imprevistos": False},
        "conclusiones": {"requiere_ajuste_planificacion": True},
        "recomendacion": (
            "Acción: reserva diariamente un bloque de 20 a 30 minutos para "
            "imprevistos. Si surge una nueva actividad, evalúa su urgencia e "
            "importancia antes de cambiar tu agenda. Si debe atenderse, mueve "
            "una tarea de prioridad menor y asígnale un nuevo horario; evita "
            "acumular actividades en el mismo periodo."
        ),
    },
]
