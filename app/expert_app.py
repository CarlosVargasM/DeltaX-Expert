"""DeltaX Expert: asistente privado para reuniones en Windows."""
import ctypes, os, queue, sys, threading, time
from pathlib import Path
from tkinter import filedialog, font as letras
import customtkinter as ctk
from PIL import Image

AQUI = Path(getattr(sys, "_MEIPASS", Path(__file__).parent))
if not hasattr(sys, "_MEIPASS"):
    sys.path.insert(0, str(AQUI.parent))
TINTA, MARFIL, BLANCO, VERDE = "#011B17", "#F8F5EA", "#FFFFFF", "#037454"
SALVIA, ARENA, GRIS, BORDE = "#DCE6DB", "#F5EDDC", "#656D67", "#CDD6C8"
OCRE_TEXTO, CRITICO, CREMA = "#79530D", "#8D302A", "#FDFAF3"
SERVICIO = "DeltaX Expert"
PERFILES = {"Reunión": "meeting", "Presentación": "presentation", "Negociación": "negotiation", "Ventas": "sales"}
TIPOS = [("Documentos", "*.pdf *.docx *.xlsx *.pptx *.txt *.csv *.md")]
ESCUCHA = {"Meet y otras": "Escucha lo que suena en el computador y tu micrófono.",
           "Altavoz": "Escucha solo el micrófono: una llamada en altavoz o una reunión en persona."}


def cargar_letras():
    if sys.platform == "win32":
        for letra in (AQUI / "fonts").glob("*.ttf"):
            ctypes.windll.gdi32.AddFontResourceExW(str(letra), 0x10, 0)  # solo para esta app


def titulo(n):
    return ctk.CTkFont("Montserrat", n, "bold")


def cuerpo(n=15, peso="normal"):
    return ctk.CTkFont("Inter", n, peso)


class App(ctk.CTk):
    def __init__(self, audio, llaves):
        super().__init__(fg_color=MARFIL)
        self.ordenes = queue.SimpleQueue()
        self.audio, self.llaves = audio, llaves
        self.voces = self.pa = self.reunion = self.documentos = self.comienzo = None
        self.capturas, self.micros, self.salidas, self.tarjetas, self.archivo = [], [], [], 0, None
        self.title("DeltaX Expert")
        alto = min(820, self.winfo_screenheight() - 90)
        self.geometry("480x%d+%d+20" % (alto, max(0, self.winfo_screenwidth() - 510)))
        self.minsize(440, 620)
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", self.salir)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)
        self._cabecera()
        self._control()
        self.vista = self.segmentos(self, ["Preparar", "Respuestas", "Notas", "Conversación"], self.mostrar)
        self.vista.grid(row=2, column=0, sticky="ew", padx=16, pady=(12, 8))
        self.paneles = {"Preparar": self._preparar(), "Respuestas": self._respuestas(),
                        "Notas": self._notas(),
                        "Conversación": self._conversacion()}
        self.vista.set("Preparar")
        self.mostrar("Preparar")
        self._pregunta()
        self.buscar_equipos()
        self.en_hilo(self.cargar_voces, lambda r, e: setattr(self, "voces", r))
        self._reloj()
        self._vaciar()

    # Piezas
    def boton(self, padre, texto, orden, principal=False, **k):
        k.setdefault("height", 44)
        return ctk.CTkButton(padre, text=texto, command=orden, corner_radius=11, font=cuerpo(15, "bold"),
                             fg_color=VERDE if principal else BLANCO, hover_color="#025C43" if principal else SALVIA,
                             text_color=BLANCO if principal else TINTA, text_color_disabled=GRIS,
                             border_width=0 if principal else 1, border_color=BORDE, **k)

    def segmentos(self, padre, valores, orden):
        control = ctk.CTkSegmentedButton(padre, values=valores, font=cuerpo(14, "bold"), height=38, fg_color=ARENA,
                                         selected_color=TINTA, selected_hover_color=TINTA, unselected_color=ARENA,
                                         unselected_hover_color=SALVIA, text_color=TINTA)
        control.configure(command=lambda v: (self.pintar(control), orden(v)))
        control.after(10, lambda: self.pintar(control))
        return control

    @staticmethod
    def pintar(control):
        for nombre, boton in control._buttons_dict.items():
            elegido = nombre == control.get()
            boton.configure(text_color=BLANCO if elegido else TINTA, text_color_disabled=BLANCO if elegido else GRIS)

    def tarjeta(self, padre, **k):
        return ctk.CTkFrame(padre, fg_color=k.pop("fg_color", BLANCO), corner_radius=18, border_width=1,
                            border_color=BORDE, **k)

    def texto(self, padre, contenido, n=15, peso="normal", color=TINTA, ancho=390):
        return ctk.CTkLabel(padre, text=contenido, font=cuerpo(n, peso), text_color=color, wraplength=ancho,
                            justify="left", anchor="w")

    def _cabecera(self):
        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 10))
        fila.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(fila, image=ctk.CTkImage(Image.open(AQUI / "logo.png"), size=(96, 44)), text="").grid(row=0, column=0)
        ctk.CTkLabel(fila, text="Expert", font=titulo(24), text_color=TINTA).grid(row=0, column=1, sticky="w", padx=14)
        self.b_clave = self.boton(fila, "Clave", self.pedir_clave, width=80, height=40)
        self.b_clave.grid(row=0, column=2)

    def _control(self):
        caja = self.tarjeta(self)
        caja.grid(row=1, column=0, sticky="ew", padx=16)
        caja.grid_columnconfigure(1, weight=1)
        self.tiempo = ctk.CTkLabel(caja, text="00:00", font=titulo(30), text_color=TINTA)
        self.tiempo.grid(row=0, column=0, padx=(18, 10), pady=(12, 4), sticky="w")
        botones = ctk.CTkFrame(caja, fg_color="transparent")
        botones.grid(row=0, column=1, sticky="e", padx=14, pady=(12, 4))
        self.b_iniciar = self.boton(botones, "Iniciar", self.iniciar, True, width=84)
        self.b_iniciar.pack(side="left", padx=(0, 8))
        self.b_pausa = self.boton(botones, "Pausar", self.pausar, width=84, state="disabled")
        self.b_pausa.pack(side="left", padx=(0, 8))
        self.b_fin = self.boton(botones, "Terminar", self.terminar, width=100, state="disabled")
        self.b_fin.pack(side="left")
        self.estado = ctk.CTkLabel(caja, text="Listo para empezar", font=cuerpo(14, "bold"), text_color=TINTA,
                                   fg_color=SALVIA, corner_radius=10, wraplength=390, justify="left")
        self.estado.grid(row=1, column=0, columnspan=2, sticky="w", padx=16, pady=4, ipady=5)
        self.barra = ctk.CTkProgressBar(caja, height=6, progress_color=VERDE, fg_color=SALVIA)
        self.barra.set(0)
        self.barra.grid(row=2, column=0, columnspan=2, sticky="ew", padx=18, pady=(6, 14))

    def _panel(self):
        return ctk.CTkScrollableFrame(self, fg_color=BLANCO, corner_radius=18, border_width=1, border_color=BORDE,
                                      scrollbar_button_color=BORDE, scrollbar_button_hover_color=GRIS)

    def _preparar(self):
        p = self._panel()

        def rotulo(t):
            self.texto(p, t, 14, "bold").pack(anchor="w", padx=10, pady=(12, 4))
        rotulo("¿De qué trata la reunión?")
        self.objetivo = ctk.CTkTextbox(p, height=70, font=cuerpo(15), text_color=TINTA, fg_color=CREMA, wrap="word",
                                       border_width=1, border_color=BORDE, corner_radius=11)
        self.objetivo.pack(fill="x", padx=10)
        rotulo("Tipo")
        self.perfil = self.menu(p, list(PERFILES))
        rotulo("Tus documentos")
        self.docs = self.texto(p, "Sin documentos", 14, color=GRIS)
        self.docs.pack(anchor="w", padx=10)
        self.b_docs = self.boton(p, "Agregar documentos", self.agregar, width=190)
        self.b_docs.pack(anchor="w", padx=10, pady=(6, 0))
        rotulo("¿Dónde es la reunión?")
        self.modo = self.segmentos(p, list(ESCUCHA), lambda v: self.pista.configure(text=ESCUCHA[v]))
        self.modo.set("Meet y otras")
        self.modo.pack(fill="x", padx=10)
        self.pista = self.texto(p, ESCUCHA["Meet y otras"], 14, color=GRIS)
        self.pista.pack(anchor="w", padx=10, pady=(4, 0))
        rotulo("Tu micrófono")
        self.menu_mic = self.menu(p, ["Sin datos"])
        rotulo("Donde oyes la reunión")
        self.menu_sal = self.menu(p, ["Sin datos"])
        self.b_buscar = self.boton(p, "Buscar equipos", self.buscar_equipos, width=150)
        self.b_buscar.pack(anchor="w", padx=10, pady=10)
        nota = ctk.CTkFrame(p, fg_color=ARENA, corner_radius=11)
        nota.pack(fill="x", padx=10, pady=(2, 10))
        self.texto(nota, "Avisa a los participantes. OpenAI procesa la voz de la reunión y partes de tus documentos.",
                   14, color=OCRE_TEXTO, ancho=370).pack(anchor="w", padx=12, pady=10)
        return p

    def menu(self, padre, valores):
        m = ctk.CTkOptionMenu(padre, values=valores, font=cuerpo(14), dropdown_font=cuerpo(14), fg_color=CREMA,
                              button_color=SALVIA, button_hover_color=BORDE, text_color=TINTA, height=40,
                              corner_radius=11, dynamic_resizing=False)
        m.pack(fill="x", padx=10)
        return m

    def _respuestas(self):
        p = self._panel()
        self.vacio = self.texto(p, "Aquí aparecerán las preguntas de la reunión y una respuesta sugerida. Solo tú las ves.",
                                15, color=GRIS)
        self.vacio.pack(anchor="w", padx=10, pady=14)
        return p

    def _notas(self):
        p = self._panel()
        self.texto_notas = self.texto(p, "Aquí aparecerán los puntos, decisiones y pendientes mientras hablan.", 15,
                                      color=GRIS)
        self.texto_notas.pack(anchor="w", padx=10, pady=14)
        return p

    @staticmethod
    def cargar_voces():
        """Reconocer voces es un extra: si el modelo no carga, Expert sigue sin él."""
        from expert.voices import Embedder
        return Embedder(AQUI / "voces.onnx")

    def _conversacion(self):
        t = ctk.CTkTextbox(self, font=cuerpo(15), text_color=TINTA, fg_color=BLANCO, wrap="word", state="disabled",
                           border_width=1, border_color=BORDE, corner_radius=18)
        t._textbox.tag_configure("quien", foreground=OCRE_TEXTO)
        t._textbox.tag_bind("quien", "<Button-1>", self.nombrar)
        t._textbox.tag_bind("quien", "<Enter>", lambda e: t._textbox.configure(cursor="hand2"))
        t._textbox.tag_bind("quien", "<Leave>", lambda e: t._textbox.configure(cursor=""))
        t._textbox.configure(padx=8, pady=8)
        self.charla = t
        return t

    def nombrar(self, evento):
        """Toca un nombre de la conversación para decir quién es esa voz."""
        etiquetas = self.charla._textbox.tag_names("@%d,%d" % (evento.x, evento.y))
        numero = next((int(e[1:]) for e in etiquetas if e[0] in "qi" and e[1:].isdigit()), None)
        reunion = self.reunion
        if reunion is None or numero is None or not reunion.turns[numero]["voice"]:
            return
        caja = ctk.CTkInputDialog(title="Nombre", text="¿Quién es %s?" % reunion.turns[numero]["speaker"], font=cuerpo(15),
                                  fg_color=MARFIL, text_color=TINTA, button_fg_color=VERDE, button_hover_color="#025C43",
                                  button_text_color=BLANCO, entry_fg_color=BLANCO, entry_text_color=TINTA,
                                  entry_border_color=BORDE)
        caja.attributes("-topmost", True)
        nombre = caja.get_input()
        if nombre:
            reunion.rename(numero, nombre)

    def mostrar(self, nombre):
        for n, panel in self.paneles.items():
            panel.grid(row=3, column=0, sticky="nsew", padx=16) if n == nombre else panel.grid_forget()

    def ir(self, nombre):
        self.vista.set(nombre)
        self.pintar(self.vista)
        self.mostrar(nombre)

    def _pregunta(self):
        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.grid(row=4, column=0, sticky="ew", padx=16, pady=(10, 14))
        fila.grid_columnconfigure(0, weight=1)
        self.campo = ctk.CTkEntry(fila, placeholder_text="Pregúntale a Expert en privado", font=cuerpo(15), height=44,
                                  corner_radius=11, border_color=BORDE, fg_color=BLANCO, text_color=TINTA)
        self.campo.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.campo.bind("<Return>", lambda e: self.preguntar())
        self.b_preguntar = self.boton(fila, "Preguntar", self.preguntar, True, width=100)
        self.b_preguntar.grid(row=0, column=1)

    # Estado
    def decir(self, texto, tono="ok"):
        fondo, color = {"ok": (SALVIA, TINTA), "aviso": (ARENA, OCRE_TEXTO), "mal": ("#F6E1DE", CRITICO)}[tono]
        self.estado.configure(text=" " + texto + " ", fg_color=fondo, text_color=color)

    def en_hilo(self, trabajo, listo):
        """Ejecuta `trabajo` fuera de la pantalla; `listo(resultado, error)` vuelve a ella."""
        def correr():
            try:
                r, e = trabajo(), None
            except Exception as error:
                r, e = None, error
            self.pasar(listo, r, e)
        threading.Thread(target=correr, daemon=True).start()

    def buscar_equipos(self):
        if self.capturas:
            return
        from capture import devices
        try:
            if self.pa:
                self.pa.terminate()
            self.pa = self.audio.PyAudio()
            self.micros, self.salidas = devices(self.pa, self.audio)
        except Exception:
            self.micros, self.salidas = [], []
        for menu, lista in ((self.menu_mic, self.micros), (self.menu_sal, self.salidas)):
            nombres = [d["name"] for d in lista] or ["Sin datos"]
            menu.configure(values=nombres)
            menu.set(nombres[0])

    def clave(self):
        try:
            clave = self.llaves.get_password(SERVICIO, "OpenAI")
        except Exception:
            clave = None
        if not clave:
            self.decir("Falta la clave de OpenAI", "aviso")
            self.pedir_clave()
        return clave

    def pedir_clave(self):
        caja = ctk.CTkToplevel(self, fg_color=MARFIL)
        caja.title("Clave de OpenAI")
        caja.geometry("440x240+%d+%d" % (max(0, self.winfo_x() - 20), self.winfo_y() + 120))
        caja.transient(self)
        caja.attributes("-topmost", True)
        caja.after(150, caja.grab_set)
        ctk.CTkLabel(caja, text="Clave de OpenAI", font=titulo(20), text_color=TINTA).pack(anchor="w", padx=20, pady=(18, 4))
        self.texto(caja, "Se crea en platform.openai.com. Se guarda solo en este computador, en el Administrador de "
                   "credenciales de Windows.", 14, color=GRIS).pack(anchor="w", padx=20)
        campo = ctk.CTkEntry(caja, show="•", font=cuerpo(15), height=44, corner_radius=11, border_color=BORDE,
                             fg_color=BLANCO, text_color=TINTA)
        campo.pack(fill="x", padx=20, pady=12)
        campo.after(200, campo.focus_set)

        def guardar(*_):
            valor = campo.get().strip()
            if valor:
                try:
                    self.llaves.set_password(SERVICIO, "OpenAI", valor)
                    self.decir("Clave guardada")
                except Exception:
                    self.decir("Windows no pudo guardar la clave", "mal")
                caja.destroy()
        campo.bind("<Return>", guardar)
        self.boton(caja, "Guardar", guardar, True, width=120).pack(anchor="e", padx=20)

    def agregar(self):
        clave = self.clave()
        if not clave:
            return
        rutas = filedialog.askopenfilenames(parent=self, title="Documentos para la reunión", filetypes=TIPOS)
        if not rutas:
            return
        from expert.live import Documents
        docs = self.documentos = self.documentos or Documents(clave)
        self.b_docs.configure(state="disabled", text="Leyendo documentos")

        def trabajo():
            from expert.listening import explain
            fallas = []
            for ruta in rutas:
                try:
                    docs.add(ruta)
                except (ValueError, KeyError):
                    fallas.append(Path(ruta).name + ": no se encontró texto")
                except Exception as error:
                    fallas.append(Path(ruta).name + ": " + str(explain(error)))
            return fallas

        def listo(fallas, error):
            self.b_docs.configure(state="normal", text="Agregar documentos")
            self.docs.configure(text="\n".join(docs.names) or "Sin documentos", text_color=TINTA if docs.names else GRIS)
            if fallas or error:
                self.decir("No se pudo leer " + "; ".join(fallas or ["los documentos"]), "mal")
            else:
                self.decir("Documentos listos")
        self.en_hilo(trabajo, listo)

    # Reunión
    def crear(self, clave, solo_sala):
        from expert.listening import Transcriber
        from expert.live import LiveMeeting
        from expert.provider import OpenAIProvider
        from expert.voices import Voices
        return LiveMeeting(OpenAIProvider(key=clave, effort="none"), Transcriber(clave),
                           lambda tipo, dato: self.pasar(self.evento, tipo, dato),
                           objective=" ".join(self.objetivo.get("1.0", "end").split()), profile=PERFILES[self.perfil.get()],
                           documents=self.documentos, room_only=solo_sala,
                           voices=Voices(self.voces) if self.voces else None)

    def iniciar(self):
        clave = self.clave()
        if not clave:
            return
        solo_sala = self.modo.get() == "Altavoz"
        mic = next((d for d in self.micros if d["name"] == self.menu_mic.get()), None)
        sal = next((d for d in self.salidas if d["name"] == self.menu_sal.get()), None)
        if mic is None and solo_sala:
            return self.decir("No hay micrófono. Conéctalo y pulsa Buscar equipos", "aviso")
        if sal is None and not solo_sala:
            return self.decir("No encuentro dónde suena la reunión. Pulsa Buscar equipos", "aviso")
        from capture import Capture
        self.reunion = reunion = self.crear(clave, solo_sala)
        try:
            fuentes = [("Sala", mic)] if solo_sala else [("Reunión", sal)] + ([("Yo", mic)] if mic else [])
            for quien, equipo in fuentes:
                self.capturas.append(Capture(self.pa, self.audio, equipo, lambda m, q=quien: reunion.hear(q, m),
                                             lambda nombre: self.pasar(self.perdido, nombre)))
        except Exception:
            self.cerrar_audio()
            self.reunion = None
            self.en_hilo(reunion.stop, lambda r, e: None)
            return self.decir("No se pudo usar el audio. Revisa el micrófono y el permiso en Windows", "mal")
        for hijo in self.paneles["Respuestas"].winfo_children():
            if hijo is not self.vacio:
                hijo.destroy()
        self.vacio.pack(anchor="w", padx=10, pady=14)
        self.texto_notas.configure(text="Aquí aparecerán los puntos, decisiones y pendientes mientras hablan.",
                                   text_color=GRIS)
        self.charla.configure(state="normal")
        self.charla.delete("1.0", "end")
        self.charla.configure(state="disabled")
        self.comienzo, self.pausado, self.tarjetas = time.monotonic(), None, 0
        self.ocupado(True)
        self.decir("Escuchando")
        self.ir("Respuestas")

    def ocupado(self, si):
        for control in (self.b_iniciar, self.b_clave, self.b_buscar, self.modo, self.menu_mic, self.menu_sal, self.perfil):
            control.configure(state="disabled" if si else "normal")
        self.pintar(self.modo)
        self.b_iniciar.configure(fg_color=BORDE if si else VERDE)
        for control in (self.b_pausa, self.b_fin):
            control.configure(state="normal" if si else "disabled")

    def pausar(self):
        pausa = self.pausado is None
        for c in self.capturas:
            c.paused = pausa
        if pausa:
            self.pausado = time.monotonic()
        else:
            self.comienzo += time.monotonic() - self.pausado
            self.pausado = None
        self.b_pausa.configure(text="Seguir" if pausa else "Pausar")
        self.decir("En pausa. No escucha" if pausa else "Escuchando", "aviso" if pausa else "ok")

    def perdido(self, nombre):
        if self.reunion:
            self.decir("Se desconectó " + nombre + ". Pulsa Terminar y vuelve a iniciar", "mal")

    def cerrar_audio(self):
        for c in self.capturas:
            c.close()
        self.capturas = []

    def terminar(self):
        reunion = self.reunion
        self.b_fin.configure(state="disabled")
        self.b_pausa.configure(state="disabled", text="Pausar")
        self.decir("Preparando el acta", "aviso")
        self.comienzo = None
        self.update_idletasks()

        def trabajo():
            self.cerrar_audio()
            reunion.stop()
            if not reunion.turns:
                return None, None, None
            acta = falla = None
            try:
                acta = reunion.minutes()
            except Exception as error:
                from expert.listening import explain
                falla = str(explain(error))
            carpeta = Path.home() / "Documents" / "DeltaX Expert"
            return reunion.save(carpeta, acta), acta, falla

        def listo(r, error):
            self.reunion = None
            self.ocupado(False)
            if error:
                return self.decir("No se pudo guardar el acta en Documentos", "mal")
            ruta, acta, falla = r
            if ruta is None:
                return self.decir("Reunión terminada. No se escuchó ninguna conversación", "aviso")
            self.archivo = ruta
            self.decir("Se guardó la conversación, pero no el resumen. " + falla if falla else "Acta guardada en Documentos",
                       "aviso" if falla else "ok")
            self.mostrar_acta(acta, ruta)
        self.en_hilo(trabajo, listo)

    def evento(self, tipo, dato):
        if tipo == "turn":
            self.escribir(dato)
        elif tipo == "echo":
            self.cambiar_nombre([dato["id"]], dato["speaker"])
        elif tipo == "speaker":
            self.cambiar_nombre(dato["ids"], dato["speaker"])
        elif tipo == "notes":
            partes = [n + "\n" + "\n".join("• " + x for x in dato[k]) for n, k in
                      (("Puntos clave", "points"), ("Decisiones", "decisions"), ("Pendientes", "tasks")) if dato[k]]
            if partes:
                self.texto_notas.configure(text="\n\n".join(partes), text_color=TINTA)
        elif tipo == "answer":
            self.agregar_tarjeta(dato)
        elif tipo == "problem":
            self.decir(dato["text"], "mal" if dato["fatal"] else "aviso")
        elif tipo == "ok" and self.comienzo and self.pausado is None:
            self.decir("Escuchando")

    def cambiar_nombre(self, ids, nombre):
        t = self.charla._textbox
        self.charla.configure(state="normal")
        for n in ids:
            if t.tag_ranges("q%d" % n):
                inicio = t.index("q%d.first" % n)
                t.delete(inicio, "q%d.last" % n)
                t.insert(inicio, nombre, ("quien", "q%d" % n))
        self.charla.configure(state="disabled")

    def escribir(self, turno):
        t = self.charla._textbox
        abajo = t.yview()[1] > .97
        self.charla.configure(state="normal")
        t.insert("end", turno["speaker"], ("quien", "q%d" % turno["id"]))
        t.insert("end", "  " + turno["clock"] + "\n", ("quien", "i%d" % turno["id"]))
        t.insert("end", turno["text"] + "\n\n")
        self.charla.configure(state="disabled")
        if abajo:
            t.see("end")

    def nueva_tarjeta(self, fondo=CREMA):
        self.vacio.pack_forget()
        padre = self.paneles["Respuestas"]
        otras = [w for w in padre.winfo_children() if w is not self.vacio]
        caja = ctk.CTkFrame(padre, fg_color=fondo, corner_radius=16, border_width=1, border_color=BORDE)
        caja.pack(fill="x", padx=4, pady=6, **({"before": self.primera} if otras and self.primera in otras else {}))
        self.primera = caja
        padre._parent_canvas.yview_moveto(0)
        return caja

    def agregar_tarjeta(self, d):
        caja = self.nueva_tarjeta()
        self.texto(caja, d["question"], 14, "bold", GRIS, 370).pack(anchor="w", padx=14, pady=(12, 4))
        self.texto(caja, d["es"], 17, ancho=370).pack(anchor="w", padx=14)
        if d["en"]:
            self.texto(caja, "En inglés: " + d["en"], 15, color=VERDE, ancho=370).pack(anchor="w", padx=14, pady=(6, 0))
        if d["missing"]:
            self.texto(caja, "Falta: " + d["missing"], 14, color=OCRE_TEXTO, ancho=370).pack(anchor="w", padx=14, pady=(6, 0))
        origen = {"documents": "Fuente: " + ", ".join(d["sources"]), "conversation": "Según la conversación",
                  "general": "Sin respaldo en tus documentos. Verifica antes de decirlo"}[d["basis"]]
        self.texto(caja, origen, 13, color=OCRE_TEXTO if d["basis"] == "general" else GRIS, ancho=370).pack(
            anchor="w", padx=14, pady=(6, 12))

    def mostrar_acta(self, acta, ruta):
        caja = self.nueva_tarjeta(SALVIA)
        ctk.CTkLabel(caja, text="Acta", font=titulo(18), text_color=TINTA).pack(anchor="w", padx=14, pady=(12, 4))
        if acta:
            lineas = [acta["summary"]]
            for nombre, cosas in (("Acuerdos", acta["agreements"]),
                                  ("Pendientes", ["%s (%s, %s)" % (t["task"], t["owner"], t["due"]) for t in acta["tasks"]]),
                                  ("Preguntas abiertas", acta["open_questions"])):
                lineas.append(nombre + "\n" + ("\n".join("• " + c for c in cosas) or "Sin datos"))
            self.texto(caja, "\n\n".join(lineas), 15, ancho=370).pack(anchor="w", padx=14)
        self.boton(caja, "Abrir en Word", lambda: os.startfile(ruta), width=140).pack(anchor="w", padx=14, pady=12)
        self.ir("Respuestas")

    def preguntar(self):
        texto = self.campo.get().strip()
        if not texto or self.b_preguntar.cget("state") == "disabled":
            return
        reunion, temporal = self.reunion, None
        if reunion is None:
            clave = self.clave()
            if not clave:
                return
            reunion = temporal = self.crear(clave, False)
        self.b_preguntar.configure(state="disabled", text="Pensando")

        def listo(r, error):
            self.b_preguntar.configure(state="normal", text="Preguntar")
            if temporal:
                self.en_hilo(temporal.stop, lambda a, b: None)
            if error:
                from expert.listening import explain
                return self.decir(str(explain(error)), "mal")
            self.campo.delete(0, "end")
            self.agregar_tarjeta(r)
            self.ir("Respuestas")
        self.en_hilo(lambda: reunion.ask(texto), listo)

    def pasar(self, orden, *datos):
        """Desde otros hilos: deja la orden y sigue. El audio nunca espera a la pantalla."""
        self.ordenes.put((orden, datos))

    def _vaciar(self):
        limite = time.monotonic() + 0.05
        while not self.ordenes.empty() and time.monotonic() < limite:
            orden, datos = self.ordenes.get()
            try:
                orden(*datos)
            except Exception:
                self.report_callback_exception(*sys.exc_info())
        self.after(30, self._vaciar)

    def _reloj(self):
        if self.comienzo:
            s = int((self.pausado or time.monotonic()) - self.comienzo)
            self.tiempo.configure(text="%d:%02d:%02d" % (s // 3600, s // 60 % 60, s % 60) if s >= 3600
                                  else "%02d:%02d" % (s // 60, s % 60))
        self.barra.set(min(1, max((c.level for c in list(self.capturas)), default=0) / 4000))
        self.after(150, self._reloj)

    def salir(self):
        if self.reunion:
            if self.comienzo:
                self.terminar()  # guarda el acta antes de cerrar
            self.after(300, self.salir)
            return
        self.destroy()


def principal():
    cargar_letras()
    ctk.set_appearance_mode("light")
    import keyring
    import pyaudiowpatch
    app = App(pyaudiowpatch, keyring)
    if "--comprobar" in sys.argv:  # usado al generar el programa
        app.update()
        familias = letras.families()
        llaves = type(keyring.get_keyring()).__module__
        faltan = [f for f in ("Montserrat", "Inter") if f not in familias] + ([] if "Windows" in llaves else [llaves])
        import tempfile
        from expert.live import LiveMeeting
        from expert.context import extract
        m = LiveMeeting(lambda p, d: "{}", lambda s: "", lambda a, b: None)
        m.add("Yo", "Prueba de guardado")
        m.stop()
        with tempfile.TemporaryDirectory() as f:
            if "Prueba de guardado" not in extract(m.save(f, None)):
                faltan.append("Word")
        import numpy as np
        if len(App.cargar_voces()(np.zeros(32000, np.int16))) < 100:
            faltan.append("voces")
        import openpyxl, pptx, pypdf  # noqa: F401
        app.destroy()
        Path(os.environ["COMPROBACION"]).write_text("ok" if not faltan else "faltan: " + ",".join(faltan))
        return
    app.mainloop()


if __name__ == "__main__":
    principal()
