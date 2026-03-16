#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Playlist to MP3 Downloader
Programa portable para descargar playlists de YouTube en MP3
Compatible con Windows, Linux y macOS
"""

import os
import sys
import subprocess
import urllib.request
import zipfile
import shutil
from pathlib import Path

class YouTubeMP3Downloader:
    def __init__(self):
        self.script_dir = Path(__file__).parent.absolute()
        self.bin_dir = self.script_dir / "bin"
        self.downloads_dir = self.script_dir / "downloads"
        self.ffmpeg_dir = self.bin_dir / "ffmpeg"

        # Crear directorios necesarios
        self.bin_dir.mkdir(exist_ok=True)
        self.downloads_dir.mkdir(exist_ok=True)

    def check_yt_dlp(self):
        """Verifica si yt-dlp está instalado"""
        try:
            subprocess.run(["yt-dlp", "--version"], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    def install_yt_dlp(self):
        """Instala yt-dlp usando pip"""
        print("📦 Instalando yt-dlp...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "-U", "yt-dlp"], check=True)
            print("✅ yt-dlp instalado correctamente")
            return True
        except subprocess.CalledProcessError:
            print("❌ Error instalando yt-dlp. Intenta manualmente: pip install yt-dlp")
            return False

    def check_ffmpeg(self):
        """Verifica si ffmpeg está disponible"""
        # Primero verificar en el PATH del sistema
        if shutil.which("ffmpeg"):
            return True
        # Luego verificar en la carpeta bin local
        ffmpeg_exe = self.ffmpeg_dir / "bin" / "ffmpeg.exe"
        if os.name == 'nt':  # Windows
            return ffmpeg_exe.exists()
        else:  # Linux/Mac
            ffmpeg_exe = self.ffmpeg_dir / "bin" / "ffmpeg"
            return ffmpeg_exe.exists()

    def download_ffmpeg_windows(self):
        """Descarga ffmpeg portable para Windows"""
        print("📥 Descargando ffmpeg...")

        ffmpeg_url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
        zip_path = self.bin_dir / "ffmpeg.zip"

        try:
            # Descargar
            urllib.request.urlretrieve(ffmpeg_url, zip_path)
            print("📦 Extrayendo ffmpeg...")

            # Extraer
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.bin_dir)

            # Encontrar la carpeta extraída
            extracted_folders = [f for f in self.bin_dir.iterdir() if f.is_dir() and "ffmpeg" in f.name.lower()]
            if extracted_folders:
                # Renombrar a ffmpeg para consistencia
                if extracted_folders[0] != self.ffmpeg_dir:
                    if self.ffmpeg_dir.exists():
                        shutil.rmtree(self.ffmpeg_dir)
                    extracted_folders[0].rename(self.ffmpeg_dir)

            # Limpiar zip
            zip_path.unlink()
            print("✅ ffmpeg instalado correctamente")
            return True

        except Exception as e:
            print(f"❌ Error descargando ffmpeg: {e}")
            return False

    def get_ffmpeg_path(self):
        """Retorna la ruta al ejecutable de ffmpeg"""
        if os.name == 'nt':  # Windows
            return self.ffmpeg_dir / "bin" / "ffmpeg.exe"
        else:
            return self.ffmpeg_dir / "bin" / "ffmpeg"

    def setup_environment(self):
        """Configura el entorno y variables de PATH"""
        # Agregar ffmpeg al PATH para esta sesión
        ffmpeg_bin = self.ffmpeg_dir / "bin"
        if ffmpeg_bin.exists():
            os.environ["PATH"] = str(ffmpeg_bin) + os.pathsep + os.environ.get("PATH", "")

    def download_playlist(self, url, audio_quality="0"):
        """Descarga una playlist de YouTube en MP3"""

        if not self.check_yt_dlp():
            if not self.install_yt_dlp():
                print("❌ No se pudo instalar yt-dlp. Abortando.")
                return False

        if not self.check_ffmpeg():
            print("⚠️  ffmpeg no encontrado. Descargando...")
            if os.name == 'nt':
                if not self.download_ffmpeg_windows():
                    print("❌ No se pudo instalar ffmpeg. Abortando.")
                    return False
            else:
                print("❌ Por favor instala ffmpeg manualmente: sudo apt install ffmpeg")
                return False

        self.setup_environment()

        # Comando yt-dlp
        cmd = [
            "yt-dlp",
            "-x",  # Extraer audio
            "--audio-format", "mp3",
            "--audio-quality", audio_quality,
            "--yes-playlist",  # Descargar toda la playlist
            "--embed-thumbnail",  # Agregar portada
            "--add-metadata",  # Agregar metadatos
            "--ignore-errors",  # Continuar si hay errores
            "--continue",  # Reanudar descargas parciales
            "-o", str(self.downloads_dir / "%(title)s.%(ext)s"),
            url
        ]

        print(f"🎵 Iniciando descarga de playlist...")
        print(f"📁 Destino: {self.downloads_dir}")
        print(f"🔗 URL: {url}")
        print("-" * 50)

        try:
            subprocess.run(cmd, check=True)
            print("-" * 50)
            print(f"✅ Descarga completada. Archivos guardados en: {self.downloads_dir}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Error en la descarga: {e}")
            return False

    def run(self):
        """Interfaz principal"""
        print("=" * 60)
        print("🎵 YouTube Playlist to MP3 Downloader 🎵")
        print("=" * 60)
        print()

        # Verificar/instalar dependencias
        if not self.check_yt_dlp():
            print("⚠️  yt-dlp no encontrado. Instalando...")
            if not self.install_yt_dlp():
                input("Presiona Enter para salir...")
                return

        if not self.check_ffmpeg():
            print("⚠️  ffmpeg no encontrado.")
            if os.name == 'nt':
                print("Descargando ffmpeg portable...")
                if not self.download_ffmpeg_windows():
                    input("Presiona Enter para salir...")
                    return
            else:
                print("Por favor instala ffmpeg: sudo apt install ffmpeg")
                input("Presiona Enter para salir...")
                return

        print("✅ Todas las dependencias están listas!")
        print()

        # Pedir URL
        url = input("📝 Pega la URL de la playlist de YouTube: ").strip()

        if not url:
            print("❌ URL no válida")
            return

        if "playlist" not in url and "list=" not in url:
            confirm = input("⚠️  Esta URL no parece ser una playlist. ¿Continuar de todos modos? (s/n): ")
            if confirm.lower() != 's':
                return

        # Calidad de audio
        print()
        print("Selecciona la calidad de audio:")
        print("0 - Mejor calidad (recomendado)")
        print("1 - Alta calidad")
        print("2 - Calidad media")
        print("3 - Calidad estándar")

        quality = input("Calidad (0-3, Enter para 0): ").strip() or "0"

        print()
        self.download_playlist(url, quality)

        print()
        input("Presiona Enter para salir...")

def main():
    downloader = YouTubeMP3Downloader()
    downloader.run()

if __name__ == "__main__":
    main()
