"""
PyT Downloader - Script CLI legado (compatibilidade)
Usa a nova estrutura de módulos
"""

import subprocess
import os

from src.config.paths import PathConfig


def baixar_audio(url: str, output_dir: str = "."):
    """
    Baixa áudio de um vídeo do YouTube.
    
    Args:
        url: URL do vídeo
        output_dir: Diretório de saída
    """
    paths = PathConfig.get_executable_paths()

    YTDLP = paths['ytdlp']
    FFMPEG = paths['ffmpeg']
    DENO = paths['deno']

    if not YTDLP or not os.path.exists(YTDLP):
        print("❌ yt-dlp.exe não encontrado. Coloque-o na pasta bin/ ou no diretório atual.")
        return

    if not FFMPEG or not os.path.exists(FFMPEG):
        print("❌ ffmpeg.exe não encontrado. Coloque-o na pasta bin/ ou no diretório atual.")
        return

    output_template = os.path.join(output_dir, "%(title)s.%(ext)s")

    comando = [
        YTDLP,
        url,
        "-x",
        "--audio-format", "mp3",
        "--ffmpeg-location", FFMPEG,
        "-o", output_template,
        "--newline"
    ]

    # Adiciona DENO se disponível
    if DENO and os.path.exists(DENO):
        comando.extend(["--extractor-args", "youtube:js_engine=deno"])
        env = os.environ.copy()
        env["PATH"] = os.path.dirname(DENO) + ";" + env["PATH"]
    else:
        env = os.environ.copy()
        print("ℹ️ deno.exe não encontrado, usando engine padrão")

    subprocess.run(comando, env=env)


if __name__ == "__main__":
    url = input("URL do vídeo: ")
    baixar_audio(url)
    print("\n✔ Download concluído!")
