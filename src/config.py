"""
Configuration management for Ethical Input Analytics Tool.

Handles loading, saving, and validating application configuration.
"""

import json
import os
from pathlib import Path
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List, Literal, Optional


@dataclass
class AppConfig:
    """Application configuration dataclass."""
    
    # Logging mode
    logging_mode: Literal["metrics_only", "anonymized", "full_text"] = "metrics_only"
    
    # Application filtering
    filter_mode: Literal["whitelist", "blacklist"] = "blacklist"
    allowed_apps: List[str] = field(default_factory=list)
    blocked_apps: List[str] = field(default_factory=lambda: [
        "chrome", "firefox", "safari", "edge",
        "1password", "lastpass", "keepass",
        "outlook", "thunderbird",
        "banking_app"
    ])
    
    # Encryption
    encryption_enabled: bool = True
    passphrase_hash: str = ""  # NEVER store actual passphrase
    
    # Retention
    retention_days: int = 30
    auto_cleanup: bool = True
    
    # Consent & Legal
    consent_given: bool = False
    consent_timestamp: Optional[str] = None
    
    # UI Preferences
    show_tray_icon: bool = True
    global_hotkey: str = "ctrl+shift+k"
    pause_on_lock: bool = False
    
    # Advanced
    buffer_size: int = 100
    flush_interval_ms: int = 5000
    sampling_rate: float = 1.0  # 1.0 = all, 0.1 = 10%
    
    # Logging
    debug_mode: bool = False
    log_file_path: str = ""


class ConfigManager:
    """Manages application configuration."""
    
    CONFIG_DIR = Path.home() / ".config" / "ethical-input-analytics"
    CONFIG_FILE = CONFIG_DIR / "config.json"
    
    def __init__(self):
        """Initialize configuration manager."""
        self.config_dir = self.CONFIG_DIR
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Create logs directory
        self.logs_dir = self.config_dir / "logs"
        self.logs_dir.mkdir(parents=True, exist_ok=True)
    
    def load_config(self) -> AppConfig:
        """
        Load configuration from file or create default.
        
        Returns:
            AppConfig: Loaded or default configuration
        """
        if self.CONFIG_FILE.exists():
            try:
                with open(self.CONFIG_FILE, 'r') as f:
                    config_dict = json.load(f)
                return AppConfig(**config_dict)
            except Exception as e:
                print(f"Error loading config: {e}, using defaults")
                return AppConfig()
        else:
            return AppConfig()
    
    def save_config(self, config: AppConfig) -> None:
        """
        Save configuration to file.
        
        Args:
            config: Configuration to save
        """
        try:
            config_dict = asdict(config)
            
            # Ensure file permissions are restrictive
            with open(self.CONFIG_FILE, 'w') as f:
                json.dump(config_dict, f, indent=2)
            
            # Set file permissions to 0600 (owner read/write only)
            os.chmod(self.CONFIG_FILE, 0o600)
            
            print(f"Configuration saved to {self.CONFIG_FILE}")
        
        except Exception as e:
            print(f"Error saving config: {e}")
            raise
    
    def get_logs_dir(self) -> Path:
        """Get logs directory path."""
        return self.logs_dir
    
    def validate_config(self, config: AppConfig) -> bool:
        """
        Validate configuration values.
        
        Args:
            config: Configuration to validate
            
        Returns:
            bool: True if valid
        """
        # Validate logging mode
        if config.logging_mode not in ["metrics_only", "anonymized", "full_text"]:
            return False
        
        # Validate filter mode
        if config.filter_mode not in ["whitelist", "blacklist"]:
            return False
        
        # Validate retention days
        if config.retention_days < 0:
            return False
        
        # Validate sampling rate
        if not (0.0 < config.sampling_rate <= 1.0):
            return False
        
        return True
    
    def update_consent(self, config: AppConfig) -> None:
        """
        Update consent flag with timestamp.
        
        Args:
            config: Configuration to update
        """
        config.consent_given = True
        config.consent_timestamp = datetime.now().isoformat()
        self.save_config(config)
    
    def add_to_blocklist(self, config: AppConfig, app_name: str) -> None:
        """
        Add application to blocklist.
        
        Args:
            config: Configuration to update
            app_name: Application name to block
        """
        if app_name not in config.blocked_apps:
            config.blocked_apps.append(app_name)
            self.save_config(config)
    
    def remove_from_blocklist(self, config: AppConfig, app_name: str) -> None:
        """
        Remove application from blocklist.
        
        Args:
            config: Configuration to update
            app_name: Application name to unblock
        """
        if app_name in config.blocked_apps:
            config.blocked_apps.remove(app_name)
            self.save_config(config)
    
    def add_to_allowlist(self, config: AppConfig, app_name: str) -> None:
        """
        Add application to allowlist.
        
        Args:
            config: Configuration to update
            app_name: Application name to allow
        """
        if app_name not in config.allowed_apps:
            config.allowed_apps.append(app_name)
            self.save_config(config)
    
    def remove_from_allowlist(self, config: AppConfig, app_name: str) -> None:
        """
        Remove application from allowlist.
        
        Args:
            config: Configuration to update
            app_name: Application name to disallow
        """
        if app_name in config.allowed_apps:
            config.allowed_apps.remove(app_name)
            self.save_config(config)
