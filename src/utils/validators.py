"""
Validators - Funções de validação
"""

import re


def validate_youtube_url(url: str) -> bool:
    """
    Valida se a URL é do YouTube.
    
    Args:
        url: URL para validar
        
    Returns:
        True se a URL é válida, False caso contrário
    """
    pattern = r'(https?://)?(www\.)?(youtube\.com|youtu\.be)/.+'
    return bool(re.match(pattern, url))
