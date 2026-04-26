"""
Workers - Threads para atualização e download
"""

import os
import subprocess
from pathlib import Path
from PyQt6.QtCore import QThread, pyqtSignal

from src.config.paths import PathConfig
from src.utils.github_api import get_latest_release


class UpdaterWorker(QThread):
    """Worker para verificar e atualizar os executáveis"""

    progress = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, auto_download=False):
        super().__init__()
        self.bin_dir = os.path.join(os.getcwd(), 'bin')
        os.makedirs(self.bin_dir, exist_ok=True)
        self.auto_download = auto_download

    def download_file(self, url: str, destination: str) -> bool:
        """Baixa um arquivo"""
        try:
            from urllib import request
            
            with request.urlopen(url, timeout=60) as response:
                total_size = int(response.headers.get('content-length', 0))
                downloaded = 0
                last_percent = 0

                with open(destination, 'wb') as out_file:
                    while True:
                        chunk = response.read(8192)
                        if not chunk:
                            break
                        out_file.write(chunk)
                        downloaded += len(chunk)

                        if total_size > 0:
                            percent = int((downloaded / total_size) * 100)
                            if percent >= last_percent + 10:
                                last_percent = percent
                                self.progress.emit(f"   ⬇️ {percent}%...")
            return True
        except Exception:
            return False

    def download_ytdlp(self, asset: dict) -> bool:
        """Baixa yt-dlp.exe com todas as dependências"""
        ytdlp_path = os.path.join(self.bin_dir, 'yt-dlp.exe')

        if asset['name'].endswith('.zip'):
            temp_zip = os.path.join(self.bin_dir, 'yt-dlp_temp.zip')

            self.progress.emit("⬇️ Baixando yt-dlp...")
            if self.download_file(asset['browser_download_url'], temp_zip):
                try:
                    import zipfile
                    import shutil

                    self.progress.emit("📂 Extraindo yt-dlp...")

                    if os.path.exists(ytdlp_path):
                        os.remove(ytdlp_path)
                    internal_dir = os.path.join(self.bin_dir, '_internal')
                    if os.path.exists(internal_dir):
                        shutil.rmtree(internal_dir)

                    with zipfile.ZipFile(temp_zip, 'r') as z:
                        z.extractall(self.bin_dir)

                    os.remove(temp_zip)

                    if os.path.exists(ytdlp_path):
                        return True
                    else:
                        self.progress.emit("❌ yt-dlp.exe não encontrado após extração")
                        return False

                except Exception as e:
                    self.progress.emit(f"❌ Erro ao extrair yt-dlp: {e}")
                    if os.path.exists(temp_zip):
                        os.remove(temp_zip)
                    return False
            else:
                self.progress.emit("❌ Falha ao baixar yt-dlp")
                return False
        else:
            temp_path = os.path.join(self.bin_dir, asset['name'])

            self.progress.emit("⬇️ Baixando yt-dlp...")
            if self.download_file(asset['browser_download_url'], temp_path):
                if temp_path != ytdlp_path:
                    if os.path.exists(ytdlp_path):
                        os.remove(ytdlp_path)
                    os.rename(temp_path, ytdlp_path)
                return True
            else:
                self.progress.emit("❌ Falha ao baixar yt-dlp")
                return False

    def download_deno(self, asset: dict) -> bool:
        """Baixa e extrai deno.exe"""
        deno_zip = os.path.join(self.bin_dir, 'deno.zip')
        deno_exe = os.path.join(self.bin_dir, 'deno.exe')

        self.progress.emit("⬇️ Baixando deno...")
        if self.download_file(asset['browser_download_url'], deno_zip):
            self.progress.emit("📂 Extraindo deno.exe...")
            try:
                import zipfile
                with zipfile.ZipFile(deno_zip, 'r') as z:
                    z.extract('deno.exe', self.bin_dir)
                os.remove(deno_zip)
                return True
            except Exception as e:
                self.progress.emit(f"❌ Erro ao extrair deno: {e}")
                return False
        else:
            self.progress.emit("❌ Falha ao baixar deno")
            return False

    def should_update(self, tool_name: str, new_version: str) -> bool:
        """Pergunta ao usuário se deve atualizar"""
        return True

    def run(self):
        try:
            self.progress.emit("🔍 Verificando ferramentas...\n")

            # 1. yt-dlp
            paths = PathConfig.get_executable_paths()
            if not paths['ytdlp'] or not os.path.exists(paths['ytdlp']):
                self.progress.emit("📦 yt-dlp: Não encontrado")
                if self.auto_download:
                    self.progress.emit("⬇️ Baixando yt-dlp automaticamente...")
                    ytdlp_repo = "https://github.com/yt-dlp/yt-dlp"
                    tag, data = get_latest_release(ytdlp_repo)

                    if data and 'assets' in data:
                        ytdlp_asset = None
                        for asset in data['assets']:
                            if asset['name'] == 'yt-dlp_win.zip':
                                ytdlp_asset = asset
                                self.progress.emit(f"📦 Asset encontrado: {asset['name']} (completo)")
                                break
                            elif asset['name'] in ['yt-dlp.exe', 'yt-dlp_x86.exe']:
                                ytdlp_asset = asset
                                self.progress.emit(f"📦 Asset encontrado: {asset['name']}")

                        if ytdlp_asset:
                            if self.download_ytdlp(ytdlp_asset):
                                self.progress.emit("✅ yt-dlp instalado com sucesso!")
                            else:
                                self.progress.emit("❌ Falha ao baixar yt-dlp")
                        else:
                            self.progress.emit("❌ Não foi encontrar yt-dlp_win.zip ou yt-dlp.exe nas releases")
                else:
                    self.progress.emit("⚠️ yt-dlp não encontrado. Clique em 'Atualizar Ferramentas' para instalar.")
            else:
                self.progress.emit("📦 yt-dlp: Verificando atualização...")
                ytdlp_repo = "https://github.com/yt-dlp/yt-dlp"
                tag, data = get_latest_release(ytdlp_repo)

                if data and 'assets' in data:
                    current_version = subprocess.run(
                        [paths['ytdlp'], '--version'],
                        capture_output=True, text=True, timeout=10
                    )

                    if current_version.stdout.strip() != tag and tag:
                        self.progress.emit(f"📦 yt-dlp: Atualização disponível ({tag})")
                        if self.auto_download or self.should_update("yt-dlp", tag):
                            for asset in data['assets']:
                                if asset['name'] == 'yt-dlp_win.zip':
                                    if self.download_ytdlp(asset):
                                        self.progress.emit(f"✅ yt-dlp atualizado para {tag}")
                                    break
                            else:
                                for asset in data['assets']:
                                    if asset['name'] in ['yt-dlp.exe', 'yt-dlp_x86.exe']:
                                        if self.download_ytdlp(asset):
                                            self.progress.emit(f"✅ yt-dlp atualizado para {tag}")
                                        break
                    else:
                        self.progress.emit("✅ yt-dlp já está atualizado")
                else:
                    self.progress.emit("✅ yt-dlp encontrado")

            # 2. deno
            paths = PathConfig.get_executable_paths()
            if not paths['deno'] or not os.path.exists(paths['deno']):
                self.progress.emit("\n📦 deno: Não encontrado")
                if self.auto_download:
                    self.progress.emit("⬇️ Baixando deno automaticamente...")
                    deno_repo = "https://github.com/denoland/deno"
                    tag, data = get_latest_release(deno_repo)

                    if data and 'assets' in data:
                        for asset in data['assets']:
                            if 'deno-x86_64-pc-windows-msvc.zip' in asset['name']:
                                if self.download_deno(asset):
                                    self.progress.emit("✅ deno instalado com sucesso!")
                                else:
                                    self.progress.emit("❌ Falha ao baixar deno")
                                break
                        else:
                            self.progress.emit("❌ Não foi encontrar deno-x86_64-pc-windows-msvc.zip nos assets")
                    else:
                        self.progress.emit("❌ Não foi encontrar deno nas releases")
                else:
                    self.progress.emit("⚠️ deno não encontrado. Clique em 'Atualizar Ferramentas' para instalar.")
            else:
                self.progress.emit("\n📦 deno: Verificando atualização...")
                deno_repo = "https://github.com/denoland/deno"
                tag, data = get_latest_release(deno_repo)

                if data and 'assets' in data:
                    current_version = subprocess.run(
                        [paths['deno'], '--version'],
                        capture_output=True, text=True, timeout=10
                    )

                    if tag and not current_version.stdout.startswith(f'deno {tag}'):
                        self.progress.emit(f"📦 deno: Atualização disponível ({tag})")
                        if self.auto_download or self.should_update("deno", tag):
                            for asset in data['assets']:
                                if 'deno-x86_64-pc-windows-msvc.zip' in asset['name']:
                                    if self.download_deno(asset):
                                        self.progress.emit(f"✅ deno atualizado para {tag}")
                                    break
                    else:
                        self.progress.emit("✅ deno já está atualizado")
                else:
                    self.progress.emit("✅ deno encontrado")

            # 3. ffmpeg
            paths = PathConfig.get_executable_paths()
            self.progress.emit("\n📦 ffmpeg:")
            if paths['ffmpeg'] and os.path.exists(paths['ffmpeg']):
                self.progress.emit("✅ ffmpeg encontrado")
            else:
                self.progress.emit("⚠️ ffmpeg não encontrado")
                self.progress.emit("   Baixe manualmente em:")
                self.progress.emit("   https://github.com/BtbN/FFmpeg-Builds/releases")

            self.progress.emit("\n✅ Verificação concluída!")
            self.finished.emit(True, "Verificação concluída")

        except Exception as e:
            self.progress.emit(f"\n❌ Erro na verificação: {str(e)}")
            self.finished.emit(False, str(e))


class DownloadWorker(QThread):
    """Worker thread para executar download sem travar a interface"""

    progress = pyqtSignal(str)
    finished_signal = pyqtSignal(bool, str)

    def __init__(self, url: str, output_dir: str, audio_format: str = 'mp3'):
        super().__init__()
        self.url = url
        self.output_dir = output_dir
        self.audio_format = audio_format
        self._is_running = True

    def run(self):
        try:
            paths = PathConfig.get_executable_paths()

            YTDLP = paths['ytdlp']
            FFMPEG = paths['ffmpeg']
            DENO = paths['deno']

            if not YTDLP or not os.path.exists(YTDLP):
                self.finished_signal.emit(False, "yt-dlp.exe não encontrado. Coloque-o na pasta bin/ ou no diretório atual.")
                return

            if not FFMPEG or not os.path.exists(FFMPEG):
                self.finished_signal.emit(False, "ffmpeg.exe não encontrado. Coloque-o na pasta bin/ ou no diretório atual.")
                return

            os.makedirs(self.output_dir, exist_ok=True)

            output_template = os.path.join(self.output_dir, "%(title)s.%(ext)s")

            comando = [
                YTDLP,
                self.url,
                "-x",
                "--audio-format", self.audio_format,
                "--ffmpeg-location", FFMPEG,
                "-o", output_template,
                "--newline"
            ]

            if DENO and os.path.exists(DENO):
                comando.extend(["--extractor-args", "youtube:js_engine=deno"])
                env = os.environ.copy()
                env["PATH"] = os.path.dirname(DENO) + ";" + env["PATH"]
            else:
                env = os.environ.copy()
                self.progress.emit("ℹ️ deno.exe não encontrado, usando engine padrão")

            self.progress.emit("Iniciando download...")
            self.progress.emit(f"URL: {self.url}")
            self.progress.emit(f"Formato: {self.audio_format}")
            self.progress.emit(f"Destino: {self.output_dir}\n")

            process = subprocess.Popen(
                comando,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                env=env,
                cwd=os.getcwd()
            )

            if process.stdout:
                for line in process.stdout:
                    if not self._is_running:
                        process.terminate()
                        self.progress.emit("\nDownload cancelado pelo usuário.")
                        self.finished_signal.emit(False, "Cancelado pelo usuário")
                        return

                    line = line.strip()
                    if line:
                        self.progress.emit(line)

            process.wait()

            if process.returncode == 0:
                self.progress.emit("\n✔ Download concluído com sucesso!")
                self.finished_signal.emit(True, "Download concluído com sucesso!")
            else:
                self.progress.emit(f"\n✖ Erro no download. Código: {process.returncode}")
                self.finished_signal.emit(False, f"Erro no download (código {process.returncode})")

        except Exception as e:
            self.progress.emit(f"\n✖ Erro: {str(e)}")
            self.finished_signal.emit(False, f"Erro: {str(e)}")

    def stop(self):
        """Para o worker"""
        self._is_running = False
