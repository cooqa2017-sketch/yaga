"""Main window for the translator application"""

from PyQt5.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTextEdit,
    QLabel,
)
from PyQt5.QtCore import Qt


class MainWindow(QMainWindow):
    """Main application window"""

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("macOS M1 Translator Tool")
        self.setGeometry(100, 100, 800, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()

        # Title label
        title_label = QLabel("Text Translator")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title_label)

        # Input section
        input_label = QLabel("Enter text to translate:")
        layout.addWidget(input_label)

        self.input_text = QTextEdit()
        self.input_text.setPlaceholderText("Type text here...")
        layout.addWidget(self.input_text)

        # Output section
        output_label = QLabel("Translated text:")
        layout.addWidget(output_label)

        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setPlaceholderText("Translation will appear here...")
        layout.addWidget(self.output_text)

        # Button section
        button_layout = QHBoxLayout()

        translate_button = QPushButton("Translate")
        translate_button.clicked.connect(self.on_translate)
        button_layout.addWidget(translate_button)

        clear_button = QPushButton("Clear")
        clear_button.clicked.connect(self.on_clear)
        button_layout.addWidget(clear_button)

        layout.addLayout(button_layout)

        central_widget.setLayout(layout)

    def on_translate(self):
        """Handle translate button click"""
        text = self.input_text.toPlainText()
        if text:
            self.output_text.setText(f"Translation placeholder for: {text}")
        else:
            self.output_text.setText("Please enter some text to translate.")

    def on_clear(self):
        """Handle clear button click"""
        self.input_text.clear()
        self.output_text.clear()
