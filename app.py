import subprocess
import os

YTDLP = os.path.join(os.getcwd(), "yt-dlp.exe")
FFMPEG = os.path.join(os.getcwd(), "ffmpeg.exe")
DENO = os.path.join(os.getcwd(), "deno.exe")

def baixar_audio(url):
    comando = [
        YTDLP,
        url,
        "-x",
        "--audio-format", "mp3",
        "--ffmpeg-location", FFMPEG,
        "--extractor-args", "youtube:js_engine=deno",
        "-o", "%(title)s.%(ext)s"
    ]

    # Passa DENO no PATH local (garante detecção automática)
    env = os.environ.copy()
    env["PATH"] = os.getcwd() + ";" + env["PATH"]

    subprocess.run(comando, env=env)

if __name__ == "__main__":
    url = input("URL do vídeo: ")
    baixar_audio(url)
    print("\n✔ Download concluído!")
