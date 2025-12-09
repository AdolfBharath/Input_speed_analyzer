"""
Main application window for Ethical Input Analytics Tool.

Provides status display, controls, and access to settings.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QTabWidget, QTextEdit, QTabBar,
    QMessageBox, QComboBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QIcon


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self, config, config_manager, input_listener, log_store, parent=None):
        """
        Initialize main window.
        
        Args:
            config: Application configuration
            config_manager: Configuration manager
            input_listener: Input listener instance
            log_store: Log storage instance
        """
        super().__init__(parent)
        
        self.config = config
        self.config_manager = config_manager
        self.input_listener = input_listener
        self.log_store = log_store
        
        self.setWindowTitle("Ethical Input Analytics Tool")
        self.setGeometry(100, 100, 900, 700)
        
        self._setup_ui()
        self._update_status()
    
    def _setup_ui(self) -> None:
        """Setup user interface."""
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        
        # Status section
        status_layout = self._create_status_section()
        layout.addLayout(status_layout)
        
        layout.addSpacing(20)
        
        # Control buttons
        control_layout = self._create_control_section()
        layout.addLayout(control_layout)
        
        layout.addSpacing(20)
        
        # Tabs for settings and analytics
        tabs = QTabWidget()
        
        # Analytics tab
        analytics_widget = self._create_analytics_tab()
        tabs.addTab(analytics_widget, "Analytics")
        
        # Settings tab
        settings_widget = self._create_settings_tab()
        tabs.addTab(settings_widget, "Settings")
        
        # About tab
        about_widget = self._create_about_tab()
        tabs.addTab(about_widget, "About")
        
        layout.addWidget(tabs)
        
        central_widget.setLayout(layout)
        
        # Status update timer
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self._update_status)
        self.status_timer.start(1000)  # Update every second
    
    def _create_status_section(self) -> QHBoxLayout:
        """Create status display section."""
        layout = QHBoxLayout()
        
        # Status label
        self.status_label = QLabel()
        status_font = QFont()
        status_font.setPointSize(14)
        status_font.setBold(True)
        self.status_label.setFont(status_font)
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        # Mode indicator
        self.mode_label = QLabel(f"Mode: {self.config.logging_mode}")
        layout.addWidget(self.mode_label)
        
        return layout
    
    def _create_control_section(self) -> QHBoxLayout:
        """Create control buttons section."""
        layout = QHBoxLayout()
        
        # Pause/Resume button
        self.pause_btn = QPushButton("Pause (Ctrl+Shift+K)")
        self.pause_btn.clicked.connect(self._toggle_pause)
        layout.addWidget(self.pause_btn)
        
        # Stop button
        stop_btn = QPushButton("Stop Logging")
        stop_btn.clicked.connect(self._stop_logging)
        layout.addWidget(stop_btn)
        
        layout.addStretch()
        
        # Delete logs button
        delete_btn = QPushButton("Delete All Logs...")
        delete_btn.clicked.connect(self._delete_all_logs)
        layout.addWidget(delete_btn)
        
        return layout
    
    def _create_analytics_tab(self) -> QWidget:
        """Create analytics tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Placeholder for analytics
        title = QLabel("Typing Analytics")
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        layout.addWidget(title)
        
        stats_text = QTextEdit()
        stats_text.setReadOnly(True)
        stats_text.setText(self._get_analytics_text())
        layout.addWidget(stats_text)
        
        widget.setLayout(layout)
        return widget
    
    def _create_settings_tab(self) -> QWidget:
        """Create settings tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Logging mode selection
        layout.addWidget(QLabel("Logging Mode:"))
        mode_combo = QComboBox()
        mode_combo.addItems(["metrics_only", "anonymized", "full_text"])
        mode_combo.setCurrentText(self.config.logging_mode)
        mode_combo.currentTextChanged.connect(self._change_logging_mode)
        layout.addWidget(mode_combo)
        
        layout.addSpacing(20)
        
        # Application filtering
        layout.addWidget(QLabel("Application Filtering:"))
        filter_info = QLabel(
            f"Filter Mode: {self.config.filter_mode}\n"
            f"Blocked Apps: {', '.join(self.config.blocked_apps[:5])}..."
        )
        layout.addWidget(filter_info)
        
        layout.addSpacing(20)
        
        # Retention settings
        layout.addWidget(QLabel("Data Retention:"))
        retention_info = QLabel(
            f"Retention Days: {self.config.retention_days}\n"
            f"Auto-Cleanup: {'Enabled' if self.config.auto_cleanup else 'Disabled'}"
        )
        layout.addWidget(retention_info)
        
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def _create_about_tab(self) -> QWidget:
        """Create about tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        about_text = QTextEdit()
        about_text.setReadOnly(True)
        about_text.setText("""
ETHICAL INPUT ANALYTICS TOOL v1.0

This is a privacy-first, consent-based keystroke monitoring application.

KEY FEATURES:
✓ Always visible when recording
✓ Local-only storage (no cloud uploads)
✓ Encryption support (AES-256)
✓ Smart filtering (passwords, sensitive fields)
✓ Multiple logging modes (metrics, anonymized, full-text)
✓ User-controlled data deletion
✓ Open, auditable design

ETHICAL USE PRINCIPLES:
• Never use for covert surveillance
• Always obtain explicit informed consent
• Respect privacy laws and regulations
• Provide transparency and user control
• Minimize data collection by default

SUPPORT:
For documentation, visit the project repository.
For issues or questions, contact the development team.

LICENSE: MIT
See LICENSE file for details.
        """)
        layout.addWidget(about_text)
        
        widget.setLayout(layout)
        return widget
    
    def _update_status(self) -> None:
        """Update status display."""
        if self.input_listener.is_paused():
            self.status_label.setText("⊘ Logging Paused")
            self.status_label.setStyleSheet("color: orange;")
        else:
            self.status_label.setText("◉ Recording Analytics")
            self.status_label.setStyleSheet("color: green;")
        
        self.mode_label.setText(f"Mode: {self.config.logging_mode}")
    
    def _toggle_pause(self) -> None:
        """Toggle pause/resume."""
        if self.input_listener.is_paused():
            self.input_listener.resume()
            self.pause_btn.setText("Pause (Ctrl+Shift+K)")
        else:
            self.input_listener.pause()
            self.pause_btn.setText("Resume (Ctrl+Shift+K)")
    
    def _stop_logging(self) -> None:
        """Stop logging and exit."""
        reply = QMessageBox.question(
            self,
            "Stop Logging",
            "Are you sure you want to stop logging and exit?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.input_listener.stop()
            self.close()
    
    def _delete_all_logs(self) -> None:
        """Delete all logs after confirmation."""
        reply = QMessageBox.warning(
            self,
            "Delete All Logs",
            "This will permanently delete all stored logs. This cannot be undone.\n\n"
            "Are you sure?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.log_store.delete_all_logs():
                QMessageBox.information(self, "Success", "All logs have been deleted.")
            else:
                QMessageBox.warning(self, "Error", "Failed to delete logs.")
    
    def _change_logging_mode(self, new_mode: str) -> None:
        """Change logging mode."""
        if new_mode == "full_text":
            reply = QMessageBox.warning(
                self,
                "Full-Text Mode",
                "You are about to enable Full-Text logging mode.\n\n"
                "This will store ACTUAL KEYSTROKES including sensitive text.\n"
                "Logs will be encrypted, but this is still a privacy risk.\n\n"
                "Use only with explicit consent and strong encryption passphrases.\n\n"
                "Are you sure?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        self.config.logging_mode = new_mode
        self.config_manager.save_config(self.config)
        self._update_status()
    
    def _get_analytics_text(self) -> str:
        """Get analytics summary text."""
        try:
            stats = self.log_store.get_log_stats()
            return f"""
LOGGING STATISTICS:

Total Entries Logged: {stats.get('total_entries', 0)}
Total Log Files: {stats.get('log_files', 0)}
Total Size: {stats.get('total_size_mb', 0)} MB

Date Range:
  Oldest: {stats.get('oldest_date', 'N/A')}
  Newest: {stats.get('newest_date', 'N/A')}

Logging Mode: {self.config.logging_mode}
Encryption: {'Enabled' if self.config.encryption_enabled else 'Disabled'}
Retention: {self.config.retention_days} days

Applications Monitored:
  Filter Mode: {self.config.filter_mode}
  Blocked Apps: {len(self.config.blocked_apps)}
            """
        except Exception as e:
            return f"Error loading statistics: {str(e)}"
