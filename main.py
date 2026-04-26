"""
PyT Downloader - Aplicação GUI para download de áudios do YouTube
Ponto de entrada da aplicação
"""

import sys
from PyQt6.QtWidgets import QApplication

from src.ui.main_window import MainWindow


def main():
    """Ponto de entrada da aplicação"""
    app = QApplication(sys.argv)

    app.setStyle('Fusion')

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
