"""
Main Window - Janela principal da aplicação
"""

import os
from datetime import datetime

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QProgressBar, QTextEdit,
    QFileDialog, QGroupBox, QMessageBox, QFrame, QComboBox
)
from PyQt6.QtCore import Qt, QSettings, QTimer
from PyQt6.QtGui import QFont

from src.config.paths import PathConfig
from src.core.workers import UpdaterWorker, DownloadWorker
from src.utils.validators import validate_youtube_url


class MainWindow(QMainWindow):
    """Janela principal da aplicação"""

    def __init__(self):
        super().__init__()
        self.settings = QSettings('PyTDownloader', 'PyTDownloader')
        self.worker = None
        self.updater_worker = None
        self.init_ui()
        self.load_settings()

        # Verifica e baixa ferramentas automaticamente ao iniciar
        QTimer.singleShot(1000, self.auto_check_and_download)

    def auto_check_and_download(self):
        """Verifica e baixa ferramentas automaticamente ao iniciar (sem perguntar)"""
        today = datetime.now().strftime('%Y-%m-%d')
        last_check = self.settings.value('last_update_check', '')

        # Só faz download automático uma vez por dia
        if last_check != today:
            paths = PathConfig.get_executable_paths()

            # Verifica se falta alguma ferramenta essencial
            missing_tools = []
            if not paths['ytdlp'] or not os.path.exists(paths['ytdlp']):
                missing_tools.append('yt-dlp')
            if not paths['deno'] or not os.path.exists(paths['deno']):
                missing_tools.append('deno')

            # Se faltam ferramentas, faz download automático
            if missing_tools:
                self.log_output.clear()
                self.log_output.append(f"📦 Detectado: {' e '.join(missing_tools)} não encontrado(s)")
                self.log_output.append("⬇️ Baixando automaticamente...\n")

                self.update_button.setEnabled(False)
                self.update_button.setText('⏳ Baixando...')

                self.updater_worker = UpdaterWorker(auto_download=True)
                self.updater_worker.progress.connect(self.append_log)
                self.updater_worker.finished.connect(lambda s, m: self.on_update_finished(s, m, show_message=False))
                self.updater_worker.start()

                self.settings.setValue('last_update_check', today)

    def init_ui(self):
        """Inicializa a interface gráfica"""
        self.setWindowTitle('PyT Downloader - YouTube Audio Downloader')
        self.setMinimumSize(700, 650)
        self.resize(750, 700)

        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout principal
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Header
        header_layout = QVBoxLayout()

        # Título e botão de atualização
        header_top = QHBoxLayout()

        title_label = QLabel('🎵 PyT Downloader')
        title_label.setFont(QFont('Segoe UI', 24, QFont.Weight.Bold))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet('color: #2c3e50; margin: 10px 0;')
        header_top.addWidget(title_label, 1)

        # Botão de atualização de ferramentas
        self.update_button = QPushButton('🔄 Atualizar Ferramentas')
        self.update_button.setFont(QFont('Segoe UI', 9))
        self.update_button.setFixedSize(160, 35)
        self.update_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.update_button.setToolTip('Verificar e atualizar yt-dlp, deno e ffmpeg')
        self.update_button.setStyleSheet("""
            QPushButton {
                background: #f39c12;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 5px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #e67e22;
            }
            QPushButton:pressed {
                background: #d35400;
            }
            QPushButton:disabled {
                background: #95a5a6;
            }
        """)
        self.update_button.clicked.connect(self.check_updates)
        header_top.addWidget(self.update_button, alignment=Qt.AlignmentFlag.AlignRight)

        header_layout.addLayout(header_top)

        subtitle = QLabel('Download de áudios do YouTube em alta qualidade')
        subtitle.setFont(QFont('Segoe UI', 11))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet('color: #7f8c8d; margin-bottom: 10px;')
        header_layout.addWidget(subtitle)
        main_layout.addLayout(header_layout)

        # Frame separador
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet('color: #bdc3c7;')
        main_layout.addWidget(line)

        # Grupo: Configuração de Download
        config_group = QGroupBox('⚙️ Configuração')
        config_group.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        config_layout = QVBoxLayout(config_group)
        config_layout.setSpacing(12)

        # URL Input
        url_layout = QHBoxLayout()
        url_label = QLabel('URL:')
        url_label.setFont(QFont('Segoe UI', 10))
        url_label.setMinimumWidth(50)
        url_layout.addWidget(url_label)

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText('Cole aqui a URL do vídeo do YouTube...')
        self.url_input.setFont(QFont('Segoe UI', 10))
        self.url_input.setMinimumHeight(35)
        self.url_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #bdc3c7;
                border-radius: 6px;
                padding: 5px 10px;
                background: white;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        url_layout.addWidget(self.url_input)
        config_layout.addLayout(url_layout)

        # Formato de áudio
        format_layout = QHBoxLayout()
        format_label = QLabel('Formato:')
        format_label.setFont(QFont('Segoe UI', 10))
        format_label.setMinimumWidth(50)
        format_layout.addWidget(format_label)

        self.format_combo = QComboBox()
        self.format_combo.addItems(['mp3', 'wav', 'aac', 'flac', 'm4a'])
        self.format_combo.setFont(QFont('Segoe UI', 10))
        self.format_combo.setMinimumHeight(35)
        self.format_combo.setCurrentText('mp3')
        self.format_combo.setStyleSheet("""
            QComboBox {
                border: 2px solid #bdc3c7;
                border-radius: 6px;
                padding: 5px 10px;
                background: white;
                color: #2c3e50;
            }
            QComboBox:focus {
                border: 2px solid #3498db;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 10px;
            }
        """)
        format_layout.addWidget(self.format_combo)
        format_layout.addStretch()
        config_layout.addLayout(format_layout)

        # Diretório de saída
        dir_layout = QHBoxLayout()
        dir_label = QLabel('Pasta:')
        dir_label.setFont(QFont('Segoe UI', 10))
        dir_label.setMinimumWidth(50)
        dir_layout.addWidget(dir_label)

        self.dir_input = QLineEdit()
        self.dir_input.setReadOnly(True)
        self.dir_input.setFont(QFont('Segoe UI', 10))
        self.dir_input.setMinimumHeight(35)
        self.dir_input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #bdc3c7;
                border-radius: 6px;
                padding: 5px 10px;
                background: #f8f9fa;
                color: #2c3e50;
            }
        """)
        dir_layout.addWidget(self.dir_input)

        self.dir_button = QPushButton('📁')
        self.dir_button.setFixedSize(40, 35)
        self.dir_button.setFont(QFont('Segoe UI', 10))
        self.dir_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.dir_button.setStyleSheet("""
            QPushButton {
                background: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #2980b9;
            }
            QPushButton:pressed {
                background: #21618c;
            }
        """)
        self.dir_button.clicked.connect(self.select_directory)
        dir_layout.addWidget(self.dir_button)
        config_layout.addLayout(dir_layout)

        main_layout.addWidget(config_group)

        # Grupo: Download
        download_group = QGroupBox('🚀 Download')
        download_group.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        download_layout = QVBoxLayout(download_group)
        download_layout.setSpacing(12)

        # Botão de download
        self.download_button = QPushButton('⬇️ Iniciar Download')
        self.download_button.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        self.download_button.setMinimumHeight(45)
        self.download_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.download_button.setStyleSheet("""
            QPushButton {
                background: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px;
            }
            QPushButton:hover {
                background: #229954;
            }
            QPushButton:pressed {
                background: #1e8449;
            }
            QPushButton:disabled {
                background: #95a5a6;
            }
        """)
        self.download_button.clicked.connect(self.start_download)
        download_layout.addWidget(self.download_button)

        # Botão de cancelar
        self.cancel_button = QPushButton('❌ Cancelar')
        self.cancel_button.setFont(QFont('Segoe UI', 11))
        self.cancel_button.setMinimumHeight(40)
        self.cancel_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_button.setVisible(False)
        self.cancel_button.setStyleSheet("""
            QPushButton {
                background: #e74c3c;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px;
            }
            QPushButton:hover {
                background: #c0392b;
            }
            QPushButton:pressed {
                background: #a93226;
            }
        """)
        self.cancel_button.clicked.connect(self.cancel_download)
        download_layout.addWidget(self.cancel_button)

        # Barra de progresso
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 4px;
                background: #ecf0f1;
            }
            QProgressBar::chunk {
                background: #3498db;
                border-radius: 4px;
            }
        """)
        download_layout.addWidget(self.progress_bar)

        main_layout.addWidget(download_group)

        # Grupo: Log
        log_group = QGroupBox('📋 Log de Atividades')
        log_group.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
        log_layout = QVBoxLayout(log_group)
        log_layout.setSpacing(8)

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setFont(QFont('Consolas', 9))
        self.log_output.setStyleSheet("""
            QTextEdit {
                border: 2px solid #bdc3c7;
                border-radius: 6px;
                padding: 10px;
                background: #f8f9fa;
                color: #2c3e50;
            }
        """)
        self.log_output.setMinimumHeight(200)
        self.log_output.setPlaceholderText('O log do download aparecerá aqui...')
        log_layout.addWidget(self.log_output)

        # Botão limpar log
        clear_log_button = QPushButton('🗑️ Limpar Log')
        clear_log_button.setFont(QFont('Segoe UI', 9))
        clear_log_button.setFixedHeight(30)
        clear_log_button.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_log_button.setStyleSheet("""
            QPushButton {
                background: #95a5a6;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 5px 15px;
            }
            QPushButton:hover {
                background: #7f8c8d;
            }
        """)
        clear_log_button.clicked.connect(lambda: self.log_output.clear())
        log_layout.addWidget(clear_log_button, alignment=Qt.AlignmentFlag.AlignRight)

        main_layout.addWidget(log_group)

        # Footer
        footer_label = QLabel('v1.0.0 | Desenvolvido com PyQt6')
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer_label.setStyleSheet('color: #95a5a6; font-size: 9px; margin-top: 5px;')
        main_layout.addWidget(footer_label)

    def load_settings(self):
        """Carrega configurações salvas"""
        last_dir = self.settings.value('download_directory', '')
        if last_dir and os.path.exists(last_dir):
            self.dir_input.setText(last_dir)
        else:
            default_dir = os.path.join(os.getcwd(), 'musicas')
            self.dir_input.setText(default_dir)

    def select_directory(self):
        """Abre diálogo para selecionar diretório"""
        directory = QFileDialog.getExistingDirectory(
            self,
            'Selecionar Pasta de Destino',
            self.dir_input.text()
        )
        if directory:
            self.dir_input.setText(directory)
            self.settings.setValue('download_directory', directory)

    def start_download(self):
        """Inicia o download"""
        url = self.url_input.text().strip()

        # Validações
        if not url:
            QMessageBox.warning(self, 'Erro', 'Por favor, insira uma URL válida.')
            return

        if not validate_youtube_url(url):
            QMessageBox.warning(
                self,
                'URL Inválida',
                'A URL informada não parece ser do YouTube.\n\nExemplos válidos:\n- https://www.youtube.com/watch?v=...\n- https://youtu.be/...'
            )
            return

        output_dir = self.dir_input.text().strip()
        if not output_dir:
            QMessageBox.warning(self, 'Erro', 'Por favor, selecione uma pasta de destino.')
            return

        audio_format = self.format_combo.currentText()

        # Atualiza UI
        self.download_button.setEnabled(False)
        self.download_button.setText('⏳ Baixando...')
        self.cancel_button.setVisible(True)
        self.progress_bar.setVisible(True)
        self.url_input.setEnabled(False)
        self.dir_button.setEnabled(False)
        self.format_combo.setEnabled(False)

        # Limpa log anterior
        self.log_output.clear()

        # Cria e inicia worker
        self.worker = DownloadWorker(url, output_dir, audio_format)
        self.worker.progress.connect(self.append_log)
        self.worker.finished_signal.connect(self.on_download_finished)
        self.worker.start()

    def cancel_download(self):
        """Cancela o download em andamento"""
        if self.worker and self.worker.isRunning():
            reply = QMessageBox.question(
                self,
                'Cancelar Download',
                'Deseja realmente cancelar o download?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.worker.stop()
                self.cancel_button.setEnabled(False)

    def append_log(self, message: str):
        """Adiciona mensagem ao log"""
        self.log_output.append(message)
        scrollbar = self.log_output.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def on_download_finished(self, success: bool, message: str):
        """Callback quando download termina"""
        # Restaura UI
        self.download_button.setEnabled(True)
        self.download_button.setText('⬇️ Iniciar Download')
        self.cancel_button.setVisible(False)
        self.progress_bar.setVisible(False)
        self.url_input.setEnabled(True)
        self.dir_button.setEnabled(True)
        self.format_combo.setEnabled(True)
        self.cancel_button.setEnabled(True)

        # Mostra resultado
        if success:
            QMessageBox.information(self, 'Sucesso', message)
        else:
            QMessageBox.critical(self, 'Erro', message)

    def check_updates(self, auto_download=True, show_message=True):
        """Verifica e atualiza as ferramentas automaticamente"""
        self.update_button.setEnabled(False)
        self.update_button.setText('⏳ Atualizando...')

        self.log_output.clear()
        self.log_output.append("🔍 Verificando e baixando ferramentas necessárias...\n")

        self.updater_worker = UpdaterWorker(auto_download=auto_download)
        self.updater_worker.progress.connect(self.append_log)
        self.updater_worker.finished.connect(lambda s, m: self.on_update_finished(s, m, show_message))
        self.updater_worker.start()

    def on_update_finished(self, success: bool, message: str, show_message=True):
        """Callback quando atualização de ferramentas termina"""
        self.update_button.setEnabled(True)
        self.update_button.setText('🔄 Atualizar Ferramentas')

        if show_message:
            if success:
                QMessageBox.information(
                    self,
                    'Atualização Concluída',
                    'As ferramentas foram verificadas e atualizadas com sucesso!\n\nVerifique o log para mais detalhes.'
                )
            else:
                QMessageBox.warning(
                    self,
                    'Erro na Atualização',
                    f'Ocorreu um erro ao atualizar as ferramentas:\n\n{message}\n\nVerifique o log para mais detalhes.'
                )

    def auto_check_updates(self):
        """Verificação automática de atualizações ao iniciar"""
        last_check = self.settings.value('last_update_check', '')
        today = datetime.now().strftime('%Y-%m-%d')

        if last_check != today:
            self.settings.setValue('last_update_check', today)
