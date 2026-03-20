# 🍅 Pomodoro App

Aplicación de productividad basada en la técnica Pomodoro, desarrollada en Python con interfaz gráfica personalizada, integración con Spotify y sistema de logros.

## ✨ Funcionalidades

- **Timer Pomodoro** con perfiles de Estudio y Trabajo
- **Temas visuales dinámicos** que cambian según el estado (trabajo/descanso)
- **Integración con Spotify** — reproducción de playlists, control de reproducción y visualización de la canción actual
- **Sistema de logros** desbloqueables según el progreso
- **Calendario de racha** con seguimiento de días activos
- **Respiración guiada** durante los descansos
- **Notas personales** guardadas entre sesiones
- **Alarma** al finalizar cada ciclo
- **Animación de confetti** al completar un bloque completo

## 🛠 Tecnologías

- Python 3.10+
- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) — interfaz gráfica
- [Spotipy](https://spotipy.readthedocs.io/) — integración con Spotify Web API
- [python-dotenv](https://pypi.org/project/python-dotenv/) — manejo de variables de entorno

## 📦 Instalación

1. Cloná el repositorio:
```bash
git clone https://github.com/tu-usuario/pomodoro-app.git
cd pomodoro-app
```

2. Instalá las dependencias:
```bash
pip install customtkinter spotipy python-dotenv
```

3. Creá un archivo `.env` en la raíz del proyecto con tus credenciales de Spotify:
```
SPOTIFY_CLIENT_ID=tu_client_id
SPOTIFY_CLIENT_SECRET=tu_client_secret
SPOTIFY_REDIRECT_URI=http://127.0.0.1:8889/callback
```

4. Corré la app:
```bash
python PomodoroPelu.py
```

## 🎵 Configuración de Spotify

Para usar la integración con Spotify necesitás:

1. Crear una app en [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Agregar `http://127.0.0.1:8889/callback` como Redirect URI en la configuración de la app
3. Copiar el **Client ID** y **Client Secret** al archivo `.env`
4. Agregar los usuarios que van a usar la app en **Settings → User Management** (límite de 25 usuarios en modo desarrollo)

> **Nota:** La integración con Spotify requiere cuenta **Premium** para el control de reproducción.

## 🚀 Uso

- **▶ / ⏸** — Iniciar o pausar el timer
- **↺** — Reiniciar el ciclo actual
- **🔊 / 🔇** — Silenciar/activar música
- La app cambia automáticamente entre modo trabajo y descanso al finalizar cada ciclo
- La alarma suena hasta que presionás cualquier botón

## 📁 Archivos importantes

| Archivo | Descripción |
|---|---|
| `.env` | Credenciales de Spotify (no subir a Git) |
| `pomodoro_config.json` | Configuración y estadísticas guardadas |
| `spotify_token.cache` | Token de autenticación de Spotify |

## 📄 Licencia

Proyecto personal de uso libre.
