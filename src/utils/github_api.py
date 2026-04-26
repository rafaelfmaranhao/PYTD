"""
GitHub API Utils - Funções para interagir com a API do GitHub
"""

import json
from urllib import request


def get_latest_release(repo_url: str) -> tuple[str | None, dict | None]:
    """
    Obtém a última release de um repositório GitHub.
    
    Args:
        repo_url: URL do repositório GitHub
        
    Returns:
        Tuple com (tag_name, data_dict) ou (None, None) em caso de erro
    """
    try:
        api_url = repo_url.replace('github.com', 'api.github.com/repos')

        # Estratégia 1: API do GitHub sem autenticação
        req = request.Request(api_url, headers={
            'User-Agent': 'PyTDownloader',
            'Accept': 'application/vnd.github.v3+json'
        })
        with request.urlopen(req, timeout=15) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                if data and 'assets' in data and len(data['assets']) > 0:
                    return data.get('tag_name', 'unknown'), data

        # Estratégia 2: Tenta endpoint alternativo
        releases_url = api_url + '/releases/latest'
        req = request.Request(releases_url, headers={
            'User-Agent': 'PyTDownloader',
            'Accept': 'application/vnd.github.v3+json'
        })
        with request.urlopen(req, timeout=15) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                if data and 'assets' in data:
                    return data.get('tag_name', 'unknown'), data

        return None, None

    except Exception as e:
        print(f"⚠️ Erro ao acessar GitHub API: {e}")
        return None, None
