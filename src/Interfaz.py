
import tkinter as tk
from tkinter import font as tkfont


# ── Paleta de colores ──────────────────────────────────────────────────────
FONDO        = "#1e1e2e"   
PANEL_IZQ    = "#181825"   
PANEL_DER    = "#11111b"  
BARRA        = "#313244"   
TEXTO_NORMAL = "#cdd6f4"   
TEXTO_APAG   = "#6c7086"   
TEXTO_SALIDA = "#a6e3a1"   
ACENTO       = "#89b4fa"   
ACENTO_HOVER = "#74c7ec"
ROJO         = "#f38ba8"
AMARILLO     = "#f9e2af"
BORDE        = "#45475a"

FUENTE_MONO  = "Courier New"
FUENTE_UI    = "Segoe UI"


# ── Parseo de entrada ──────────────────────────────────────────────────────

def parsear_entrada(texto: str) -> tuple[int, list[tuple]]:
    """
    Parsea el texto de entrada con el formato:
        N
        M
        nombre x y   (×M)
    Devuelve (N, [(nombre, x, y), ...]).
    """
    filas = [f.strip() for f in texto.strip().splitlines() if f.strip()]

    if len(filas) < 2:
        raise ValueError("Se requieren al menos N y M.")

    try:
        N = int(filas[0])
        M = int(filas[1])
    except ValueError:
        raise ValueError("Las primeras dos líneas deben ser enteros (N y M).")

    if len(filas) < 2 + M:
        raise ValueError(
            f"Se declararon {M} ciudades, pero solo se encontraron {len(filas) - 2}."
        )

    ciudades = []
    for idx in range(M):
        partes = filas[2 + idx].split()
        if len(partes) != 3:
            raise ValueError(
                f"Línea {3 + idx}: se esperan 3 campos (nombre x y), "
                f"se encontraron {len(partes)}."
            )
        nombre = partes[0]
        try:
            x, y = int(partes[1]), int(partes[2])
        except ValueError:
            raise ValueError(f"'{nombre}': x e y deben ser enteros.")
        if not (0 <= x <= N and 0 <= y <= N):
            raise ValueError(
                f"'{nombre}': ({x},{y}) está fuera del rango [0,{N}]."
            )
        ciudades.append((nombre, x, y))

    return N, ciudades


# ── Widgets auxiliares ─────────────────────────────────────────────────────

class BotonRetro(tk.Label):

    def __init__(self, padre, texto, comando, color_fondo, color_texto,
                 color_hover, **kw):
        super().__init__(
            padre, text=texto, bg=color_fondo, fg=color_texto,
            cursor="hand2", relief="flat", padx=14, pady=6, **kw
        )
        self._cmd    = comando
        self._bg     = color_fondo
        self._hover  = color_hover
        self._fg     = color_texto

        self.bind("<Enter>",    lambda _: self.config(bg=self._hover))
        self.bind("<Leave>",    lambda _: self.config(bg=self._bg))
        self.bind("<Button-1>", lambda _: self._cmd())


def _crear_textbox(padre, color_fondo, color_texto, fuente) -> tk.Text:
    sb = tk.Scrollbar(padre, bg=BORDE, troughcolor=color_fondo,
                      relief="flat", bd=0)
    sb.pack(side="right", fill="y")

    t = tk.Text(
        padre, bg=color_fondo, fg=color_texto,
        font=fuente, wrap="none", relief="flat", bd=0,
        insertbackground=color_texto,
        selectbackground=ACENTO, selectforeground=FONDO,
        yscrollcommand=sb.set, undo=True,
    )
    t.pack(fill="both", expand=True, padx=4, pady=4)
    sb.config(command=t.yview)
    return t


# ── Ventana principal ──────────────────────────────────────────────────────

def ejecutar_app(generador_modelo):
    """Construye y lanza la GUI."""

    raiz = tk.Tk()
    raiz.title("Generador MiniZinc — Concierto Valle del Cauca")
    raiz.geometry("1150x640")
    raiz.minsize(820, 480)
    raiz.configure(bg=FONDO)

    f_mono_entrada = (FUENTE_MONO, 13)
    f_mono_salida  = (FUENTE_MONO, 11)
    f_ui_titulo    = (FUENTE_UI, 9, "bold")
    f_ui_normal    = (FUENTE_UI, 10)

    # ── Cabecera ────────────────────────────────────────────────────────────
    cab = tk.Frame(raiz, bg=BARRA, height=48)
    cab.pack(fill="x")
    cab.pack_propagate(False)

    tk.Label(
        cab, text="⚡  MiniZinc Generator  — Proyecto ADA 2026",
        bg=BARRA, fg=TEXTO_NORMAL,
        font=(FUENTE_UI, 13, "bold")
    ).pack(side="left", padx=18)

    lbl_estado = tk.Label(cab, text="", bg=BARRA, fg=TEXTO_NORMAL,
                          font=f_ui_normal)
    lbl_estado.pack(side="right", padx=16)

    # ── Cuerpo ──────────────────────────────────────────────────────────────
    cuerpo = tk.Frame(raiz, bg=FONDO)
    cuerpo.pack(fill="both", expand=True, padx=8, pady=(6, 0))

    # Panel izquierdo
    marco_izq = tk.Frame(cuerpo, bg=PANEL_IZQ, bd=1, relief="flat",
                         highlightbackground=BORDE, highlightthickness=1)
    marco_izq.pack(side="left", fill="both", expand=False,
                   padx=(0, 4), pady=0)
    marco_izq.pack_propagate(True)
    marco_izq.configure(width=240)

    tk.Label(marco_izq, text="ENTRADA", bg=PANEL_IZQ, fg=TEXTO_APAG,
             font=f_ui_titulo, anchor="w").pack(fill="x", padx=8, pady=(6, 0))

    txt_entrada = _crear_textbox(marco_izq, PANEL_IZQ, TEXTO_NORMAL, f_mono_entrada)

    # Placeholder
    PLACEHOLDER = "10\n4\nCali 3 9\nTulua 2 7\nBuga 1 4\nPalmira 5 5"
    txt_entrada.insert("1.0", PLACEHOLDER)
    txt_entrada.config(fg=TEXTO_APAG)

    def _limpiar_placeholder(event):
        if txt_entrada.get("1.0", "end-1c") == PLACEHOLDER:
            txt_entrada.delete("1.0", "end")
            txt_entrada.config(fg=TEXTO_NORMAL)

    def _restaurar_placeholder(event):
        if not txt_entrada.get("1.0", "end-1c").strip():
            txt_entrada.insert("1.0", PLACEHOLDER)
            txt_entrada.config(fg=TEXTO_APAG)

    txt_entrada.bind("<FocusIn>",  _limpiar_placeholder)
    txt_entrada.bind("<FocusOut>", _restaurar_placeholder)

    # Panel derecho
    marco_der = tk.Frame(cuerpo, bg=PANEL_DER, bd=1, relief="flat",
                         highlightbackground=BORDE, highlightthickness=1)
    marco_der.pack(side="left", fill="both", expand=True, padx=(4, 0))

    tk.Label(marco_der, text="CÓDIGO MINIZINC GENERADO", bg=PANEL_DER,
             fg=TEXTO_APAG, font=f_ui_titulo, anchor="w").pack(fill="x", padx=8, pady=(6, 0))

    txt_salida = _crear_textbox(marco_der, PANEL_DER, TEXTO_SALIDA, f_mono_salida)
    txt_salida.config(state="disabled")

    # ── Barra inferior ──────────────────────────────────────────────────────
    pie = tk.Frame(raiz, bg=BARRA, height=52)
    pie.pack(fill="x", side="bottom")
    pie.pack_propagate(False)

    # ── Funciones ───────────────────────────────────────────────────────────

    def _mostrar_estado(msg, color, ms=2500):
        lbl_estado.config(text=msg, fg=color)
        raiz.after(ms, lambda: lbl_estado.config(text=""))

    def _escribir_salida(contenido: str):
        txt_salida.config(state="normal")
        txt_salida.delete("1.0", "end")
        txt_salida.insert("1.0", contenido)
        txt_salida.config(state="disabled")

    def accion_generar():
        raw = txt_entrada.get("1.0", "end")
        if not raw.strip() or raw.strip() == PLACEHOLDER.strip():
            _mostrar_estado("⚠  Ingresa los datos primero.", AMARILLO)
            return
        try:
            N, ciudades = parsear_entrada(raw)
        except ValueError as err:
            _escribir_salida(f"ERROR DE ENTRADA\n{'─'*40}\n{err}")
            txt_salida.config(fg=ROJO, state="disabled")
            return

        txt_salida.config(fg=TEXTO_SALIDA)
        codigo = generador_modelo(N, ciudades)
        _escribir_salida(codigo)
        _mostrar_estado(f"✔  Modelo generado · {len(ciudades)} ciudades · N={N}", TEXTO_SALIDA)

    def accion_copiar():
        contenido = txt_salida.get("1.0", "end").strip()
        if not contenido:
            _mostrar_estado("⚠  Nada que copiar.", AMARILLO)
            return
        raiz.clipboard_clear()
        raiz.clipboard_append(contenido)
        _mostrar_estado("✔  Copiado al portapapeles.", ACENTO)

    def accion_limpiar():
        txt_entrada.config(state="normal", fg=TEXTO_NORMAL)
        txt_entrada.delete("1.0", "end")
        _escribir_salida("")
        txt_salida.config(fg=TEXTO_SALIDA)
        txt_entrada.focus()

    # ── Botones ─────────────────────────────────────────────────────────────

    BotonRetro(pie, "▶  Generar modelo", accion_generar,
               ACENTO, FONDO, ACENTO_HOVER,
               font=(FUENTE_UI, 11, "bold")).pack(side="right", padx=8, pady=10)

    BotonRetro(pie, "⎘  Copiar código", accion_copiar,
               BORDE, TEXTO_NORMAL, BARRA,
               font=f_ui_normal).pack(side="right", padx=4, pady=10)

    BotonRetro(pie, "✕  Limpiar", accion_limpiar,
               BARRA, TEXTO_APAG, BORDE,
               font=f_ui_normal).pack(side="right", padx=4, pady=10)

    tk.Label(pie, text="Entrada: N · M · ciudad x y  (una por línea)",
             bg=BARRA, fg=TEXTO_APAG, font=(FUENTE_UI, 9)).pack(side="left", padx=12)

    raiz.mainloop()