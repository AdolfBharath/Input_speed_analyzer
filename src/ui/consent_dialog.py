"""
Consent dialog for Ethical Input Analytics Tool.

Shows clear consent and data collection information on first run.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QScrollArea, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class ConsentDialog(QDialog):
    """First-run consent dialog."""
    
    def __init__(self, parent=None):
        """Initialize consent dialog."""
        super().__init__(parent)
        self.setWindowTitle("Ethical Input Analytics - Consent Required")
        self.setGeometry(100, 100, 700, 600)
        self.setModal(True)
        
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Setup user interface."""
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Ethical Input Analytics Tool")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Consent for Keystroke Monitoring")
        subtitle_font = QFont()
        subtitle_font.setPointSize(11)
        subtitle.setFont(subtitle_font)
        layout.addWidget(subtitle)
        
        # Consent text
        consent_text = self._get_consent_text()
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        text_widget = QTextEdit()
        text_widget.setText(consent_text)
        text_widget.setReadOnly(True)
        scroll.setWidget(text_widget)
        layout.addWidget(scroll)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        decline_btn = QPushButton("Decline")
        decline_btn.clicked.connect(self.reject)
        button_layout.addWidget(decline_btn)
        
        button_layout.addStretch()
        
        learn_btn = QPushButton("Learn More")
        learn_btn.clicked.connect(self._show_more_info)
        button_layout.addWidget(learn_btn)
        
        accept_btn = QPushButton("I Understand & Accept")
        accept_btn.clicked.connect(self.accept)
        button_layout.addWidget(accept_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def _get_consent_text(self) -> str:
        """Get full consent text."""
        return """ETHICAL INPUT ANALYTICS - CONSENT & DISCLOSURE

WHAT THIS TOOL DOES:
This application monitors your keyboard input to collect typing behavior analytics. 
It tracks:
✓ How fast you type (words per minute)
✓ Your error rate
✓ Which applications you use
✓ Key usage patterns

WHAT DATA IS COLLECTED:
By default, we collect ONLY timing and key statistics - NO actual characters are stored.
You can optionally enable text logging with different privacy levels:
• Metrics-Only (DEFAULT): No text, only timestamps and key types
• Anonymized-Text: Character classes instead of actual characters
• Full-Text: Actual keystrokes (encrypted, requires extra confirmation)

WHAT DATA IS NOT COLLECTED:
✗ We NEVER log from password fields
✗ We NEVER log from browsers, password managers, or banking apps (by default)
✗ We NEVER send data to the internet
✗ We NEVER hide from you - the app is always visible when active

WHERE IS DATA STORED:
• All data stored locally on YOUR computer
• Only you can access the logs
• Logs are encrypted if full-text mode is enabled
• Encryption uses a passphrase YOU provide

HOW TO CONTROL YOUR DATA:
✓ Pause/Resume logging anytime (Ctrl+Shift+K)
✓ Configure which apps to monitor
✓ Change logging modes (metrics, anonymized, full-text)
✓ Set automatic log deletion (e.g., delete logs older than 30 days)
✓ Delete all logs manually at any time
✓ View and export your own logs

SECURITY:
• Logs encrypted with AES-256 (if full-text mode)
• File permissions restrict access to you only
• Passphrase never stored - only used to encrypt/decrypt logs
• Source code is open for audit

YOUR RIGHTS:
✓ You can withdraw consent at any time
✓ You can stop the application immediately
✓ You can delete all logs permanently
✓ You can review what data was collected
✓ You can export your data

ETHICAL & LEGAL NOTICE:
⚠️ This tool must ONLY be used with your explicit informed consent.
⚠️ It is ILLEGAL to monitor others without their knowledge and consent.
⚠️ Misuse may violate privacy laws (GDPR, CCPA, etc.) and criminal statutes.
⚠️ Employers/schools: Use organizational policies, not hidden monitoring.

USE CASES:
✓ Personal productivity analysis
✓ Typing habit research
✓ Accessibility study (learning typing patterns)
✓ Usability research with informed consent
✓ Self-improvement and learning

By clicking "I Understand & Accept", you confirm that:
1. You consent to keystroke monitoring on THIS device
2. You understand what data is collected
3. You will use this tool ethically and legally
4. You accept responsibility for your use of this tool
"""
    
    def _show_more_info(self) -> None:
        """Show additional information."""
        # In a real app, this would open help documentation
        pass
