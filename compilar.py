import os
import sys
import subprocess
from pathlib import Path

def build_exe():
    print("=" * 50)
    print("⚙️ Preparando compilación con PyInstaller...")
    print("=" * 50)

    # Asegurar que pyinstaller está instalado
    try:
        import PyInstaller
    except ImportError:
        print("📦 Instalando PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)

    # Directorio actual
    current_dir = Path(__file__).parent.absolute()
    main_script = current_dir / "youtube_mp3_downloader_gui.py"

    if not main_script.exists():
        print(f"❌ Error: No se encontró el archivo principal: {main_script}")
        return

    # Comando de PyInstaller
    # --noconfirm: Sobreescribir output previo
    # --onedir: Crea una carpeta con el exe y dependencias (mejor para customtkinter que onedir)
    # --windowed: Ocultar la consola de comandos de fondo (es GUI)
    # --add-data: Incluir datos de CustomTkinter
    
    import customtkinter
    ctk_path = Path(customtkinter.__file__).parent.absolute()
    
    # Formato de add-data depende del SO: windows usa ;, linux usa :
    separator = ";" if os.name == "nt" else ":"
    ctk_data = f"{ctk_path}{separator}customtkinter/"

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--windowed", # No mostrar consola negra
        "--onedir",   # Un directorio con todo (es más rápido de iniciar y menos problemático para AV)
        "--name", "YouTube_MP3_Downloader",
        f"--add-data={ctk_data}",
    ]
    
    # Si descargaste ffmpeg localmente, incluirlo
    bin_folder = current_dir / "bin"
    if bin_folder.exists():
        cmd.append(f"--add-data={bin_folder}{separator}bin")
        
    cmd.append(str(main_script))

    print("🚀 Compilando... Esto puede tardar unos minutos.")
    try:
        subprocess.run(cmd, check=True)
        print("\n✅ ¡Compilación exitosa!")
        print(f"📁 Tu aplicación ejecutable está en la carpeta: {current_dir / 'dist' / 'YouTube_MP3_Downloader'}")
        
        # Limpiar carpetas temporales de PyInstaller
        build_dir = current_dir / "build"
        spec_file = current_dir / "YouTube_MP3_Downloader.spec"
        
        if build_dir.exists():
            import shutil
            shutil.rmtree(build_dir, ignore_errors=True)
        if spec_file.exists():
            spec_file.unlink()
            
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error durante la compilación: {e}")

if __name__ == "__main__":
    build_exe()
