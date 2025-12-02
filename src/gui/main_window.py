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
    QCheckBox,
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread, pyqtSlot
from PyQt5.QtGui import QFont, QIcon, QPixmap
import os
import asyncio
from datetime import datetime

from src.utils.translator import (
    TranslatorService, 
    TranslationStyle, 
    TargetAudience, 
    YouTubeAudience,
    TranslatorError,
    LanguageValidationError,
    TranslationError
)
from src.utils.history_manager import HistoryManager, HistoryError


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
    
    YOUTUBE_AUDIENCES = ["General", "Educational", "Entertainment", "Gaming", 
                         "Tech Review", "Beauty & Fashion", "Cooking", "Travel", 
                         "Fitness", "Finance"]

    def __init__(self):
        super().__init__()
        self.translator_service = None
        self.translation_thread = None
        self.history_manager = HistoryManager()
        self.init_ui()
        self.setup_status_bar()
        self.init_translator()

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

    def init_translator(self):
        """Initialize the translator service"""
        try:
            self.translator_service = TranslatorService()
            self.show_status("Translator service ready", "success")
        except Exception as e:
            self.show_status(f"Failed to initialize translator: {str(e)}", "error")
            QMessageBox.critical(self, "Initialization Error", 
                               f"Failed to initialize translator service:\n{str(e)}\n\n"
                               "Please check your OpenAI API key configuration.")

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
        
        # Add YouTube audience section
        youtube_layout = self.create_youtube_section()
        
        final_layout = QVBoxLayout()
        final_layout.addWidget(controls_group)
        final_layout.addLayout(youtube_layout)
        
        return final_layout

    def create_youtube_section(self):
        """Create YouTube-specific audience options"""
        youtube_group = QGroupBox("YouTube Audience Options")
        youtube_group.setStyleSheet("""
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
        
        youtube_layout = QHBoxLayout()
        youtube_layout.setSpacing(15)
        
        # YouTube audience checkbox
        self.youtube_checkbox = QCheckBox("Enable YouTube Audience Adaptation")
        self.youtube_checkbox.setStyleSheet("""
            QCheckBox {
                font-size: 12px;
                padding: 5px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
        """)
        self.youtube_checkbox.stateChanged.connect(self.on_youtube_checkbox_changed)
        
        # YouTube audience dropdown (initially disabled)
        youtube_label = QLabel("YouTube Audience:")
        self.youtube_audience_combo = QComboBox()
        self.youtube_audience_combo.addItems(self.YOUTUBE_AUDIENCES)
        self.youtube_audience_combo.setCurrentText("General")
        self.youtube_audience_combo.setMinimumWidth(200)
        self.youtube_audience_combo.setEnabled(False)
        
        youtube_layout.addWidget(self.youtube_checkbox)
        youtube_layout.addWidget(youtube_label)
        youtube_layout.addWidget(self.youtube_audience_combo)
        youtube_layout.addStretch()
        
        youtube_group.setLayout(youtube_layout)
        
        return youtube_layout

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

        # View history button
        history_button = QPushButton("📋 History")
        history_button.setStyleSheet("""
            QPushButton {
                background-color: #9b59b6;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #8e44ad;
            }
            QPushButton:pressed {
                background-color: #7d3c98;
            }
        """)
        history_button.clicked.connect(self.on_view_history)

        # Add buttons to layout with spacing
        layout.addWidget(self.translate_button)
        layout.addWidget(clear_button)
        layout.addWidget(save_button)
        layout.addWidget(history_button)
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

    def on_youtube_checkbox_changed(self, state):
        """Handle YouTube checkbox state change"""
        youtube_enabled = state == Qt.Checked
        self.youtube_audience_combo.setEnabled(youtube_enabled)
        # When YouTube is enabled, disable general audience
        self.audience_combo.setEnabled(not youtube_enabled)

    def swap_languages(self):
        """Swap source and target languages"""
        if self.source_lang_combo.currentText() != "Auto-detect":
            source = self.source_lang_combo.currentText()
            target = self.target_lang_combo.currentText()
            self.source_lang_combo.setCurrentText(target)
            self.target_lang_combo.setCurrentText(source)

    def on_translate(self):
        """Handle translate button click"""
        if not self.translator_service:
            self.show_status("Translator service not initialized", "error")
            return
            
        source_text = self.input_text.toPlainText()
        
        if not source_text.strip():
            self.show_status("Please enter some text to translate", "error")
            return

        # Get translation settings
        source_lang = self.source_lang_combo.currentText()
        target_lang = self.target_lang_combo.currentText()
        style_text = self.style_combo.currentText()
        audience_text = self.audience_combo.currentText() if not self.youtube_checkbox.isChecked() else None
        youtube_audience_text = self.youtube_audience_combo.currentText() if self.youtube_checkbox.isChecked() else None

        # Convert strings to enums
        try:
            style = TranslationStyle(style_text.lower())
            audience = TargetAudience(audience_text.lower()) if audience_text else None
            youtube_audience = YouTubeAudience(youtube_audience_text.lower()) if youtube_audience_text else None
        except ValueError as e:
            self.show_status(f"Invalid translation option: {str(e)}", "error")
            return

        # Show progress
        self.show_progress("Translating...")
        
        # Use threading for non-blocking translation
        self.translation_thread = TranslationThread(
            self.translator_service,
            source_text,
            target_lang,
            source_lang,
            style,
            audience,
            youtube_audience
        )
        self.translation_thread.finished.connect(self.on_translation_finished)
        self.translation_thread.error.connect(self.on_translation_error)
        self.translation_thread.progress.connect(self.show_status)
        self.translation_thread.start()

    @pyqtSlot(str)
    def on_translation_finished(self, result):
        """Handle successful translation completion"""
        self.output_text.setText(result)
        self.hide_progress()
        source_lang = self.source_lang_combo.currentText()
        target_lang = self.target_lang_combo.currentText()
        self.show_status(f"Translation complete: {source_lang} → {target_lang}", "success")

    @pyqtSlot(str)
    def on_translation_error(self, error_message):
        """Handle translation error"""
        self.hide_progress()
        self.show_status(f"Translation failed: {error_message}", "error")
        QMessageBox.critical(self, "Translation Error", 
                           f"Translation failed:\n{error_message}")

    def complete_translation(self, source_text, source_lang, target_lang, style, audience):
        """Complete the translation with placeholder response (deprecated)"""
        # This method is kept for compatibility but should not be used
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
        input_text = self.input_text.toPlainText()
        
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
                source_lang = self.source_lang_combo.currentText()
                target_lang = self.target_lang_combo.currentText()
                style = self.style_combo.currentText()
                audience = self.audience_combo.currentText()
                youtube_audience = self.youtube_audience_combo.currentText() if self.youtube_checkbox.isChecked() else None
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"Translation saved at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"Source Language: {source_lang}\n")
                    f.write(f"Target Language: {target_lang}\n")
                    f.write(f"Style: {style}\n")
                    f.write(f"Audience: {audience}\n")
                    if youtube_audience:
                        f.write(f"YouTube Audience: {youtube_audience}\n")
                    f.write("-" * 50 + "\n\n")
                    f.write("Original Text:\n")
                    f.write(input_text)
                    f.write("\n\n" + "-" * 50 + "\n\n")
                    f.write("Translated Text:\n")
                    f.write(output_text)
                
                # Add entry to history
                try:
                    self.history_manager.add_entry(
                        source_text=input_text,
                        translated_text=output_text,
                        source_language=source_lang,
                        target_language=target_lang,
                        style=style,
                        audience=audience if audience else None,
                        youtube_audience=youtube_audience,
                        file_path=file_path
                    )
                except HistoryError as e:
                    # Log but don't fail the save
                    print(f"Warning: Failed to save to history: {str(e)}")
                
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

    def on_view_history(self):
        """Handle view history button click"""
        history_entries = self.history_manager.get_history(limit=20)
        
        if not history_entries:
            QMessageBox.information(self, "Translation History", 
                                  "No translation history found.")
            return
        
        # Build history display
        history_text = "Recent Translations:\n\n"
        for i, entry in enumerate(history_entries, 1):
            timestamp = entry["timestamp"][:19]
            source_lang = entry["source_language"]
            target_lang = entry["target_language"]
            style = entry["style"]
            source_preview = entry["source_text"][:50].replace('\n', ' ')
            translated_preview = entry["translated_text"][:50].replace('\n', ' ')
            
            history_text += f"{i}. {timestamp}\n"
            history_text += f"   {source_lang} → {target_lang} ({style})\n"
            history_text += f"   Source: {source_preview}...\n"
            history_text += f"   Translation: {translated_preview}...\n"
            
            if entry["youtube_audience"]:
                history_text += f"   YouTube: {entry['youtube_audience']}\n"
            
            if entry["file_path"]:
                history_text += f"   Saved: {entry['file_path']}\n"
            
            history_text += "\n"
        
        # Show in message box
        msg = QMessageBox(self)
        msg.setWindowTitle("Translation History")
        msg.setText(history_text)
        msg.setMinimumWidth(500)
        msg.setMinimumHeight(400)
        
        # Make text selectable
        msg.setTextInteractionFlags(Qt.TextSelectableByMouse)
        msg.exec_()


class TranslationThread(QThread):
    """Thread for handling translation operations without blocking the GUI"""
    
    # Signals
    finished = pyqtSignal(str)  # Translation result
    error = pyqtSignal(str)      # Error message
    progress = pyqtSignal(str)   # Progress updates
    
    def __init__(self, translator_service, text, target_language, source_language, 
                 style, audience, youtube_audience):
        super().__init__()
        self.translator_service = translator_service
        self.text = text
        self.target_language = target_language
        self.source_language = source_language
        self.style = style
        self.audience = audience
        self.youtube_audience = youtube_audience
    
    def run(self):
        """Execute the translation in a separate thread"""
        try:
            # Progress callback
            def progress_callback(message):
                self.progress.emit(message)
            
            # Perform translation
            result = self.translator_service.translate(
                text=self.text,
                target_language=self.target_language,
                source_language=self.source_language,
                style=self.style,
                audience=self.audience,
                youtube_audience=self.youtube_audience,
                progress_callback=progress_callback
            )
            
            self.finished.emit(result)
            
        except LanguageValidationError as e:
            self.error.emit(f"Language validation error: {str(e)}")
        except TranslationError as e:
            self.error.emit(f"Translation error: {str(e)}")
        except Exception as e:
            self.error.emit(f"Unexpected error: {str(e)}")