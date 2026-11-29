"""Interfaz gráfica de «El experto del tiempo» (Tkinter)."""

import tkinter as tk
from tkinter import font as tkfont

PREGUNTAS = [
    {
        "hecho": "tiene_dificultades_priorizacion",
        "pregunta": "¿Tienes dificultades para decidir qué actividades debes realizar primero?",
    },
    {
        "hecho": "planifica_actividades_diarias",
        "pregunta": "¿Planificas diariamente las actividades que necesitas realizar?",
    },
    {
        "hecho": "divide_tareas_grandes",
        "pregunta": "¿Divides las tareas grandes en actividades más pequeñas?",
    },
    {
        "hecho": "tiene_objetivos_definidos",
        "pregunta": "¿Tienes objetivos claros y definidos para tus actividades?",
    },
    {
        "hecho": "desconoce_uso_tiempo",
        "pregunta": "¿Desconoces cuánto tiempo dedicas a tus diferentes actividades?",
    },
    {
        "hecho": "estima_incorrectamente_duracion",
        "pregunta": "¿Calculas incorrectamente cuánto tiempo necesitas para completar tus tareas?",
    },
    {
        "hecho": "posponer_actividades_afecta_cumplimiento",
        "pregunta": "¿Posponer actividades afecta el cumplimiento de tus tareas?",
    },
    {
        "hecho": "sufre_interrupciones_frecuentes",
        "pregunta": "¿Sufres interrupciones frecuentes mientras realizas tus actividades?",
    },
    {
        "hecho": "se_distrae_facilmente",
        "pregunta": "¿Te distraes fácilmente mientras trabajas o estudias?",
    },
    {
        "hecho": "tiene_dificultades_concentracion",
        "pregunta": "¿Tienes dificultades para mantener la concentración?",
    },
    {
        "hecho": "experimenta_fatiga_mental",
        "pregunta": "¿Experimentas fatiga mental durante tu jornada?",
    },
    {
        "hecho": "trabaja_sin_pausas_suficientes",
        "pregunta": "¿Trabajas durante periodos prolongados sin realizar suficientes pausas?",
    },
    {
        "hecho": "disminuye_rendimiento_jornada",
        "pregunta": "¿Disminuye tu rendimiento conforme avanza la jornada?",
    },
    {
        "hecho": "revisa_cumplimiento_actividades",
        "pregunta": "¿Revisas al final del día qué actividades completaste y cuáles quedaron pendientes?",
    },
    {
        "hecho": "incumple_planificacion_frecuentemente",
        "pregunta": "¿Incumples frecuentemente las actividades que habías planificado?",
    },
    {
        "hecho": "ajusta_planificacion_ante_imprevistos",
        "pregunta": "¿Ajustas tu planificación cuando surgen imprevistos?",
    },
]


BG = "#1F2328"
INK = "#E8ECEF"
MUTED = "#A5AFBA"
LINE = "#3D454E"
BOTON = "#3A4048"
TAMANO_FUENTE = 13

AREAS = [
    ("Priorización", ["R1", "R2"]),
    ("Organización", ["R3", "R4", "R5"]),
    ("Gestión del tiempo", ["R6", "R7", "R8"]),
    ("Concentración", ["R9", "R10", "R11"]),
    ("Fatiga y descanso", ["R12", "R13", "R14", "R15"]),
    ("Seguimiento", ["R16", "R17", "R18"]),
]

_RESULTADO_DEMO = {
    "recomendaciones": [
        {"regla": "R3", "nombre": "Planificación de actividades",
         "texto": "Establece una planificación diaria con las actividades que necesitas completar."},
        {"regla": "R6", "nombre": "Registro del tiempo",
         "texto": "Registra el tiempo que dedicas a cada actividad durante varios días "
                  "para identificar cómo utilizas tu jornada."},
        {"regla": "R9", "nombre": "Control de interrupciones",
         "texto": "Reduce las interrupciones desactivando notificaciones y estableciendo "
                  "periodos de trabajo sin interrupciones."},
        {"regla": "R12", "nombre": "Detección de fatiga mental",
         "texto": "Incorpora descansos durante tu jornada para permitir la recuperación mental."},
        {"regla": "R14", "nombre": "Aplicación de la técnica Pomodoro",
         "texto": "Prueba la técnica Pomodoro: trabaja durante 25 minutos y descansa durante 5 minutos."},
        {"regla": "R16", "nombre": "Evaluación diaria",
         "texto": "Al finalizar el día, revisa las actividades completadas y las que quedaron pendientes."},
    ],
    "reglas_activadas": ["R3", "R6", "R9", "R12", "R14", "R16"],
    "hechos_finales": {
        "planifica_actividades_diarias": False,
        "desconoce_uso_tiempo": True,
        "sufre_interrupciones_frecuentes": True,
        "experimenta_fatiga_mental": True,
        "trabaja_sin_pausas_suficientes": True,
        "revisa_cumplimiento_actividades": False,
        "requiere_planificacion": True,
        "requiere_registro_tiempo": True,
        "requiere_control_distracciones": True,
        "requiere_descansos": True,
        "requiere_tecnica_pomodoro": True,
        "requiere_evaluacion_diaria": True,
    },
}

def obtener_resultados(respuestas):
    d = _RESULTADO_DEMO
    return d["recomendaciones"], d["reglas_activadas"], d["hechos_finales"]

class Boton(tk.Label):

    def __init__(self, master, texto, comando, ancho=12, **kw):
        self._comando = comando
        self._seleccionado = False
        super().__init__(
            master, text=texto, bg=BOTON, fg=INK, width=ancho, padx=12, pady=7, cursor="hand2",
            takefocus=True, highlightthickness=2, highlightbackground=BOTON,
            highlightcolor=INK, **kw,
        )
        self.bind("<Button-1>", lambda _e: self._comando())
        self.bind("<Return>", lambda _e: self._comando())
        self.bind("<space>", lambda _e: self._comando())
        self.bind("<FocusIn>", lambda _e: self.config(highlightbackground=INK))
        self.bind("<FocusOut>", lambda _e: self._pintar_borde())

    def _pintar_borde(self):
        self.config(highlightbackground=INK if self._seleccionado else BOTON)

    def seleccionar(self, valor):
        self._seleccionado = valor
        self._pintar_borde()


class PantallaBienvenida(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=BG)
        self.app = app

        centro = tk.Frame(self, bg=BG)
        centro.place(relx=0.5, rely=0.46, anchor="center")

        tk.Label(centro, text="El experto del tiempo", bg=BG, fg=INK).pack()
        self.lbl_texto = tk.Label(
            centro, bg=BG, fg=MUTED, justify="center",
            wraplength=440,
            text=(f"Responde {len(PREGUNTAS)} preguntas sobre cómo organizas tu día "
                  "y recibe recomendaciones para aprovechar mejor tu tiempo."),
        )
        self.lbl_texto.pack(pady=(14, 6))
        tk.Label(centro, bg=BG, fg=MUTED,
                 text="Toma unos 3 minutos. Puedes omitir cualquier pregunta."
                 ).pack(pady=(0, 28))

        self.btn = Boton(centro, "Comenzar", app.iniciar_cuestionario, ancho=16)
        self.btn.pack()

    def al_mostrar(self):
        self.btn.focus_set()

    def tecla(self, evento):
        if evento.keysym == "Return":
            self.app.iniciar_cuestionario()

class PantallaCuestionario(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=BG)
        self.app = app
        self.indice = 0

        cont = tk.Frame(self, bg=BG)
        cont.pack(fill="both", expand=True, padx=40, pady=(26, 20))

        self.lbl_contador = tk.Label(cont, bg=BG, fg=MUTED, anchor="w")
        self.lbl_contador.pack(fill="x", pady=(0, 20))

        tarjeta = tk.Frame(cont, bg=BG, highlightthickness=1,
                           highlightbackground=LINE)
        tarjeta.pack(fill="both", expand=True)
        self.lbl_pregunta = tk.Label(
            tarjeta, bg=BG, fg=INK, justify="left",
            anchor="w", wraplength=600)
        self.lbl_pregunta.pack(fill="both", expand=True, padx=34, pady=30)
        tarjeta.bind("<Configure>", self._ajustar_texto)

        fila = tk.Frame(cont, bg=BG)
        fila.pack(pady=(24, 0))
        self.btn_si = Boton(fila, "Sí", lambda: self._responder(True))
        self.btn_no = Boton(fila, "No", lambda: self._responder(False))
        self.btn_omitir = Boton(fila, "No lo sé", lambda: self._responder(None))
        for b in (self.btn_si, self.btn_no, self.btn_omitir):
            b.pack(side="left", padx=8)

        pie = tk.Frame(cont, bg=BG)
        pie.pack(fill="x", pady=(22, 0))
        Boton(pie, "Atrás", self._atras, ancho=8
              ).pack(side="left")

    def _ajustar_texto(self, evento):
        self.lbl_pregunta.config(wraplength=max(240, evento.width - 80))

    def iniciar(self):
        self.indice = 0
        self._mostrar()

    def al_mostrar(self):
        pass

    def _mostrar(self):
        pregunta = PREGUNTAS[self.indice]
        self.lbl_contador.config(text=f"Pregunta {self.indice + 1}")
        self.lbl_pregunta.config(text=pregunta["pregunta"])


        respuestas = self.app.respuestas
        previa = respuestas.get(pregunta["hecho"], "sin_responder")
        self.btn_si.seleccionar(previa is True)
        self.btn_no.seleccionar(previa is False)
        self.btn_omitir.seleccionar(previa is None)

    def _responder(self, valor):
        self.app.respuestas[PREGUNTAS[self.indice]["hecho"]] = valor
        if self.indice + 1 < len(PREGUNTAS):
            self.indice += 1
            self._mostrar()
        else:
            self.app.mostrar_resultados()

    def _atras(self):
        if self.indice == 0:
            self.app.mostrar("bienvenida")
        else:
            self.indice -= 1
            self._mostrar()

    def tecla(self, evento):
        clave = evento.keysym.lower()
        if clave == "s":
            self._responder(True)
        elif clave == "n":
            self._responder(False)
        elif clave == "o":
            self._responder(None)
        elif clave in ("left", "backspace"):
            self._atras()

class PantallaResultados(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=BG)
        self.app = app
        self._textos = []

        enc = tk.Frame(self, bg=BG)
        enc.pack(fill="x", padx=40, pady=(30, 0))
        tk.Label(enc, text="Tus recomendaciones", bg=BG, fg=INK, anchor="w").pack(fill="x")
        self.lbl_resumen = tk.Label(enc, bg=BG, fg=MUTED, anchor="w")
        self.lbl_resumen.pack(fill="x", pady=(4, 0))

        zona = tk.Frame(self, bg=BG)
        zona.pack(fill="both", expand=True, padx=(40, 30), pady=(14, 16))
        self.canvas = tk.Canvas(zona, bg=BG, highlightthickness=0)
        scroll = tk.Scrollbar(zona, orient="vertical", command=self.canvas.yview,
                              bg=LINE, troughcolor=BG, activebackground=MUTED,
                              highlightthickness=0, bd=0, relief="flat")
        self.canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.interior = tk.Frame(self.canvas, bg=BG)
        self._ventana = self.canvas.create_window((0, 0), window=self.interior, anchor="nw")
        self.interior.bind(
            "<Configure>",
            lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._al_cambiar_ancho)

    def _al_cambiar_ancho(self, evento):
        self.canvas.itemconfig(self._ventana, width=evento.width)
        for etiqueta in self._textos:
            etiqueta.config(wraplength=max(220, evento.width - 70))

    def _rueda(self, evento):
        if evento.num == 4:
            paso = -1
        elif evento.num == 5:
            paso = 1
        else:
            paso = -1 if evento.delta > 0 else 1
        self.canvas.yview_scroll(paso, "units")

    def al_mostrar(self):
        self.bind_all("<MouseWheel>", self._rueda)
        self.bind_all("<Button-4>", self._rueda)
        self.bind_all("<Button-5>", self._rueda)

    def al_ocultar(self):
        self.unbind_all("<MouseWheel>")
        self.unbind_all("<Button-4>")
        self.unbind_all("<Button-5>")


    def mostrar(self, respuestas):
        for hijo in self.interior.winfo_children():
            hijo.destroy()
        self._textos = []
        self.canvas.yview_moveto(0)

        recomendaciones, activadas, hechos_finales = obtener_resultados(respuestas)
        respondidas = sum(1 for v in respuestas.values() if v is not None)

        n = len(recomendaciones)
        por_regla = {r["regla"]: r for r in recomendaciones}
        grupos = []
        for area, ids in AREAS:
            items = [por_regla[i] for i in ids if i in por_regla]
            if items:
                grupos.append((area, items))

        if n == 0:
            self.lbl_resumen.config(
                text="Con tus respuestas no surgieron recomendaciones. "
                     "Responde más preguntas para obtener un análisis más completo.")
        else:
            palabra = "recomendación" if n == 1 else "recomendaciones"
            areas = "área" if len(grupos) == 1 else "áreas"
            self.lbl_resumen.config(
                text=f"{n} {palabra} en {len(grupos)} {areas}. "
                     f"Respondiste {respondidas} de {len(PREGUNTAS)} preguntas.")

        for area, items in grupos:
            self._crear_grupo(area, items)

    def _crear_grupo(self, area, items):
        tk.Label(self.interior, text=area, bg=BG, fg=INK, anchor="w"
                 ).pack(fill="x", pady=(14, 6))
        for r in items:
            fila = tk.Frame(self.interior, bg=BG, highlightthickness=1,
                            highlightbackground=LINE)
            fila.pack(fill="x", pady=(0, 8))
            cuerpo = tk.Frame(fila, bg=BG)
            cuerpo.pack(side="left", fill="both", expand=True, padx=14, pady=10)
            tk.Label(cuerpo, text=r["nombre"], bg=BG, fg=INK, anchor="w").pack(fill="x")
            texto = tk.Label(cuerpo, text=r["texto"], bg=BG, fg=MUTED, anchor="w", justify="left",
                             wraplength=520)
            texto.pack(fill="x", pady=(3, 0))
            self._textos.append(texto)

    def tecla(self, evento):
        pass

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        for nombre in ("TkDefaultFont", "TkTextFont", "TkMenuFont",
                       "TkHeadingFont", "TkCaptionFont"):
            tkfont.nametofont(nombre).configure(size=TAMANO_FUENTE)
        self.title("El experto del tiempo")
        self.configure(bg=BG)
        self.minsize(600, 480)
        self._centrar(720, 540)

        self.respuestas = {}
        self._actual = None

        contenedor = tk.Frame(self, bg=BG)
        contenedor.pack(fill="both", expand=True)
        contenedor.grid_rowconfigure(0, weight=1)
        contenedor.grid_columnconfigure(0, weight=1)

        self.pantallas = {
            "bienvenida": PantallaBienvenida(contenedor, self),
            "cuestionario": PantallaCuestionario(contenedor, self),
            "resultados": PantallaResultados(contenedor, self),
        }
        for p in self.pantallas.values():
            p.grid(row=0, column=0, sticky="nsew")

        self.bind("<Key>", self._tecla)
        self.mostrar("bienvenida")

    def _centrar(self, ancho, alto):
        x = (self.winfo_screenwidth() - ancho) // 2
        y = (self.winfo_screenheight() - alto) // 3
        self.geometry(f"{ancho}x{alto}+{max(x, 0)}+{max(y, 0)}")

    def mostrar(self, nombre):
        if self._actual is not None:
            anterior = self.pantallas[self._actual]
            if hasattr(anterior, "al_ocultar"):
                anterior.al_ocultar()
        self._actual = nombre
        pantalla = self.pantallas[nombre]
        pantalla.tkraise()
        if hasattr(pantalla, "al_mostrar"):
            pantalla.al_mostrar()

    def _tecla(self, evento):
        pantalla = self.pantallas[self._actual]
        if hasattr(pantalla, "tecla"):
            pantalla.tecla(evento)

    def iniciar_cuestionario(self):
        self.pantallas["cuestionario"].iniciar()
        self.mostrar("cuestionario")

    def mostrar_resultados(self):
        self.pantallas["resultados"].mostrar(self.respuestas)
        self.mostrar("resultados")

    def reiniciar(self):
        self.respuestas = {}
        self.mostrar("bienvenida")

def main():
    App().mainloop()

if __name__ == "__main__":
    main()