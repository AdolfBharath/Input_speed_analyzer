"""
Ethical Input Analytics Tool - Main Application Entry Point

This module initializes the application, checks consent, and launches the UI.
"""

import sys
import logging
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QDialog

from src.config import ConfigManager, AppConfig
from src.ui.consent_dialog import ConsentDialog
from src.ui.main_window import MainWindow
from src.core.input_listener import InputListener
from src.storage.log_store import LogStore

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EthicalInputAnalyticsApp:
    """Main application class."""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.config_manager = ConfigManager()
        self.config = self.config_manager.load_config()
        self.input_listener = None
        self.main_window = None
        self.log_store = None
    
    def check_and_get_consent(self) -> bool:
        """
        Check if user has given consent. If not, show consent dialog.
        
        Returns:
            bool: True if consent is given, False if user declines or closes dialog.
        """
        if self.config.consent_given:
            logger.info("Consent already given, proceeding...")
            return True
        
        logger.info("First run detected, showing consent dialog...")
        consent_dialog = ConsentDialog()
        result = consent_dialog.exec()
        
        if result == QDialog.DialogCode.Accepted:
            self.config.consent_given = True
            self.config_manager.save_config(self.config)
            logger.info("User consent obtained")
            return True
        else:
            logger.info("User declined consent")
            return False
    
    def initialize_listeners(self):
        """Initialize input listener and other background services."""
        logger.info("Initializing input listener...")
        self.input_listener = InputListener(
            config=self.config,
            log_store=self.log_store
        )
        self.input_listener.start()
        logger.info("Input listener started")
    
    def run(self):
        """Run the application."""
        try:
            # Check consent
            if not self.check_and_get_consent():
                logger.info("Application exiting due to lack of consent")
                return 1
            
            # Initialize log store
            self.log_store = LogStore(config=self.config)
            
            # Initialize background services
            self.initialize_listeners()
            
            # Show main window
            self.main_window = MainWindow(
                config=self.config,
                config_manager=self.config_manager,
                input_listener=self.input_listener,
                log_store=self.log_store
            )
            self.main_window.show()
            
            logger.info("Application started successfully")
            return self.app.exec()
        
        except Exception as e:
            logger.error(f"Failed to start application: {e}", exc_info=True)
            return 1
        
        finally:
            # Cleanup
            if self.input_listener:
                self.input_listener.stop()
                logger.info("Input listener stopped")


def main():
    """Application entry point."""
    app = EthicalInputAnalyticsApp()
    sys.exit(app.run())


if __name__ == '__main__':
    main()
