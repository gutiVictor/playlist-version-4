import os
import sys
import subprocess
import urllib.request
import zipfile
import shutil
import threading
from pathlib import Path

# --- DEPENDENCIAS AUTOMÁTICAS ---
def install_dependencies():
    deps = {"customtkinter": "customtkinter", "yt_dlp": "yt-dlp", "PIL": "pillow"}
    for module_name, pip_name in deps.items():
        try:
            __import__(module_name)
        except ImportError:
            print(f"📦 Instalando dependencia requerida: {pip_name}...")
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", pip_name], check=True)
            except subprocess.CalledProcessError:
                print(f"❌ Error al instalar {pip_name}.")

install_dependencies()

import customtkinter as ctk
from tkinter import messagebox, filedialog
import yt_dlp

# Configuración de CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class YouTubeDownloaderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("YouTube MP3 Portable Downloader")
        self.geometry("650x480")
        self.resizable(False, False)

        # Manejo correcto de rutas para PyInstaller
        if getattr(sys, 'frozen', False):
            # Si corre como .exe, usar el directorio del .exe como base
            self.script_dir = Path(sys.executable).parent.absolute()
        else:
            # Si corre como script, usar el directorio de __file__
            self.script_dir = Path(__file__).parent.absolute()
            
        self.bin_dir = self.script_dir / "bin"
        self.downloads_dir = self.script_dir / "downloads"
        self.ffmpeg_dir = self.bin_dir / "ffmpeg"
        
        self.bin_dir.mkdir(exist_ok=True)
        self.downloads_dir.mkdir(exist_ok=True)

        self.is_downloading = False

        self.setup_ui()
        
        # Verificar ffmpeg de fondo al iniciar
        threading.Thread(target=self.init_ffmpeg, daemon=True).start()

    def setup_ui(self):
        # Título
        self.title_label = ctk.CTkLabel(self, text="🎵 YouTube to MP3 Audaviall 🎵", font=ctk.CTkFont(size=26, weight="bold"))
        self.title_label.pack(pady=(25, 15))

        # URL
        self.url_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.url_frame.pack(fill="x", padx=40, pady=10)
        
        self.url_label = ctk.CTkLabel(self.url_frame, text="URL del video o playlist:", font=ctk.CTkFont(weight="bold"))
        self.url_label.pack(anchor="w")
        self.url_entry = ctk.CTkEntry(self.url_frame, placeholder_text="Ej: https://www.youtube.com/watch?v=...", width=500, height=35)
        self.url_entry.pack(fill="x", pady=(5, 0))

        # Opciones
        self.options_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.options_frame.pack(fill="x", padx=40, pady=15)
        
        # Calidad
        self.quality_label = ctk.CTkLabel(self.options_frame, text="Calidad de Audio:")
        self.quality_label.grid(row=0, column=0, sticky="w", pady=8, padx=(0, 10))
        
        self.quality_var = ctk.StringVar(value="Mejor Calidad (0)")
        self.quality_menu = ctk.CTkOptionMenu(self.options_frame, variable=self.quality_var, 
                                             values=["Mejor Calidad (0)", "Alta Calidad (1)", "Calidad Media (2)", "Calidad Estándar (3)"])
        self.quality_menu.grid(row=0, column=1, pady=8, sticky="w")

        # Destino
        self.dest_label = ctk.CTkLabel(self.options_frame, text="Carpeta Destino:")
        self.dest_label.grid(row=1, column=0, sticky="w", pady=8, padx=(0, 10))
        
        self.dest_button = ctk.CTkButton(self.options_frame, text="Cambiar Carpeta", width=130, command=self.choose_directory)
        self.dest_button.grid(row=1, column=1, pady=8, sticky="w")
        
        # Mostrar parte de la ruta
        short_path = str(self.downloads_dir)
        if len(short_path) > 35: short_path = "..." + short_path[-32:]
        self.dest_path_label = ctk.CTkLabel(self.options_frame, text=short_path, text_color="gray", font=ctk.CTkFont(size=11))
        self.dest_path_label.grid(row=1, column=2, sticky="w", pady=8, padx=10)

        # Barra de progreso y estado
        self.status_label = ctk.CTkLabel(self, text="Esperando URL...", text_color="gray", font=ctk.CTkFont(size=12))
        self.status_label.pack(pady=(20, 5))
        
        self.progress_bar = ctk.CTkProgressBar(self, width=540, height=12)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=5)

        # Botón Descargar
        self.download_button = ctk.CTkButton(self, text="🚀 Iniciar Descarga", font=ctk.CTkFont(size=16, weight="bold"), height=45, command=self.start_download)
        self.download_button.pack(pady=(20, 10))

    def choose_directory(self):
        folder_selected = filedialog.askdirectory(initialdir=self.downloads_dir)
        if folder_selected:
            self.downloads_dir = Path(folder_selected)
            short_path = str(self.downloads_dir)
            if len(short_path) > 35:
                short_path = "..." + short_path[-32:]
            self.dest_path_label.configure(text=short_path)

    def init_ffmpeg(self):
        """Verifica ffmpeg al abrir la app"""
        if not self.check_ffmpeg():
            self.after(0, self.update_status, "⚠️ Descargando ffmpeg necesario para conversión. Por favor espera...")
            self.after(0, lambda: self.download_button.configure(state="disabled"))
            
            if os.name == 'nt':
                success = self.download_ffmpeg_windows()
                if success:
                    self.after(0, self.update_status, "✅ Componentes listos para descargar.")
                    self.after(0, lambda: self.download_button.configure(state="normal"))
                else:
                    self.after(0, self.update_status, "❌ Error instalando controlador de audio (ffmpeg).")
            else:
                self.after(0, self.update_status, "❌ Instala ffmpeg manualmente en tu sistema (ej: sudo apt install ffmpeg)")
        else:
             self.after(0, self.update_status, "✅ Componentes listos.")

    def check_ffmpeg(self):
        if shutil.which("ffmpeg"):
            return True
        ffmpeg_exe = self.ffmpeg_dir / "bin" / ("ffmpeg.exe" if os.name == 'nt' else "ffmpeg")
        return ffmpeg_exe.exists()

    def download_ffmpeg_windows(self):
        ffmpeg_url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
        zip_path = self.bin_dir / "ffmpeg.zip"
        try:
            urllib.request.urlretrieve(ffmpeg_url, zip_path)
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.bin_dir)

            extracted_folders = [f for f in self.bin_dir.iterdir() if f.is_dir() and "ffmpeg" in f.name.lower()]
            if extracted_folders:
                if extracted_folders[0] != self.ffmpeg_dir:
                    if self.ffmpeg_dir.exists():
                        shutil.rmtree(self.ffmpeg_dir)
                    extracted_folders[0].rename(self.ffmpeg_dir)
            zip_path.unlink()
            return True
        except Exception as e:
            print(f"Error descargando ffmpeg: {e}")
            return False

    def setup_environment(self):
        ffmpeg_bin = self.ffmpeg_dir / "bin"
        if ffmpeg_bin.exists():
            os.environ["PATH"] = str(ffmpeg_bin) + os.pathsep + os.environ.get("PATH", "")

    def extract_quality(self):
        val = self.quality_var.get()
        if "0" in val: return "0"
        if "1" in val: return "1"
        if "2" in val: return "2"
        return "3"

    def progress_hook(self, d):
        if d['status'] == 'downloading':
            try:
                # Calculando porcentaje
                percent_str = d.get('_percent_str', '0.0%').strip()
                # Remover caracteres de color ANSI
                percent_str = ''.join(c for c in percent_str if c.isnumeric() or c == '.')
                if percent_str:
                    percent = float(percent_str) / 100.0
                    self.after(0, self.progress_bar.set, percent)
                
                speed = d.get('_speed_str', 'N/A')
                eta = d.get('_eta_str', 'N/A')
                title = d.get('info_dict', {}).get('title', 'Video')
                
                # Truncar título muy largo
                if len(title) > 35: title = title[:32] + "..."
                
                text = f"Descargando: {title} | Vel: {speed} | Faltan: {eta}"
                self.after(0, self.update_status, text)
            except Exception:
                pass
        
        elif d['status'] == 'finished':
            title = d.get('info_dict', {}).get('title', 'Video')
            self.after(0, self.update_status, f"⏱️ Convirtiendo a MP3 y agregando metadatos: {title}...")
            self.after(0, self.progress_bar.set, 1.0)

    def update_status(self, text):
        self.status_label.configure(text=text)

    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Falta URL", "Por favor ingresa una URL de YouTube válida.")
            return

        if self.is_downloading:
            return

        self.is_downloading = True
        self.download_button.configure(state="disabled", text="Descargando...")
        self.progress_bar.set(0)
        self.setup_environment()

        # Iniciar hilo de descarga en el fondo
        threading.Thread(target=self.download_thread, args=(url, self.extract_quality()), daemon=True).start()

    def download_thread(self, url, quality):
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': str(self.downloads_dir / '%(title)s.%(ext)s'),
                'yes_playlist': True,
                'ignoreerrors': True,
                'progress_hooks': [self.progress_hook],
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': quality, # 0, 1, 2, 3 (siendo 0 la mejor calidad)
                },
                {
                    'key': 'EmbedThumbnail',
                },
                {
                    'key': 'FFmpegMetadata',
                }],
                'writethumbnail': True,
                'quiet': True,
                'no_warnings': True
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
                
            self.after(0, self.finish_download, "✅ ¡Descarga y conversión completadas!")

        except Exception as e:
            self.after(0, self.finish_download, f"❌ Error: {str(e)}")

    def finish_download(self, end_message):
        self.is_downloading = False
        self.update_status(end_message)
        self.download_button.configure(state="normal", text="🚀 Iniciar Descarga")
        if "✅" in end_message:
            self.progress_bar.set(1.0)
            messagebox.showinfo("Completado", "¡Todas las descargas han terminado con éxito!")
        else:
            self.progress_bar.set(0)

if __name__ == "__main__":
    app = YouTubeDownloaderApp()
    app.mainloop()
