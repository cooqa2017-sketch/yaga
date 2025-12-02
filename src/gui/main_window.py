"""Main window for the translator application"""

from PyQt5.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTextEdit,
    QLabel,
    QComboBox,
    QGroupBox,
    QStatusBar,
    QProgressBar,
    QSizePolicy,
    QGridLayout,
    QFrame,
    QFileDialog,
    QMessageBox,
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont, QIcon, QPixmap
import os
from datetime import datetime


class MainWindow(QMainWindow):
    """Main application window"""

    # Language options
    SOURCE_LANGUAGES = ["Auto-detect", "English", "Spanish", "French", "German", "Italian", 
                        "Portuguese", "Chinese (Simplified)", "Japanese", "Korean", 
                        "Russian", "Arabic", "Hindi", "Dutch", "Swedish"]
    
    TARGET_LANGUAGES = ["English", "Spanish", "French", "German", "Italian", "Portuguese", 
                        "Chinese (Simplified)", "Japanese", "Korean", "Russian", 
                        "Arabic", "Hindi", "Dutch", "Swedish"]
    
    ADAPTATION_STYLES = ["Formal", "Informal", "Neutral", "Professional", "Casual"]
    
    TARGET_AUDIENCES = ["General", "Business", "Academic", "Technical", 
                        "Marketing", "Legal", "Medical", "Creative"]

    def __init__(self):
        super().__init__()
        self.init_ui()
        self.setup_status_bar()

    def init_ui(self):
        """Initialize the user interface"""
        self.setWindowTitle("macOS M1 Translator Tool")
        self.setGeometry(100, 100, 1000, 700)
        self.setMinimumSize(800, 600)

        # Set application font for better macOS appearance
        font = QFont("SF Pro Display", 12) if os.name == 'darwin' else QFont("Arial", 10)
        self.setFont(font)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Create header section
        header_layout = self.create_header_section()
        main_layout.addLayout(header_layout)

        # Create controls section
        controls_layout = self.create_controls_section()
        main_layout.addLayout(controls_layout)

        # Create text areas section
        text_layout = self.create_text_section()
        main_layout.addLayout(text_layout)

        # Create buttons section
        buttons_layout = self.create_buttons_section()
        main_layout.addLayout(buttons_layout)

        central_widget.setLayout(main_layout)

    def create_header_section(self):
        """Create the header section with title"""
        layout = QHBoxLayout()
        
        title_label = QLabel("🌐 macOS M1 Translator Tool")
        title_label.setStyleSheet("""
            font-size: 20px; 
            font-weight: bold; 
            color: #2c3e50;
            margin-bottom: 10px;
        """)
        title_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(title_label)
        return layout

    def create_controls_section(self):
        """Create the controls section with language and style selectors"""
        controls_group = QGroupBox("Translation Settings")
        controls_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        
        layout = QGridLayout()
        layout.setSpacing(15)

        # Source language
        source_label = QLabel("Source Language:")
        self.source_lang_combo = QComboBox()
        self.source_lang_combo.addItems(self.SOURCE_LANGUAGES)
        self.source_lang_combo.setCurrentText("Auto-detect")
        self.source_lang_combo.setMinimumWidth(200)
        
        layout.addWidget(source_label, 0, 0)
        layout.addWidget(self.source_lang_combo, 0, 1)

        # Target language
        target_label = QLabel("Target Language:")
        self.target_lang_combo = QComboBox()
        self.target_lang_combo.addItems(self.TARGET_LANGUAGES)
        self.target_lang_combo.setCurrentText("Spanish")
        self.target_lang_combo.setMinimumWidth(200)
        
        layout.addWidget(target_label, 0, 2)
        layout.addWidget(self.target_lang_combo, 0, 3)

        # Adaptation style
        style_label = QLabel("Adaptation Style:")
        self.style_combo = QComboBox()
        self.style_combo.addItems(self.ADAPTATION_STYLES)
        self.style_combo.setCurrentText("Neutral")
        self.style_combo.setMinimumWidth(200)
        
        layout.addWidget(style_label, 1, 0)
        layout.addWidget(self.style_combo, 1, 1)

        # Target audience
        audience_label = QLabel("Target Audience:")
        self.audience_combo = QComboBox()
        self.audience_combo.addItems(self.TARGET_AUDIENCES)
        self.audience_combo.setCurrentText("General")
        self.audience_combo.setMinimumWidth(200)
        
        layout.addWidget(audience_label, 1, 2)
        layout.addWidget(self.audience_combo, 1, 3)

        # Add swap languages button
        swap_button = QPushButton("⇄")
        swap_button.setToolTip("Swap languages")
        swap_button.setMaximumWidth(40)
        swap_button.clicked.connect(self.swap_languages)
        layout.addWidget(swap_button, 0, 4)

        controls_group.setLayout(layout)
        
        final_layout = QVBoxLayout()
        final_layout.addWidget(controls_group)
        
        return final_layout

    def create_text_section(self):
        """Create the text input/output section"""
        layout = QHBoxLayout()
        layout.setSpacing(15)

        # Input section
        input_group = QGroupBox("Source Text")
        input_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        
        input_layout = QVBoxLayout()
        
        self.input_text = QTextEdit()
        self.input_text.setPlaceholderText("Enter text to translate here...")
        self.input_text.setMinimumHeight(200)
        self.input_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                font-size: 14px;
                line-height: 1.4;
            }
        """)
        self.input_text.textChanged.connect(self.update_char_count)
        
        # Character count label
        self.char_count_label = QLabel("0 characters")
        self.char_count_label.setStyleSheet("color: #7f8c8d; font-size: 11px;")
        self.char_count_label.setAlignment(Qt.AlignRight)
        
        input_layout.addWidget(self.input_text)
        input_layout.addWidget(self.char_count_label)
        input_group.setLayout(input_layout)

        # Output section
        output_group = QGroupBox("Translated Text")
        output_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        
        output_layout = QVBoxLayout()
        
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setPlaceholderText("Translation will appear here...")
        self.output_text.setMinimumHeight(200)
        self.output_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                font-size: 14px;
                line-height: 1.4;
                background-color: #f8f9fa;
            }
        """)
        
        output_layout.addWidget(self.output_text)
        output_group.setLayout(output_layout)

        layout.addWidget(input_group)
        layout.addWidget(output_group)

        return layout

    def create_buttons_section(self):
        """Create the action buttons section"""
        layout = QHBoxLayout()
        layout.setSpacing(10)

        # Translate button (primary action)
        self.translate_button = QPushButton("🚀 Translate")
        self.translate_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.translate_button.clicked.connect(self.on_translate)

        # Clear button
        clear_button = QPushButton("🗑️ Clear")
        clear_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:pressed {
                background-color: #a93226;
            }
        """)
        clear_button.clicked.connect(self.on_clear)

        # Save output button
        save_button = QPushButton("💾 Save Output")
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:pressed {
                background-color: #1e8449;
            }
        """)
        save_button.clicked.connect(self.on_save_output)

        # Add buttons to layout with spacing
        layout.addWidget(self.translate_button)
        layout.addWidget(clear_button)
        layout.addWidget(save_button)
        layout.addStretch()

        return layout

    def setup_status_bar(self):
        """Setup the status bar with status indicator and progress"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        # Status label
        self.status_label = QLabel("Ready")
        self.status_bar.addWidget(self.status_label)

        # Progress bar (hidden by default)
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setMaximumWidth(200)
        self.status_bar.addPermanentWidget(self.progress_bar)

        # Character count in status bar
        self.status_char_label = QLabel("0 chars")
        self.status_bar.addPermanentWidget(self.status_char_label)

    def swap_languages(self):
        """Swap source and target languages"""
        if self.source_lang_combo.currentText() != "Auto-detect":
            source = self.source_lang_combo.currentText()
            target = self.target_lang_combo.currentText()
            self.source_lang_combo.setCurrentText(target)
            self.target_lang_combo.setCurrentText(source)

    def on_translate(self):
        """Handle translate button click"""
        source_text = self.input_text.toPlainText()
        
        if not source_text.strip():
            self.show_status("Please enter some text to translate", "error")
            return

        # Get translation settings
        source_lang = self.source_lang_combo.currentText()
        target_lang = self.target_lang_combo.currentText()
        style = self.style_combo.currentText()
        audience = self.audience_combo.currentText()

        # Show progress
        self.show_progress("Translating...")
        
        # Simulate translation delay (placeholder)
        QTimer.singleShot(1500, lambda: self.complete_translation(source_text, source_lang, target_lang, style, audience))

    def complete_translation(self, source_text, source_lang, target_lang, style, audience):
        """Complete the translation with placeholder response"""
        # Placeholder translation logic
        placeholder_translation = f"[{target_lang} Translation - {style} - {audience}]\n\n{source_text}"
        
        self.output_text.setText(placeholder_translation)
        self.show_status(f"Translation complete: {source_lang} → {target_lang}", "success")
        self.hide_progress()

    def on_clear(self):
        """Handle clear button click"""
        self.input_text.clear()
        self.output_text.clear()
        self.update_char_count()
        self.show_status("Cleared", "info")

    def on_save_output(self):
        """Handle save output button click"""
        output_text = self.output_text.toPlainText()
        
        if not output_text.strip():
            self.show_status("No translation to save", "error")
            return

        # Generate default filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = f"translation_{timestamp}.txt"

        # Open file dialog
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Translation",
            default_filename,
            "Text Files (*.txt);;All Files (*)"
        )

        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"Translation saved at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"Source: {self.source_lang_combo.currentText()}\n")
                    f.write(f"Target: {self.target_lang_combo.currentText()}\n")
                    f.write(f"Style: {self.style_combo.currentText()}\n")
                    f.write(f"Audience: {self.audience_combo.currentText()}\n")
                    f.write("-" * 50 + "\n\n")
                    f.write("Original Text:\n")
                    f.write(self.input_text.toPlainText())
                    f.write("\n\n" + "-" * 50 + "\n\n")
                    f.write("Translated Text:\n")
                    f.write(output_text)
                
                self.show_status(f"Saved to {os.path.basename(file_path)}", "success")
            except Exception as e:
                self.show_status(f"Error saving file: {str(e)}", "error")

    def show_status(self, message, status_type="info"):
        """Show status message with appropriate styling"""
        self.status_label.setText(message)
        
        # Set color based on status type
        if status_type == "error":
            self.status_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
        elif status_type == "success":
            self.status_label.setStyleSheet("color: #27ae60; font-weight: bold;")
        else:
            self.status_label.setStyleSheet("color: #2c3e50;")

        # Auto-clear status after 5 seconds for info messages
        if status_type == "info":
            QTimer.singleShot(5000, lambda: self.status_label.setText("Ready"))

    def show_progress(self, message):
        """Show progress bar with message"""
        self.status_label.setText(message)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        self.translate_button.setEnabled(False)

    def hide_progress(self):
        """Hide progress bar"""
        self.progress_bar.setVisible(False)
        self.translate_button.setEnabled(True)

    def update_char_count(self):
        """Update character count labels"""
        char_count = len(self.input_text.toPlainText())
        self.char_count_label.setText(f"{char_count} characters")
        self.status_char_label.setText(f"{char_count} chars")