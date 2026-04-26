# 🎵 PyT Downloader

Aplicação GUI profissional para download de áudios do YouTube em alta qualidade.

## ✨ Funcionalidades

- 🎨 Interface moderna e intuitiva com PyQt6
- 📥 Download de áudios em múltiplos formatos (MP3, WAV, AAC, FLAC, M4A)
- 📁 Seleção de pasta de destino personalizada
- 📋 Log de atividades em tempo real
- 💾 Salva última pasta utilizada automaticamente
- ⚡ Processamento em thread (não trava a interface)
- ✅ Validação de URL do YouTube
- 🚫 Botão para cancelar download em andamento
- 🔄 Atualização automática de ferramentas

## 📋 Pré-requisitos

- **Python 3.10+** instalado
- **Conexão com internet** para download automático das ferramentas

## 🚀 Instalação

### 1. Instalar dependências do Python

```bash
pip install -r requirements.txt
```

### 2. Executar a aplicação (Download Automático)

```bash
python main.py
```

**Na primeira execução**, o aplicativo irá:
- ✅ Baixar automaticamente `yt-dlp.exe` para a pasta `bin/`
- ✅ Baixar automaticamente `deno.exe` para a pasta `bin/`
- ✅ Verificar se há `ffmpeg.exe` (se não encontrar, indica onde baixar)

### 3. (Opcional) Download Manual das Ferramentas

Se preferir fazer download manual, coloque os executáveis na pasta `bin/`:

- **yt-dlp.exe**: [Download aqui](https://github.com/yt-dlp/yt-dlp/releases/latest)
- **ffmpeg.exe**: [Download aqui](https://github.com/BtbN/FFmpeg-Builds/releases/latest)
- **deno.exe**: [Download aqui](https://github.com/denoland/deno/releases/latest)

## 🎮 Uso

### Modo GUI (Recomendado)

```bash
python main.py
```

### Modo CLI (Legacy)

```bash
python app.py <url>
```

### 🔄 Atualização de Ferramentas

A aplicação possui um **sistema de atualização automática**:

- **Ao iniciar**: Verifica e baixa automaticamente `yt-dlp` e `deno` se não os encontrar
- **Botão "Atualizar Ferramentas"**: Clique para verificar e instalar atualizações a qualquer momento
- **Uma vez por dia**: A verificação automática ocorre apenas uma vez por dia para não incomodar

## 📦 Compilar para EXE (Opcional)

Para criar um executável standalone:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "PyTDownloader" main.py
```

O executável estará na pasta `dist/`.

## 🎯 Formatos de Áudio Suportados

| Formato | Descrição | Uso |
|---------|-----------|-----|
| **MP3** | Mais compatível | Música, podcasts |
| **WAV** | Sem compressão | Edição de áudio |
| **AAC** | Melhor qualidade que MP3 | Streaming |
| **FLAC** | Lossless (sem perda) | Áudio Hi-Fi |
| **M4A** | Formato Apple | Dispositivos iOS |

## 🛠️ Estrutura do Projeto

```
pyt-downloader/
├── main.py              # Ponto de entrada da aplicação GUI
├── app.py               # Script CLI legado
├── requirements.txt     # Dependências Python
├── README.md            # Este arquivo
├── musicas/             # Pasta padrão de downloads
├── bin/                 # Ferramentas (yt-dlp, ffmpeg, deno)
└── src/                 # Código fonte organizado
    ├── __init__.py
    ├── config/          # Configurações
    │   ├── __init__.py
    │   └── paths.py     # Gerenciamento de caminhos
    ├── core/            # Lógica de negócio
    │   ├── __init__.py
    │   └── workers.py   # Threads de download e atualização
    ├── ui/              # Interface do usuário
    │   ├── __init__.py
    │   └── main_window.py  # Janela principal
    └── utils/           # Utilitários
        ├── __init__.py
        ├── github_api.py   # Funções para API do GitHub
        └── validators.py   # Validações de URL
```

## 📝 Recursos da Interface

- **Campo URL**: Cole o link do vídeo do YouTube
- **Formato**: Selecione o formato de áudio desejado
- **Pasta**: Escolha onde salvar os arquivos
- **Log**: Acompanhe o progresso do download em tempo real
- **Cancelar**: Interrompa downloads em andamento

## 🧪 Boas Práticas Utilizadas

- **Separação de responsabilidades**: Código organizado em módulos (config, core, ui, utils)
- **Type hints**: Tipagem estática para melhor legibilidade
- **Docstrings**: Documentação em todas as classes e funções
- **Single Responsibility**: Cada módulo tem uma responsabilidade única
- **DRY (Don't Repeat Yourself)**: Código reutilizado através de módulos
- **Interface gráfica responsiva**: Processamento em threads separadas

## ⚠️ Avisos Legais

- Respeite os direitos autorais dos conteúdos
- Use apenas para conteúdo permitido pelos termos de uso do YouTube
- Esta ferramenta é fornecida "como está", sem garantias

## 📄 Licença

MIT License - Use livremente para projetos pessoais.

## 🤝 Contribuindo

Sinta-se à vontade para abrir issues e pull requests!

---

**Desenvolvido com ❤️ usando PyQt6**
