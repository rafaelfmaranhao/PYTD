# 📦 PyT Downloader - Guia de Distribuição

## ✅ Build Path

```
dist/PyTDownloader/
├── PyTDownloader.exe          ← Executável principal
├── _internal/                  ← Dependências internas
└── bin/                        ← Ferramentas (yt-dlp, ffmpeg, deno)
```

## 🚀 Como Distribuir

### Opção 1: ZIP para compartilhamento
```bash
# Compacte a pasta inteira
cd dist
7z a PyTDownloader.zip PyTDownloader/
# ou use o Windows: clique direito → Enviar para → Pasta compactada
```

Envie o `PyTDownloader.zip` para outros usuários.

### Opção 2: Instalador (opcional)
Use ferramentas como:
- **Inno Setup** (gratuito): https://jrsoftware.org/isinfo.php
- **NSIS** (gratuito): https://nsis.sourceforge.io/

## 💻 Requisitos do Sistema

- **Windows 10 ou 11** (64-bit)
- **Não precisa instalar Python** - tudo está incluído!
- **Conexão com internet** (para download automático de atualizações)

## 📋 Instruções para o Usuário Final

1. **Extraia** o ZIP em uma pasta (ex: `C:\PyTDownloader\`)
2. **Execute** `PyTDownloader.exe`
3. **Na primeira execução**, o app baixará automaticamente:
   - yt-dlp (ferramenta de download)
   - deno (engine JavaScript)
4. **Cole a URL** do YouTube e clique em "Iniciar Download"

## 🔄 Atualizações Futuras

Para gerar uma nova versão:

```bash
# No diretório do projeto
python build_exe.py
```

O novo executável será gerado em `dist/PyTDownloader/`.

## ⚠️ Notas Importantes

- O antivírus pode alertar sobre o executável (falso positivo comum com PyInstaller)
- Informe aos usuários para adicionar à lista de exceções se necessário
- A pasta `bin/` contém ~330MB de ferramentas essenciais

## 📊 Tamanho Total

- **Executável + dependências**: ~95 MB
- **Com ferramentas (bin/)**: ~425 MB
- **Compactado (ZIP)**: ~150-200 MB

---

**Desenvolvido com ❤️ usando PyQt6 + PyInstaller**
