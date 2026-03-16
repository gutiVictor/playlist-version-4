# 🎵 YouTube Playlist to MP3 Downloader

Programa portable para descargar playlists de YouTube en formato MP3 con la mejor calidad.

## 📦 Contenido

- `youtube_mp3_downloader.py` - Programa principal (Python)
- `iniciar.bat` - Ejecutable para Windows (doble clic)

## 🚀 Cómo usar

### En Windows:

1. **Crea una carpeta** para el programa (ej: `C:\YouTube-MP3`)
2. **Copia los archivos** `youtube_mp3_downloader.py` y `iniciar.bat` a esa carpeta
3. **Haz doble clic** en `iniciar.bat`
4. **Pega la URL** de tu playlist de YouTube
5. **Selecciona la calidad** de audio (0 = mejor calidad)
6. **Espera** a que termine la descarga
7. **Encuentra tus MP3** en la carpeta `downloads`

### En Linux/Mac:

```bash
# Navega a la carpeta
cd /ruta/al/programa

# Ejecuta
python3 youtube_mp3_downloader.py
```

## 📁 Estructura de carpetas

```
YouTube-MP3/
├── youtube_mp3_downloader.py   # Programa principal
├── iniciar.bat                 # Ejecutador Windows
├── bin/                        # Dependencias (ffmpeg)
│   └── ffmpeg/
└── downloads/                  # Aquí se guardan los MP3
    ├── Cancion 1.mp3
    ├── Cancion 2.mp3
    └── ...
```

## ✅ Características

- ✅ **Portable**: No requiere instalación, todo queda en la carpeta
- ✅ **Auto-instalación**: Descarga e instala ffmpeg automáticamente
- ✅ **Reanudable**: Si se corta la descarga, continúa donde quedó
- ✅ **Metadatos**: Guarda título, artista y portada del video
- ✅ **Manejo de errores**: Continúa descargando aunque falle algún video
- ✅ **Calidad configurable**: De 0 (mejor) a 3 (estándar)

## ⚙️ Requisitos

- **Windows 10/11** o Linux/Mac
- **Python 3.7+** (solo la primera vez, luego es portable)
- **Conexión a Internet**

## 🔧 Solución de problemas

### "Python no está instalado"
- Descarga Python desde: https://python.org
- **IMPORTANTE**: Marca la casilla "Add Python to PATH" durante la instalación

### "Error de ffmpeg"
- El programa lo descarga automáticamente
- Si falla, descarga manualmente desde: https://www.gyan.dev/ffmpeg/builds/
- Extrae en la carpeta `bin/ffmpeg/`

### "No se encuentra yt-dlp"
- El programa lo instala automáticamente
- Si falla, ejecuta manualmente: `pip install yt-dlp`

## 📝 Comando manual (avanzado)

Si prefieres usar yt-dlp directamente:

```bash
yt-dlp -x --audio-format mp3 --audio-quality 0 --yes-playlist --embed-thumbnail --add-metadata "URL_PLAYLIST"
```

## ⚠️ Aviso legal

Este programa es para descargar contenido de dominio público o del cual poseas los derechos. Respeta las leyes de copyright de tu país.

## 🆕 Actualizaciones

Para actualizar el programa, solo reemplaza el archivo `youtube_mp3_downloader.py` con la nueva versión.

---
Creado con ❤️ para hacer la vida más fácil
