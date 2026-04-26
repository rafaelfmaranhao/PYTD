"""
Path Configuration - Gerencia os caminhos dos executáveis
"""

import os


class PathConfig:
    """Gerencia os caminhos dos executáveis, priorizando a pasta bin/"""

    @staticmethod
    def get_executable_paths() -> dict[str, str | None]:
        """
        Retorna os caminhos dos executáveis.
        
        Returns:
            Dict com os caminhos de 'ytdlp', 'ffmpeg' e 'deno'
        """
        base_dir = os.getcwd()
        bin_dir = os.path.join(base_dir, 'bin')

        # Cria pasta bin se não existir
        os.makedirs(bin_dir, exist_ok=True)

        paths = {
            'ytdlp': None,
            'ffmpeg': None,
            'deno': None
        }

        # Mapeamento dos nomes reais dos arquivos
        file_mapping = {
            'ytdlp': ['yt-dlp.exe', 'ytdlp.exe'],
            'ffmpeg': ['ffmpeg.exe'],
            'deno': ['deno.exe']
        }

        # Verifica primeiro na pasta bin/, depois no diretório principal
        for exe_key, possible_names in file_mapping.items():
            for filename in possible_names:
                bin_path = os.path.join(bin_dir, filename)
                main_path = os.path.join(base_dir, filename)

                if os.path.exists(bin_path):
                    paths[exe_key] = bin_path
                    break
                elif os.path.exists(main_path):
                    paths[exe_key] = main_path
                    break

        return paths
