import customtkinter as ctk
import json
import os
import random
import math
from datetime import datetime, date
from tkinter import messagebox
import time as time_module
import threading

# ─── Intentar importar Spotify (opcional) ───────────────────────────────────
try:
    import spotipy
    from spotipy.oauth2 import SpotifyOAuth
    SPOTIFY_AVAILABLE = True
except ImportError:
    SPOTIFY_AVAILABLE = False

# ─── Tema global ────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ─── Paleta de colores ───────────────────────────────────────────────────────
COLORS = {
    "bg":           "#1c1812",
    "surface":      "#26211a",
    "surface2":     "#332c22",
    "accent":       "#e8845a",
    "accent2":      "#d4a96a",
    "accent3":      "#7faa80",
    "green":        "#7faa80",
    "text":         "#f5ede0",
    "text_dim":     "#8c7d6a",
    "work_badge":   "#7a3a1e",
    "rest_badge":   "#2e5230",
    "tomato":       "#e05533",
    "tomato_leaf":  "#5a8a3a",
    "gold":         "#d4a96a",
}

# ─── Temas por perfil × estado ───────────────────────────────────────────────
THEMES = {
    "estudio_trabajo": {
        "bg":            "#1c1812",
        "surface":       "#26211a",
        "surface2":      "#332c22",
        "accent":        "#e8845a",
        "accent2":       "#d4a96a",
        "text":          "#f5ede0",
        "text_dim":      "#8c7d6a",
        "progreso":      "#e8845a",
        "reloj":         "#f5ede0",
        "work_badge":    "#7a3a1e",
        "tomato_body":   "#e05533",
        "tomato_inner":  "#e8694a",
        "tomato_shine":  "#f5a080",
        "tomato_leaf":   "#5a8a3a",
    },
    "estudio_descanso": {
        "bg":            "#111820",
        "surface":       "#172030",
        "surface2":      "#1e2d3e",
        "accent":        "#5bbfaa",
        "accent2":       "#7ecfbc",
        "text":          "#e0f0ee",
        "text_dim":      "#5a8a82",
        "progreso":      "#5bbfaa",
        "reloj":         "#7ecfbc",
        "work_badge":    "#1e5248",
        "tomato_body":   "#2e7a6a",
        "tomato_inner":  "#3d9984",
        "tomato_shine":  "#80ccba",
        "tomato_leaf":   "#1a5a4a",
    },
    "trabajo_trabajo": {
        "bg":            "#0f1318",
        "surface":       "#161c24",
        "surface2":      "#1e2730",
        "accent":        "#5b9bd5",
        "accent2":       "#8ab4d4",
        "text":          "#dde8f0",
        "text_dim":      "#5a7080",
        "progreso":      "#5b9bd5",
        "reloj":         "#dde8f0",
        "work_badge":    "#1a3a5c",
        "tomato_body":   "#2a5a8a",
        "tomato_inner":  "#3a72aa",
        "tomato_shine":  "#7aaed4",
        "tomato_leaf":   "#2a6a5a",
    },
    "trabajo_descanso": {
        "bg":            "#130f1c",
        "surface":       "#1c1828",
        "surface2":      "#272035",
        "accent":        "#9b7fd4",
        "accent2":       "#b8a0e0",
        "text":          "#ede8f5",
        "text_dim":      "#7060a0",
        "progreso":      "#9b7fd4",
        "reloj":         "#b8a0e0",
        "work_badge":    "#3a2860",
        "tomato_body":   "#6a4aaa",
        "tomato_inner":  "#8060c0",
        "tomato_shine":  "#b090e0",
        "tomato_leaf":   "#3a5a3a",
    },
}

# ─── Logros disponibles ──────────────────────────────────────────────────────
LOGROS_POSIBLES = [
    {"id": "primer_ciclo",   "nombre": "🍅 Primer ciclo",         "desc": "Completaste tu primer pomodoro",       "req": lambda s, c: c >= 1},
    {"id": "cinco_ciclos",   "nombre": "🔥 En racha",             "desc": "5 ciclos en total",                    "req": lambda s, c: s['total_ciclos'] >= 5},
    {"id": "diez_ciclos",    "nombre": "💪 Imparable",            "desc": "10 ciclos en total",                   "req": lambda s, c: s['total_ciclos'] >= 10},
    {"id": "cincuenta",      "nombre": "⭐ Cincuentona",          "desc": "50 ciclos totales — sos una crack",    "req": lambda s, c: s['total_ciclos'] >= 50},
    {"id": "hora_seguida",   "nombre": "⏰ Una hora seguida",     "desc": "2 ciclos sin resetear",                "req": lambda s, c: c >= 2},
    {"id": "cuatro_ciclos",  "nombre": "🎯 Bloque completo",      "desc": "4 ciclos seguidos (un bloque entero)", "req": lambda s, c: c >= 4},
    {"id": "semana",         "nombre": "📅 Una semana",           "desc": "Racha de 7 días",                      "req": lambda s, c: s['racha_actual'] >= 7},
    {"id": "madrugadora",    "nombre": "🌙 Trasnochadora",        "desc": "Llegaste a usar esto muy tarde",       "req": lambda s, c: datetime.now().hour >= 23 or datetime.now().hour < 5},
    {"id": "spotify",        "nombre": "🎵 DJ Productiva",        "desc": "Conectaste Spotify",                   "req": lambda s, c: s.get('spotify_connected', False)},
    {"id": "notas",          "nombre": "✍️ Escritora",            "desc": "Guardaste tus primeras notas",         "req": lambda s, c: s.get('notas_guardadas', 0) >= 1},
]

# ─── Frases por estado ───────────────────────────────────────────────────────
FRASES_DESCANSO = [
    "Celu time 🌸",
    "Hora de ver reels✨",
    "Estirá el cuello, tomá agua y dame bola culiau💧",
    "Ese descanso lo merecés, wachin gil 💕",
    "Mirá una foto mia para descansar la vista🌿",
]


class PomodoroApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("🍅 Pomodoro para mi flacucha 💕")
        self.root.geometry("620x600")
        self.root.resizable(False, False)
        self.root.configure(fg_color=COLORS["bg"])

        # ── Spotify ──
        from dotenv import load_dotenv
        load_dotenv()
        self.SPOTIFY_CLIENT_ID     = os.getenv("SPOTIFY_CLIENT_ID", "")
        self.SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET", "")
        self.SPOTIFY_REDIRECT_URI  = os.getenv("SPOTIFY_REDIRECT_URI", "http://127.0.0.1:8889/callback")
        self.spotify   = None
        self.device_id = None

        # ── Config por defecto ──
        self.config = {
            'nombre_usuario': 'Pelu',
            'perfil_actual':  'estudio',
            'volumen_musica': 50,
            'musica_mute':    False,
            'spotify_connected': False,
            'playlist_actual': None,
            'notas': "📝 Anotá lo que quieras acá...",
            'notas_guardadas': 0,
            'tiempos': {
                'estudio': {'trabajo': 25, 'descanso_corto': 5,  'descanso_largo': 15, 'ciclos_para_largo': 4},
                'trabajo': {'trabajo': 45, 'descanso_corto': 10, 'descanso_largo': 20, 'ciclos_para_largo': 3},
            },
            'playlists': {
                'estudio': [
                    {'nombre': '📚 Lofi Study',      'uri': 'spotify:playlist:37i9dQZF1E4w6b8G6cjdzk'},
                    {'nombre': '🥾 Milo Ojota',      'uri': 'spotify:playlist:37i9dQZF1DZ06evO0CFC9z'},
                    {'nombre': '🎸 Rock Nacional',   'uri': 'spotify:playlist:37i9dQZF1DWSo7PX7dbgH8'},
                    {'nombre': '😌 Tranca',          'uri': 'spotify:playlist:37i9dQZF1E4sbZEU598ntn'},
                    {'nombre': '⚡ Metele Onda',     'uri': 'spotify:playlist:4dKxfv3W05UVpy9cYJ8qG2'},
                    {'nombre': '🍵 Hacete un técito', 'uri': 'spotify:playlist:37i9dQZF1DWTSkZ0cxkrLT'},
                ],
                'trabajo': [
                    {'nombre': '📚 Lofi Study',      'uri': 'spotify:playlist:37i9dQZF1E4w6b8G6cjdzk'},
                    {'nombre': '🥾 Milo Ojota',      'uri': 'spotify:playlist:37i9dQZF1DZ06evO0CFC9z'},
                    {'nombre': '🎸 Rock Nacional',   'uri': 'spotify:playlist:37i9dQZF1DWSo7PX7dbgH8'},
                    {'nombre': '😌 Tranca',          'uri': 'spotify:playlist:37i9dQZF1E4sbZEU598ntn'},
                    {'nombre': '⚡ Metele Onda',     'uri': 'spotify:playlist:4dKxfv3W05UVpy9cYJ8qG2'},
                    {'nombre': '🍵 Hacete un técito', 'uri': 'spotify:playlist:37i9dQZF1DWTSkZ0cxkrLT'},
                ],
            },
            'frases_personales': [
                "Mi mejor elección ❤️",
                "Acordate que yo soy un entrenador miserable, vos nos tenes que mantener 😊",
                "Cuanto amor hay en la paciencia 🌟",
                "¿Algún día te vas a dar cuenta? 💕",
                "Seguí así y antes van a llegar las 48hs ✨",
                "Vamos que la chata no se va a pagar sola 🌺",
                "Yo te adverti de todo esto 💖",
                "Dale, no aflojes culiau 💪",
                "Estoy orgulloso de vos, lo mejor siempre esta por venir 🌈",
                "Lo bueno siempre se hace esperar 🎯",
            ],
            'estadisticas': {
                'total_ciclos': 0,
                'total_minutos': 0,
                'dias_activos': [],
                'racha_actual': 0,
                'mejor_racha': 0,
                'logros_desbloqueados': [],
                'spotify_connected': False,
                'notas_guardadas': 0,
            },
            'frases_motivadoras': True,
        }
        self.cargar_configuracion()

        # ── Estado del timer ──
        self.contador_ciclos = 0
        self.en_trabajo      = True
        self.activo          = False
        self._after_id       = None
        self._alarma_activa  = False   # FIX: alarma en loop
        self.actualizar_tiempos_perfil()

        # ── Respiración ──
        self._respiracion_activa = False
        self._resp_fase          = 0
        self._resp_after_id      = None

        # ── Animación del tomate ──
        self._pulso_scale  = 1.0
        self._pulso_dir    = 1
        self._pulso_after  = None

        # ── Confetti ──
        self._confetti_particles = []
        self._confetti_after     = None
        self._confetti_activo    = False

        self.setup_ui()
        self.actualizar_display()

    # ════════════════════════════════════════════════════════════════════════
    #  HELPERS DE CONFIGURACIÓN
    # ════════════════════════════════════════════════════════════════════════

    def actualizar_tiempos_perfil(self):
        p = self.config['perfil_actual']
        t = self.config['tiempos'][p]
        self.tiempo_trabajo         = t['trabajo']          * 60
        self.tiempo_descanso_corto  = t['descanso_corto']   * 60
        self.tiempo_descanso_largo  = t['descanso_largo']   * 60
        self.ciclos_para_largo      = t['ciclos_para_largo']
        self.tiempo_actual          = self.tiempo_trabajo

    def cargar_configuracion(self):
        try:
            if os.path.exists('pomodoro_config.json'):
                with open('pomodoro_config.json', 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                    for k, v in saved.items():
                        if k == 'estadisticas' and isinstance(v, dict):
                            self.config['estadisticas'].update(v)
                        else:
                            self.config[k] = v
        except Exception:
            pass

    def guardar_configuracion(self):
        try:
            with open('pomodoro_config.json', 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    # ════════════════════════════════════════════════════════════════════════
    #  CONSTRUCCIÓN DE LA UI
    # ════════════════════════════════════════════════════════════════════════

    def setup_ui(self):
        wrap = ctk.CTkFrame(self.root, fg_color=COLORS["bg"])
        wrap.pack(fill="both", expand=True, padx=0, pady=0)

        # ── Header ──
        header = ctk.CTkFrame(wrap, fg_color=COLORS["surface"], height=42, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)

        self.label_titulo = ctk.CTkLabel(
            header,
            text=f"Para {self.config['nombre_usuario']} ❤️",
            font=ctk.CTkFont(family="Georgia", size=13, slant="italic"),
            text_color=COLORS["accent2"],
        )
        self.label_titulo.pack(side="left", padx=16)

        ctk.CTkButton(
            header, text="⚙", width=32, height=28, corner_radius=8,
            fg_color="transparent", hover_color=COLORS["surface2"],
            font=ctk.CTkFont(size=16), text_color=COLORS["text_dim"],
            command=self._abrir_config,
        ).pack(side="right", padx=8)

        self.perfil_var  = ctk.StringVar(value=self.config['perfil_actual'].capitalize())
        self.perfil_menu = ctk.CTkOptionMenu(
            header, values=["Estudio", "Trabajo"],
            variable=self.perfil_var, command=self.cambiar_perfil,
            fg_color=COLORS["work_badge"], button_color=COLORS["accent"],
            button_hover_color="#a0522d", width=110, height=26,
            font=ctk.CTkFont(family="Helvetica", size=11, weight="bold"),
            text_color=COLORS["text"],
        )
        self.perfil_menu.pack(side="right", padx=4)

        # ── Zona principal ──
        main = ctk.CTkFrame(wrap, fg_color="transparent")
        main.pack(fill="x", padx=20, pady=(14, 0))

        col_left = ctk.CTkFrame(main, fg_color="transparent", width=160)
        col_left.pack(side="left", padx=(0, 10))
        col_left.pack_propagate(False)

        self.canvas = ctk.CTkCanvas(col_left, width=155, height=160,
                                    bg=COLORS["bg"], highlightthickness=0)
        self.canvas.pack()
        self._dibujar_tomate(1.0)

        col_right = ctk.CTkFrame(main, fg_color="transparent")
        col_right.pack(side="left", fill="both", expand=True)

        self.label_estado = ctk.CTkLabel(
            col_right, text="💪 TIEMPO DE ESTUDIO",
            font=ctk.CTkFont(family="Helvetica", size=10, weight="bold"),
            fg_color=COLORS["work_badge"], text_color=COLORS["text"],
            corner_radius=6, height=20, width=200, anchor="center",
        )
        self.label_estado.pack(anchor="w", pady=(8, 0))

        self.label_tiempo = ctk.CTkLabel(
            col_right, text="25:00",
            font=ctk.CTkFont(family="Georgia", size=72, weight="bold"),
            text_color=COLORS["text"],
        )
        self.label_tiempo.pack(anchor="w", pady=(0, 0))

        self.frame_ciclos = ctk.CTkFrame(col_right, fg_color="transparent")
        self.frame_ciclos.pack(anchor="w")
        self._actualizar_bolitas()

        self.progreso = ctk.CTkProgressBar(
            col_right, width=330, height=6, corner_radius=3,
            progress_color=COLORS["accent"], fg_color=COLORS["surface2"],
        )
        self.progreso.pack(anchor="w", pady=(6, 0))
        self.progreso.set(0)

        # ── Controles ──
        pill = ctk.CTkFrame(wrap, fg_color=COLORS["surface2"], corner_radius=16)
        pill.pack(pady=(12, 0), padx=20, anchor="w")

        btn_cfg = dict(width=44, height=36, corner_radius=12,
                       font=ctk.CTkFont(size=15, weight="bold"),
                       fg_color="transparent")

        self.btn_play = ctk.CTkButton(pill, text="▶", command=self.iniciar,
                                      hover_color=COLORS["rest_badge"],
                                      text_color=COLORS["green"], **btn_cfg)
        self.btn_play.pack(side="left", padx=2, pady=4)

        self.btn_pause = ctk.CTkButton(pill, text="⏸", command=self.pausar,
                                       hover_color=COLORS["surface"],
                                       text_color=COLORS["accent2"],
                                       state="disabled", **btn_cfg)
        self.btn_pause.pack(side="left", padx=2, pady=4)

        self.btn_reset = ctk.CTkButton(pill, text="↺", command=self.reiniciar,
                                       hover_color=COLORS["surface"],
                                       text_color=COLORS["tomato"], **btn_cfg)
        self.btn_reset.pack(side="left", padx=2, pady=4)

        ctk.CTkLabel(pill, text="│", text_color=COLORS["text_dim"],
                     font=ctk.CTkFont(size=18), width=10).pack(side="left")

        self.btn_mute = ctk.CTkButton(pill, text="🔊", command=self.toggle_mute,
                                      hover_color=COLORS["surface"],
                                      text_color=COLORS["text_dim"], **btn_cfg)
        self.btn_mute.pack(side="left", padx=2, pady=4)

        self.slider_vol = ctk.CTkSlider(
            pill, from_=0, to=100,
            variable=ctk.DoubleVar(value=self.config['volumen_musica']),
            command=self.cambiar_volumen, width=80, height=8,
            progress_color=COLORS["accent2"], button_color=COLORS["accent"],
            fg_color=COLORS["surface"],
        )
        self.slider_vol.pack(side="left", padx=(0, 8), pady=4)

        # ── Tabs ──
        self.tabs = ctk.CTkTabview(
            wrap, width=580, height=220,
            fg_color=COLORS["surface"],
            segmented_button_fg_color=COLORS["surface2"],
            segmented_button_selected_color=COLORS["accent"],
            segmented_button_unselected_color=COLORS["surface2"],
            segmented_button_selected_hover_color="#b5623a",
            segmented_button_unselected_hover_color=COLORS["surface"],
        )
        self.tabs.pack(pady=(10, 0), padx=20)

        for tab in ["🎵 Música", "📅 Racha", "💌 Notas", "🏆 Logros & Stats"]:
            self.tabs.add(tab)

        self._setup_tab_spotify()
        self._setup_tab_racha()
        self._setup_tab_notas()
        self._setup_tab_logros()

        # ── Footer ──
        footer = ctk.CTkFrame(wrap, fg_color=COLORS["surface"], height=36, corner_radius=0)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self.label_frase = ctk.CTkLabel(
            footer,
            text=random.choice(self.config['frases_personales']),
            font=ctk.CTkFont(family="Georgia", size=10, slant="italic"),
            text_color=COLORS["accent2"],
        )
        self.label_frase.pack(side="left", padx=14)

        ctk.CTkLabel(
            footer, text="hecho por tu Super ❤️",
            font=ctk.CTkFont(size=9),
            text_color=COLORS["text_dim"],
        ).pack(side="right", padx=14)

    # ────────────────────────────────────────────────────────────────────────
    #  Tomate Canvas
    # ────────────────────────────────────────────────────────────────────────

    def _dibujar_tomate(self, scale=1.0):
        self.canvas.delete("all")
        t = getattr(self, '_tema_activo', THEMES["estudio_trabajo"])
        cx, cy = 78, 84
        r = int(58 * scale)

        shadow = "#0a0d0a" if t.get("bg") == THEMES["estudio_descanso"]["bg"] else "#0e0b08"
        self.canvas.create_oval(cx - r + 5, cy - r + 8, cx + r + 5, cy + r + 8,
                                fill=shadow, outline="")
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                                fill=t["tomato_body"], outline="")
        r2 = int(r * 0.75)
        self.canvas.create_oval(cx - r2, cy - r2, cx + r2, cy + r2,
                                fill=t["tomato_inner"], outline="")
        bx, by = cx - r // 3, cy - r // 3
        br = max(r // 5, 4)
        self.canvas.create_oval(bx - br, by - br, bx + br, by + br,
                                fill=t["tomato_shine"], outline="")
        self.canvas.create_arc(cx - 28, cy - r - 24, cx + 8, cy - r + 10,
                               start=30, extent=160,
                               fill=t["tomato_leaf"], outline="")
        self.canvas.create_arc(cx - 8, cy - r - 24, cx + 28, cy - r + 10,
                               start=-10, extent=160,
                               fill=t["tomato_leaf"], outline="")
        self.canvas.create_arc(cx - 10, cy - r - 20, cx + 10, cy - r + 4,
                               start=10, extent=160,
                               fill=t["tomato_leaf"], outline="")
        leaf_dark = "#1a4a3a" if "descanso" in getattr(self, '_tema_clave', 'estudio_trabajo') else "#3a6020"
        self.canvas.create_line(cx, cy - r - 14, cx, cy - r + 2,
                                fill=leaf_dark, width=3, capstyle="round")

    def _pulso_tomate(self):
        if not self.activo:
            self._dibujar_tomate(1.0)
            return
        self._pulso_scale += 0.004 * self._pulso_dir
        if self._pulso_scale >= 1.06:
            self._pulso_dir = -1
        elif self._pulso_scale <= 0.94:
            self._pulso_dir = 1
        self._dibujar_tomate(self._pulso_scale)
        self._pulso_after = self.root.after(40, self._pulso_tomate)

    # ────────────────────────────────────────────────────────────────────────
    #  Confetti
    # ────────────────────────────────────────────────────────────────────────

    def _lanzar_confetti(self):
        if self._confetti_after:
            self.root.after_cancel(self._confetti_after)

        self._confetti_canvas = ctk.CTkCanvas(
            self.root, bg=COLORS["bg"], highlightthickness=0,
            width=700, height=870,
        )
        self._confetti_canvas.place(x=0, y=0)
        self._confetti_canvas.lower()

        COLORES_CONFETTI = [
            "#c084fc", "#f472b6", "#fb923c", "#4ade80",
            "#fbbf24", "#60a5fa", "#f87171", "#a78bfa",
            "#34d399", "#fde68a",
        ]
        FORMAS = ["rect", "circle", "ribbon"]

        self._confetti_particles = []
        for _ in range(90):
            x    = random.randint(50, 650)
            y    = random.randint(-80, -5)
            vx   = random.uniform(-1.8, 1.8)
            vy   = random.uniform(3.5, 7.0)
            rot  = random.uniform(0, 360)
            vrot = random.uniform(-6, 6)
            w    = random.randint(7, 16)
            h    = random.randint(5, 10)
            color = random.choice(COLORES_CONFETTI)
            forma = random.choice(FORMAS)
            self._confetti_particles.append({
                "x": x, "y": y, "vx": vx, "vy": vy,
                "rot": rot, "vrot": vrot,
                "w": w, "h": h, "color": color,
                "forma": forma, "alpha": 1.0, "id": None,
            })

        self._confetti_activo = True
        self._animar_confetti()

    def _animar_confetti(self):
        if not self._confetti_activo:
            return
        try:
            self._confetti_canvas.delete("all")
        except Exception:
            return

        vivos = False
        for p in self._confetti_particles:
            p["x"]   += p["vx"]
            p["y"]   += p["vy"]
            p["vy"]  += 0.18
            p["vx"]  *= 0.995
            p["rot"] += p["vrot"]

            if p["y"] > 900:
                continue
            vivos = True

            if p["y"] > 700:
                p["alpha"] = max(0, 1.0 - (p["y"] - 700) / 200)

            cx, cy = p["x"], p["y"]
            ang = math.radians(p["rot"])
            hw, hh = p["w"] / 2, p["h"] / 2
            cos_a, sin_a = math.cos(ang), math.sin(ang)

            def rot_pt(dx, dy):
                return (cx + dx * cos_a - dy * sin_a,
                        cy + dx * sin_a + dy * cos_a)

            color = p["color"]

            if p["forma"] == "circle":
                r = p["w"] // 2
                self._confetti_canvas.create_oval(
                    cx - r, cy - r, cx + r, cy + r,
                    fill=color, outline=""
                )
            elif p["forma"] == "ribbon":
                pts = [rot_pt(-hw * 1.6, -hh * 0.4),
                       rot_pt( hw * 1.6, -hh * 0.4),
                       rot_pt( hw * 1.6,  hh * 0.4),
                       rot_pt(-hw * 1.6,  hh * 0.4)]
                flat = [c for pt in pts for c in pt]
                self._confetti_canvas.create_polygon(flat, fill=color, outline="")
            else:
                pts = [rot_pt(-hw, -hh), rot_pt(hw, -hh),
                       rot_pt(hw,  hh),  rot_pt(-hw, hh)]
                flat = [c for pt in pts for c in pt]
                self._confetti_canvas.create_polygon(flat, fill=color, outline="")

        if vivos:
            self._confetti_after = self.root.after(16, self._animar_confetti)
        else:
            self._detener_confetti()

    def _detener_confetti(self):
        self._confetti_activo = False
        if self._confetti_after:
            self.root.after_cancel(self._confetti_after)
            self._confetti_after = None
        try:
            self._confetti_canvas.destroy()
        except Exception:
            pass

    # ────────────────────────────────────────────────────────────────────────
    #  Bolitas de ciclos
    # ────────────────────────────────────────────────────────────────────────

    def _actualizar_bolitas(self):
        for w in self.frame_ciclos.winfo_children():
            w.destroy()
        ctk.CTkLabel(self.frame_ciclos, text="Ciclos: ",
                     font=ctk.CTkFont(size=11), text_color=COLORS["text_dim"]).pack(side="left")
        total = self.ciclos_para_largo
        for i in range(total):
            color = COLORS["accent"] if i < (self.contador_ciclos % total or (total if self.contador_ciclos > 0 and self.contador_ciclos % total == 0 else 0)) else COLORS["surface2"]
            ctk.CTkLabel(self.frame_ciclos, text="●", font=ctk.CTkFont(size=16),
                         text_color=color).pack(side="left", padx=1)
        ctk.CTkLabel(self.frame_ciclos,
                     text=f"  ({self.contador_ciclos} totales hoy)",
                     font=ctk.CTkFont(size=10), text_color=COLORS["text_dim"]).pack(side="left")

    # ════════════════════════════════════════════════════════════════════════
    #  TABS
    # ════════════════════════════════════════════════════════════════════════

    def _setup_tab_spotify(self):
        tab = self.tabs.tab("🎵 Música")

        if not SPOTIFY_AVAILABLE:
            ctk.CTkLabel(tab, text="spotipy no está instalado.\npip install spotipy",
                         text_color=COLORS["text_dim"],
                         font=ctk.CTkFont(size=12)).pack(expand=True)
            return

        self.btn_conectar = ctk.CTkButton(
            tab, text="🔌 CONECTAR SPOTIFY", command=self.conectar_spotify,
            fg_color="#1DB954", hover_color="#169c46", height=30,
            font=ctk.CTkFont(size=11, weight="bold"),
        )
        self.btn_conectar.pack(pady=(12, 6))

        self.playlist_var  = ctk.StringVar(value="Seleccioná una playlist...")
        self.playlist_menu = ctk.CTkComboBox(
            tab,
            values=[p['nombre'] for p in self.config['playlists'][self.config['perfil_actual']]],
            variable=self.playlist_var, command=self.seleccionar_playlist,
            width=300, height=28, state="disabled",
            border_color="#1DB954", button_color="#1DB954",
            fg_color=COLORS["surface2"],
        )
        self.playlist_menu.pack(pady=4)

        frame_sp = ctk.CTkFrame(tab, fg_color="transparent")
        frame_sp.pack(pady=6)

        self.btn_prev_sp = ctk.CTkButton(
            frame_sp, text="⏮", command=self.anterior_spotify,
            width=40, height=40, corner_radius=20,
            fg_color="#1DB954", font=ctk.CTkFont(size=14, weight="bold"),
            state="disabled",
        )
        self.btn_prev_sp.pack(side="left", padx=5)

        self.btn_play_sp = ctk.CTkButton(
            frame_sp, text="▶", command=self.play_pausa_spotify,
            width=40, height=40, corner_radius=20,
            fg_color="#1DB954", font=ctk.CTkFont(size=14, weight="bold"),
            state="disabled",
        )
        self.btn_play_sp.pack(side="left", padx=5)

        self.btn_next_sp = ctk.CTkButton(
            frame_sp, text="⏭", command=self.siguiente_spotify,
            width=40, height=40, corner_radius=20,
            fg_color="#1DB954", font=ctk.CTkFont(size=14, weight="bold"),
            state="disabled",
        )
        self.btn_next_sp.pack(side="left", padx=5)

        self.label_sp = ctk.CTkLabel(tab, text="⚡ Desconectado",
                                     font=ctk.CTkFont(size=10, slant="italic"),
                                     text_color=COLORS["text_dim"])
        self.label_sp.pack(pady=4)

    def _setup_tab_racha(self):
        tab = self.tabs.tab("📅 Racha")
        ctk.CTkLabel(tab, text="Días activos este mes",
                     font=ctk.CTkFont(size=11, weight="bold"),
                     text_color=COLORS["accent"]).pack(pady=(4, 2))

        self.frame_calendar = ctk.CTkFrame(tab, fg_color="transparent")
        self.frame_calendar.pack()

        self._dibujar_calendario()

        racha = self.config['estadisticas']['racha_actual']
        mejor = self.config['estadisticas']['mejor_racha']
        ctk.CTkLabel(tab,
                     text=f"🔥 Racha actual: {racha} días  ·  ⭐ Mejor racha: {mejor} días",
                     font=ctk.CTkFont(size=10), text_color=COLORS["text_dim"]).pack(pady=2)

    def _dibujar_calendario(self):
        for w in self.frame_calendar.winfo_children():
            w.destroy()

        hoy   = date.today()
        año   = hoy.year
        mes   = hoy.month
        dias_activos = set(self.config['estadisticas']['dias_activos'])

        import calendar
        primer_dia, total_dias = calendar.monthrange(año, mes)

        dias_semana = ["L", "M", "X", "J", "V", "S", "D"]
        for i, d in enumerate(dias_semana):
            ctk.CTkLabel(self.frame_calendar, text=d, width=26, height=16,
                         font=ctk.CTkFont(size=8, weight="bold"),
                         text_color=COLORS["text_dim"]).grid(row=0, column=i, padx=1, pady=0)

        dia = 1
        for semana in range(6):
            for col in range(7):
                if semana == 0 and col < primer_dia:
                    ctk.CTkLabel(self.frame_calendar, text="", width=26, height=22).grid(
                        row=semana+1, column=col, padx=1, pady=0)
                    continue
                if dia > total_dias:
                    break

                fecha_str = f"{año}-{mes:02d}-{dia:02d}"
                es_hoy    = (dia == hoy.day)
                activo    = fecha_str in dias_activos

                if es_hoy:
                    bg, tc = COLORS["accent"], "white"
                elif activo:
                    bg, tc = COLORS["green"], "black"
                else:
                    bg, tc = COLORS["surface2"], COLORS["text_dim"]

                ctk.CTkLabel(self.frame_calendar, text=str(dia),
                             width=26, height=22, corner_radius=5,
                             fg_color=bg, text_color=tc,
                             font=ctk.CTkFont(size=9, weight="bold" if es_hoy else "normal"),
                ).grid(row=semana+1, column=col, padx=1, pady=0)
                dia += 1
            if dia > total_dias:
                break

    def _setup_tab_notas(self):
        tab = self.tabs.tab("💌 Notas")
        ctk.CTkLabel(tab, text="💌 Mis Notas",
                     font=ctk.CTkFont(family="Georgia", size=12, weight="bold"),
                     text_color=COLORS["accent2"]).pack(pady=(4, 2))

        self.notas_text = ctk.CTkTextbox(
            tab, width=460, height=100,
            font=ctk.CTkFont(size=11),
            border_width=1, border_color=COLORS["accent2"],
            corner_radius=8, fg_color=COLORS["surface2"],
            text_color=COLORS["text"], wrap="word",
        )
        self.notas_text.pack(padx=10)
        self.notas_text.insert("1.0", self.config.get('notas', ""))

        frame_nb = ctk.CTkFrame(tab, fg_color="transparent")
        frame_nb.pack(pady=4)

        ctk.CTkButton(frame_nb, text="💾 Guardar", command=self.guardar_notas,
                      fg_color=COLORS["green"], hover_color="#16a34a",
                      width=110, height=26).pack(side="left", padx=4)
        ctk.CTkButton(frame_nb, text="🗑 Limpiar", command=self.limpiar_notas,
                      fg_color=COLORS["tomato"], hover_color="#dc2626",
                      width=90, height=26).pack(side="left", padx=4)

        self.label_nota_fecha = ctk.CTkLabel(tab, text="",
                                             font=ctk.CTkFont(size=9, slant="italic"),
                                             text_color=COLORS["text_dim"])
        self.label_nota_fecha.pack()
        self._actualizar_fecha_nota()

    def _setup_tab_logros(self):
        tab = self.tabs.tab("🏆 Logros & Stats")

        top = ctk.CTkFrame(tab, fg_color="transparent")
        top.pack(fill="x", padx=4, pady=(4, 0))

        ctk.CTkLabel(top, text="Logros",
                     font=ctk.CTkFont(family="Georgia", size=11, weight="bold"),
                     text_color=COLORS["accent2"]).pack(side="left")

        s = self.config['estadisticas']
        ctk.CTkLabel(top,
                     text=f"🍅 {s['total_ciclos']} ciclos  ·  🔥 {s['racha_actual']} días  ·  ⏱ {s['total_minutos']}m",
                     font=ctk.CTkFont(size=9), text_color=COLORS["text_dim"]).pack(side="right")

        self.frame_logros_scroll = ctk.CTkScrollableFrame(
            tab, width=530, height=148, fg_color="transparent",
        )
        self.frame_logros_scroll.pack(pady=(2, 4), fill="both", expand=True)
        self._refrescar_logros()

    def _refrescar_logros(self):
        for w in self.frame_logros_scroll.winfo_children():
            w.destroy()

        desbloqueados = self.config['estadisticas']['logros_desbloqueados']

        for logro in LOGROS_POSIBLES:
            unlocked = logro['id'] in desbloqueados
            bg = COLORS["gold"] if unlocked else COLORS["surface2"]
            tc = COLORS["bg"]   if unlocked else COLORS["text_dim"]

            row = ctk.CTkFrame(self.frame_logros_scroll, fg_color=bg, corner_radius=7)
            row.pack(fill="x", pady=1, padx=2)

            icono = logro['nombre'].split(" ")[0]
            ctk.CTkLabel(row, text=icono if unlocked else "🔒",
                         font=ctk.CTkFont(size=13), width=26).pack(side="left", padx=4)
            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(side="left", fill="x", expand=True, pady=2)
            ctk.CTkLabel(inner, text=" ".join(logro['nombre'].split(" ")[1:]),
                         font=ctk.CTkFont(size=10, weight="bold"),
                         text_color=tc, anchor="w").pack(anchor="w")
            ctk.CTkLabel(inner, text=logro['desc'],
                         font=ctk.CTkFont(size=9), text_color=tc, anchor="w").pack(anchor="w")

    def _refrescar_stats(self):
        pass

    def _abrir_config(self):
        win = ctk.CTkToplevel(self.root)
        win.title("⚙ Configuración")
        win.geometry("340x260")
        win.resizable(False, False)
        win.attributes('-topmost', True)
        win.configure(fg_color=COLORS["bg"])

        ctk.CTkLabel(win, text="Configuración",
                     font=ctk.CTkFont(family="Georgia", size=14, weight="bold"),
                     text_color=COLORS["accent"]).pack(pady=(16, 8))

        row1 = ctk.CTkFrame(win, fg_color="transparent")
        row1.pack(pady=4)
        ctk.CTkLabel(row1, text="Tu nombre:", width=90,
                     text_color=COLORS["text_dim"]).pack(side="left")
        self.nombre_entry = ctk.CTkEntry(row1, width=180, fg_color=COLORS["surface2"],
                                         border_color=COLORS["accent"])
        self.nombre_entry.insert(0, self.config['nombre_usuario'])
        self.nombre_entry.pack(side="left", padx=5)

        self.var_frases = ctk.BooleanVar(value=self.config['frases_motivadoras'])
        ctk.CTkCheckBox(win, text="Mostrar frases motivadoras",
                        variable=self.var_frases,
                        checkmark_color=COLORS["accent"],
                        hover_color=COLORS["accent"],
                        text_color=COLORS["text"]).pack(pady=6)

        self.modo_switch = ctk.CTkSwitch(win, text="Modo Oscuro",
                                         command=self._toggle_modo,
                                         onvalue="dark", offvalue="light",
                                         text_color=COLORS["text"])
        self.modo_switch.select()
        self.modo_switch.pack(pady=4)

        ctk.CTkButton(win, text="💾 Guardar",
                      command=lambda: [self.guardar_config_ui(), win.destroy()],
                      fg_color=COLORS["accent"], hover_color="#b5623a",
                      text_color=COLORS["bg"],
                      width=160, height=30,
                      font=ctk.CTkFont(weight="bold")).pack(pady=(10, 0))

    # ════════════════════════════════════════════════════════════════════════
    #  TEMA DINÁMICO
    # ════════════════════════════════════════════════════════════════════════

    def _aplicar_tema(self, estado):
        perfil = self.config['perfil_actual']
        clave  = f"{perfil}_{estado}"
        t = THEMES.get(clave, THEMES["estudio_trabajo"])

        self.root.configure(fg_color=t["bg"])

        todos_bg       = [th["bg"]      for th in THEMES.values()]
        todos_surface  = [th["surface"] for th in THEMES.values()]
        todos_surface2 = [th["surface2"]for th in THEMES.values()]

        def _repintar(widget):
            try:
                if widget.__class__.__name__ == "CTkFrame":
                    cfg = widget.cget("fg_color")
                    actual = cfg if isinstance(cfg, str) else (cfg[0] if cfg else "")
                    if actual in todos_bg:
                        widget.configure(fg_color=t["bg"])
                    elif actual in todos_surface:
                        widget.configure(fg_color=t["surface"])
                    elif actual in todos_surface2:
                        widget.configure(fg_color=t["surface2"])
            except Exception:
                pass
            for child in widget.winfo_children():
                _repintar(child)

        _repintar(self.root)

        self.canvas.configure(bg=t["bg"])
        self.label_tiempo.configure(text_color=t["reloj"])
        self.progreso.configure(progress_color=t["progreso"], fg_color=t["surface2"])
        self.label_frase.configure(text_color=t["accent2"])
        self.label_titulo.configure(text_color=t["accent2"])

        self._tema_activo = t
        self._tema_clave  = clave
        COLORS["work_badge"] = t["work_badge"]

        self._dibujar_tomate(self._pulso_scale)

        for k in ("bg", "surface", "surface2", "accent", "accent2", "text", "text_dim"):
            COLORS[k] = t[k]

    # ════════════════════════════════════════════════════════════════════════
    #  TIMER
    # ════════════════════════════════════════════════════════════════════════

    def actualizar_display(self):
        m = self.tiempo_actual // 60
        s = self.tiempo_actual % 60
        self.label_tiempo.configure(text=f"{m:02d}:{s:02d}")

        total = self.tiempo_trabajo if self.en_trabajo else (
            self.tiempo_descanso_largo
            if self.contador_ciclos % self.ciclos_para_largo == 0 and self.contador_ciclos > 0
            else self.tiempo_descanso_corto
        )
        self.progreso.set((total - self.tiempo_actual) / total if total else 0)

    def _tick(self):
        if not self.activo:
            return
        if self.tiempo_actual > 0:
            self.tiempo_actual -= 1
            self.actualizar_display()
            self._after_id = self.root.after(1000, self._tick)
        else:
            self._cambiar_modo()

    def iniciar(self):
        self._detener_alarma()   # FIX: detener alarma al presionar play
        self.activo = True
        self.btn_play.configure(state="disabled")
        self.btn_pause.configure(state="normal")
        if self._pulso_after:
            self.root.after_cancel(self._pulso_after)
        self._pulso_tomate()
        self._tick()

    def pausar(self):
        self._detener_alarma()   # FIX: detener alarma al presionar pause
        self.activo = False
        if self._after_id:
            self.root.after_cancel(self._after_id)
        if self._pulso_after:
            self.root.after_cancel(self._pulso_after)
        self._dibujar_tomate(1.0)
        self.btn_play.configure(state="normal")
        self.btn_pause.configure(state="disabled")

    def reiniciar(self):
        self._detener_alarma()   # FIX: detener alarma al presionar reset
        self.pausar()
        self.en_trabajo      = True
        self.contador_ciclos = 0
        self.actualizar_tiempos_perfil()
        self._parar_respiracion()
        self._detener_confetti()
        self._aplicar_tema("trabajo")
        self.label_estado.configure(
            text=f"💪 TIEMPO DE {self.config['perfil_actual'].upper()}",
            fg_color=COLORS["work_badge"],
        )
        self._actualizar_bolitas()
        self.actualizar_display()
        if self.config['frases_motivadoras']:
            self.label_frase.configure(text=random.choice(self.config['frases_personales']))

    def _cambiar_modo(self):
        self.activo = False
        self._parar_respiracion()
        self.btn_play.configure(state="normal")
        self.btn_pause.configure(state="disabled")
        self._dibujar_tomate(1.0)
        self._iniciar_alarma()   # FIX: arranca alarma en loop en lugar de un beep único

        if self.en_trabajo:
            self.contador_ciclos += 1
            stats = self.config['estadisticas']
            stats['total_ciclos']   += 1
            stats['total_minutos']  += self.tiempo_trabajo // 60
            self._actualizar_dia_activo()
            self._verificar_logros()
            self._actualizar_bolitas()
            self._refrescar_stats()

            if self.contador_ciclos % self.ciclos_para_largo == 0:
                self.tiempo_actual = self.tiempo_descanso_largo
                self.en_trabajo    = False
                self._aplicar_tema("descanso")
                self.label_estado.configure(text="🌿 DESCANSO LARGO", fg_color=COLORS["work_badge"])
                self._notificar(f"🎉 ¡Bloque completo! Merecés este descanso 🌟")
                self.root.after(200, self._lanzar_confetti)
            else:
                self.tiempo_actual = self.tiempo_descanso_corto
                self.en_trabajo    = False
                self._aplicar_tema("descanso")
                self.label_estado.configure(text="☕ DESCANSO CORTO", fg_color=COLORS["work_badge"])
                self._notificar(f"☕ Descanso de {self.tiempo_descanso_corto//60} min")

            self._iniciar_respiracion()
        else:
            self.en_trabajo    = True
            self.tiempo_actual = self.tiempo_trabajo
            self._aplicar_tema("trabajo")
            self.label_estado.configure(
                text=f"💪 TIEMPO DE {self.config['perfil_actual'].upper()}",
                fg_color=COLORS["work_badge"],
            )
            self._notificar("⏰ ¡A trabajar! No aflojes culiau 💪")

        if self.config['frases_motivadoras']:
            self.label_frase.configure(
                text=random.choice(
                    FRASES_DESCANSO if not self.en_trabajo
                    else self.config['frases_personales']
                )
            )
        self.actualizar_display()
        self.guardar_configuracion()

    # ════════════════════════════════════════════════════════════════════════
    #  ALARMA EN LOOP — FIX NUEVO
    # ════════════════════════════════════════════════════════════════════════

    def _iniciar_alarma(self):
        """Arranca la alarma en loop en un hilo separado."""
        self._alarma_activa = True
        def _loop():
            while self._alarma_activa:
                try:
                    import winsound
                    winsound.Beep(880, 200)
                    time_module.sleep(0.1)
                    winsound.Beep(880, 200)
                    time_module.sleep(0.1)
                    winsound.Beep(1100, 500)
                except Exception:
                    try:
                        self.root.bell()
                    except Exception:
                        pass
                # Pausa entre repeticiones (3 segundos en pasos de 0.1s
                # para poder cortar rápido cuando se apaga la alarma)
                for _ in range(30):
                    if not self._alarma_activa:
                        break
                    time_module.sleep(0.1)
        threading.Thread(target=_loop, daemon=True).start()

    def _detener_alarma(self):
        """Detiene la alarma."""
        self._alarma_activa = False

    # ════════════════════════════════════════════════════════════════════════
    #  RESPIRACIÓN GUIADA
    # ════════════════════════════════════════════════════════════════════════

    def _iniciar_respiracion(self):
        self._respiracion_activa = True
        self._resp_fase = 0
        self._ciclo_respiracion()

    def _ciclo_respiracion(self):
        if not self._respiracion_activa or self.en_trabajo:
            return
        fases = [
            ("🌬️ Inhala...  4 seg",  4000),
            ("⏸ Sostené... 4 seg",  4000),
            ("💨 Exhala...  6 seg",  6000),
        ]
        texto, duracion = fases[self._resp_fase]
        self.label_frase.configure(text=texto, text_color=COLORS["green"])
        self._resp_fase = (self._resp_fase + 1) % 3
        self._resp_after_id = self.root.after(duracion, self._ciclo_respiracion)

    def _parar_respiracion(self):
        self._respiracion_activa = False
        if self._resp_after_id:
            self.root.after_cancel(self._resp_after_id)
            self._resp_after_id = None
        self.label_frase.configure(text_color=COLORS["accent2"])

    # ════════════════════════════════════════════════════════════════════════
    #  SONIDO
    # ════════════════════════════════════════════════════════════════════════

    def _sonar_campana(self):
        """Método legacy — reemplazado por _iniciar_alarma, se mantiene por si acaso."""
        def _beep():
            try:
                import winsound
                winsound.Beep(880, 200)
                time_module.sleep(0.1)
                winsound.Beep(880, 200)
                time_module.sleep(0.1)
                winsound.Beep(1100, 500)
            except Exception:
                try:
                    self.root.bell()
                except Exception:
                    pass
        threading.Thread(target=_beep, daemon=True).start()

    # ════════════════════════════════════════════════════════════════════════
    #  ESTADÍSTICAS / RACHA
    # ════════════════════════════════════════════════════════════════════════

    def _actualizar_dia_activo(self):
        hoy = date.today().isoformat()
        dias = self.config['estadisticas']['dias_activos']
        if hoy not in dias:
            dias.append(hoy)

        from datetime import timedelta
        racha = 1
        d = date.today()
        while True:
            d -= timedelta(days=1)
            if d.isoformat() in dias:
                racha += 1
            else:
                break
        self.config['estadisticas']['racha_actual'] = racha
        self.config['estadisticas']['mejor_racha'] = max(
            racha, self.config['estadisticas']['mejor_racha']
        )
        self._dibujar_calendario()

    # ════════════════════════════════════════════════════════════════════════
    #  LOGROS
    # ════════════════════════════════════════════════════════════════════════

    def _verificar_logros(self):
        stats   = self.config['estadisticas']
        desbloq = stats['logros_desbloqueados']
        nuevo   = False

        for logro in LOGROS_POSIBLES:
            if logro['id'] not in desbloq:
                try:
                    if logro['req'](stats, self.contador_ciclos):
                        desbloq.append(logro['id'])
                        nuevo = True
                        self._notificar(f"🏆 Logro desbloqueado: {logro['nombre']}")
                except Exception:
                    pass

        if nuevo:
            self._refrescar_logros()

    # ════════════════════════════════════════════════════════════════════════
    #  SPOTIFY — FIX: forzar apertura de navegador + borrar cache corrupto
    # ════════════════════════════════════════════════════════════════════════

    def conectar_spotify(self):
        if not SPOTIFY_AVAILABLE:
            return
        self.btn_conectar.configure(text="⏳ Conectando...", state="disabled")
        threading.Thread(target=self._conectar_spotify_thread, daemon=True).start()

    def _conectar_spotify_thread(self):
        """Levanta un servidor local que captura el callback automáticamente."""
        import http.server
        import urllib.parse
        import webbrowser

        try:
            scope = "user-modify-playback-state user-read-playback-state streaming playlist-read-private"
            auth_manager = SpotifyOAuth(
                client_id=self.SPOTIFY_CLIENT_ID,
                client_secret=self.SPOTIFY_CLIENT_SECRET,
                redirect_uri=self.SPOTIFY_REDIRECT_URI,
                scope=scope,
                cache_path="spotify_token.cache",
                open_browser=False,
            )

            # Si hay token válido en cache, conectar directo
            token = auth_manager.get_cached_token()
            if token and not auth_manager.is_token_expired(token):
                self.spotify = spotipy.Spotify(auth_manager=auth_manager)
                devices = self.spotify.devices()
                if devices['devices']:
                    self.device_id = next(
                        (d['id'] for d in devices['devices'] if d['is_active']),
                        devices['devices'][0]['id']
                    )
                    self.config['estadisticas']['spotify_connected'] = True
                    self.config['spotify_connected'] = True
                    self.root.after(0, self._spotify_conectado_ok)
                    return

            # No hay token válido — autenticar con servidor local
            codigo_capturado = [None]

            class CallbackHandler(http.server.BaseHTTPRequestHandler):
                def do_GET(self):
                    parsed = urllib.parse.urlparse(self.path)
                    params = urllib.parse.parse_qs(parsed.query)
                    if 'code' in params:
                        codigo_capturado[0] = params['code'][0]
                    self.send_response(200)
                    self.send_header('Content-type', 'text/html; charset=utf-8')
                    self.end_headers()
                    self.wfile.write(
                        '<html><body style="background:#1c1812;color:#f5ede0;font-family:sans-serif;'
                        'display:flex;align-items:center;justify-content:center;height:100vh;margin:0">'
                        '<h2>&#x2705; Conectado! Podés cerrar esta pestaña.</h2>'
                        '</body></html>'.encode('utf-8')
                    )
                def log_message(self, *args):
                    pass

            server = http.server.HTTPServer(('127.0.0.1', 8889), CallbackHandler)
            server.timeout = 120

            auth_url = auth_manager.get_authorize_url()
            self.root.after(0, lambda: self._notificar("🌐 Abriendo navegador para autenticar..."))
            webbrowser.open(auth_url)

            while codigo_capturado[0] is None:
                server.handle_request()

            server.server_close()

            auth_manager.get_access_token(codigo_capturado[0])
            self.spotify = spotipy.Spotify(auth_manager=auth_manager)

            devices = self.spotify.devices()
            if devices['devices']:
                self.device_id = next(
                    (d['id'] for d in devices['devices'] if d['is_active']),
                    devices['devices'][0]['id']
                )
                self.config['estadisticas']['spotify_connected'] = True
                self.config['spotify_connected']                 = True
                self.root.after(0, self._spotify_conectado_ok)
            else:
                self.root.after(0, lambda: self._notificar("⚠️ Abrí Spotify en algún dispositivo primero"))
                self.root.after(0, lambda: self.btn_conectar.configure(
                    text="🔌 CONECTAR SPOTIFY", state="normal"))

        except Exception as e:
            msg = str(e)
            print(f"ERROR COMPLETO: {msg}")
            self.root.after(0, lambda: self._notificar(f"❌ Error Spotify: {msg[:60]}"))
            self.root.after(0, lambda: self.btn_conectar.configure(
                text="🔌 CONECTAR SPOTIFY", state="normal"))

    def _spotify_conectado_ok(self):
        """Actualiza la UI luego de una conexión exitosa — se llama desde el hilo principal."""
        self.playlist_menu.configure(state="normal")
        self.btn_play_sp.configure(state="normal")
        self.btn_prev_sp.configure(state="normal")
        self.btn_next_sp.configure(state="normal")
        self.btn_conectar.configure(text="✅ CONECTADO", fg_color="#169c46", state="disabled")
        self.label_sp.configure(text="🎵 Conectado a Spotify", text_color="#1DB954")
        self._notificar("🎵 Spotify conectado")
        self._verificar_logros()
        self.guardar_configuracion()
        self._cancion_after = None
        self._iniciar_actualizacion_cancion()

    def _iniciar_actualizacion_cancion(self):
        """Actualiza el label con la canción actual cada 5 segundos."""
        if not self.spotify:
            return
        try:
            pb = self.spotify.current_playback()
            if pb and pb.get('item'):
                cancion  = pb['item']['name']
                artista  = pb['item']['artists'][0]['name']
                self.label_sp.configure(
                    text=f"♪ {cancion} — {artista}",
                    text_color="#1DB954"
                )
            elif pb:
                self.label_sp.configure(text="⏸ En pausa", text_color="#1DB954")
        except Exception:
            pass
        self._cancion_after = self.root.after(5000, self._iniciar_actualizacion_cancion)

    def seleccionar_playlist(self, sel):
        if not self.spotify or not self.device_id:
            return
        perfil = self.config['perfil_actual']
        for pl in self.config['playlists'][perfil]:
            if pl['nombre'] == sel:
                try:
                    # Verificar que haya un dispositivo activo antes de mandar comandos
                    devices = self.spotify.devices()
                    active = next(
                        (d for d in devices['devices'] if d['is_active']), None
                    )
                    if not active:
                        self.spotify.transfer_playback(self.device_id, force_play=False)
                        time_module.sleep(1.0)

                    self.spotify.volume(int(self.config['volumen_musica']),
                                        device_id=self.device_id)
                    self.spotify.start_playback(device_id=self.device_id,
                                                context_uri=pl['uri'])
                    self.spotify.shuffle(True, device_id=self.device_id)
                    self.config['playlist_actual'] = pl
                    self.label_sp.configure(text=f"▶ {pl['nombre']}",
                                            text_color="#1DB954")
                    self.btn_play_sp.configure(text="⏸")
                except Exception as e:
                    msg = str(e)
                    if "403" in msg:
                        self._notificar("❌ Error 403: ¿Spotify Premium activo y abierto en el dispositivo?")
                    elif "404" in msg:
                        self._notificar("❌ No se encontró el dispositivo. Abrí Spotify primero.")
                    else:
                        self._notificar(f"❌ {msg[:60]}")
                break

    def siguiente_spotify(self):
        if not self.spotify:
            return
        try:
            self.spotify.next_track(device_id=self.device_id)
        except Exception:
            pass

    def anterior_spotify(self):
        if not self.spotify:
            return
        try:
            self.spotify.previous_track(device_id=self.device_id)
        except Exception:
            pass

    def play_pausa_spotify(self):
        if not self.spotify:
            return
        try:
            pb = self.spotify.current_playback()
            if pb and pb['is_playing']:
                self.spotify.pause_playback()
                self.btn_play_sp.configure(text="▶")
            else:
                self.spotify.start_playback()
                self.btn_play_sp.configure(text="⏸")
        except Exception:
            pass

    def toggle_mute(self):
        self.config['musica_mute'] = not self.config['musica_mute']
        mute = self.config['musica_mute']
        self.btn_mute.configure(text="🔇" if mute else "🔊")
        if self.spotify and self.device_id:
            try:
                self.spotify.volume(0 if mute else int(self.config['volumen_musica']),
                                    device_id=self.device_id)
            except Exception:
                pass
        self.guardar_configuracion()

    def cambiar_volumen(self, v):
        vol = int(float(v))
        self.config['volumen_musica'] = vol
        if self.spotify and self.device_id and not self.config['musica_mute']:
            try:
                self.spotify.volume(vol, device_id=self.device_id)
            except Exception:
                pass
        self.guardar_configuracion()

    # ════════════════════════════════════════════════════════════════════════
    #  NOTAS
    # ════════════════════════════════════════════════════════════════════════

    def guardar_notas(self):
        notas = self.notas_text.get("1.0", "end-1c").strip()
        if notas:
            self.config['notas'] = notas
            self.config['estadisticas']['notas_guardadas'] = \
                self.config['estadisticas'].get('notas_guardadas', 0) + 1
            self.guardar_configuracion()
            self._notificar("✅ Notas guardadas")
            self._actualizar_fecha_nota()
            self._verificar_logros()
        else:
            self._notificar("⚠️ Escribí algo primero")

    def limpiar_notas(self):
        if messagebox.askyesno("Limpiar notas", "¿Segura que querés limpiar todo?"):
            self.notas_text.delete("1.0", "end")
            self._notificar("🗑 Notas limpiadas")

    def _actualizar_fecha_nota(self):
        self.label_nota_fecha.configure(
            text=f"Guardado: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        )

    # ════════════════════════════════════════════════════════════════════════
    #  CONFIG
    # ════════════════════════════════════════════════════════════════════════

    def guardar_config_ui(self):
        self.config['nombre_usuario']     = self.nombre_entry.get()
        self.config['frases_motivadoras'] = self.var_frases.get()
        self.guardar_configuracion()
        self.label_titulo.configure(text=f"Para {self.config['nombre_usuario']} 💕")
        self._notificar("✅ Configuración guardada")

    def cambiar_perfil(self, sel):
        perfil = sel.lower()
        self.config['perfil_actual'] = perfil
        self.actualizar_tiempos_perfil()
        if hasattr(self, 'playlist_menu'):
            self.playlist_menu.configure(
                values=[p['nombre'] for p in self.config['playlists'][perfil]]
            )
        self.reiniciar()
        self.guardar_configuracion()

    def _toggle_modo(self):
        ctk.set_appearance_mode(self.modo_switch.get())

    # ════════════════════════════════════════════════════════════════════════
    #  NOTIFICACIÓN TOAST
    # ════════════════════════════════════════════════════════════════════════

    def _notificar(self, mensaje):
        toast = ctk.CTkToplevel(self.root)
        toast.overrideredirect(True)
        toast.attributes('-topmost', True)
        toast.configure(fg_color=COLORS["surface"])

        ctk.CTkLabel(toast, text=mensaje,
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color=COLORS["text"],
                     fg_color=COLORS["surface"],
                     corner_radius=10,
                     padx=18, pady=10).pack()

        toast.update_idletasks()
        w, h = toast.winfo_width(), toast.winfo_height()
        sw   = self.root.winfo_screenwidth()
        x    = sw - w - 30
        y    = 40
        toast.geometry(f"+{x}+{y}")

        toast.attributes('-alpha', 0.0)
        def fade(alpha, going_in):
            alpha = round(alpha + (0.08 if going_in else -0.08), 2)
            toast.attributes('-alpha', min(1.0, max(0.0, alpha)))
            if going_in and alpha < 1.0:
                toast.after(30, lambda: fade(alpha, True))
            elif going_in:
                toast.after(2200, lambda: fade(1.0, False))
            elif alpha > 0:
                toast.after(30, lambda: fade(alpha, False))
            else:
                try:
                    toast.destroy()
                except Exception:
                    pass
        fade(0.0, True)


# ─── Entry point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = PomodoroApp()
    app.root.mainloop()