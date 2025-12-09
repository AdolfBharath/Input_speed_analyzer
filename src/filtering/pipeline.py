"""
Filtering and anonymization pipeline for Ethical Input Analytics Tool.

Processes keystroke events through multiple filters to protect privacy.
"""

import logging
import re
from typing import Optional, Union
from datetime import datetime

from src.config import AppConfig
from src.core.input_listener import KeystrokeEvent, KeyType


logger = logging.getLogger(__name__)


class FilterResult:
    """Result of filtering a keystroke."""
    
    PASS = "pass"
    FILTERED = "filtered"
    MASKED = "masked"
    
    def __init__(self, status: str, value: Optional[dict] = None):
        """
        Initialize filter result.
        
        Args:
            status: PASS, FILTERED, or MASKED
            value: Filtered log entry dict or None
        """
        self.status = status
        self.value = value
    
    def is_passed(self) -> bool:
        """Check if keystroke passed filters."""
        return self.status == self.PASS or self.status == self.MASKED
    
    def is_filtered(self) -> bool:
        """Check if keystroke was filtered out."""
        return self.status == self.FILTERED


class ApplicationFilter:
    """Filter based on application allowlist/blocklist."""
    
    def __init__(self, config: AppConfig):
        """Initialize app filter."""
        self.config = config
    
    def should_log_app(self, app_name: str) -> bool:
        """
        Check if application should be logged.
        
        Args:
            app_name: Application name
            
        Returns:
            bool: True if should log
        """
        if not app_name:
            return False
        
        app_lower = app_name.lower()
        
        if self.config.filter_mode == "whitelist":
            return any(allowed.lower() in app_lower for allowed in self.config.allowed_apps)
        else:  # blacklist mode
            return not any(blocked.lower() in app_lower for blocked in self.config.blocked_apps)


class SensitiveFieldDetector:
    """Detect sensitive fields like passwords."""
    
    # Common password field identifiers
    PASSWORD_PATTERNS = [
        r'password',
        r'passwd',
        r'pwd',
        r'pin',
        r'secret',
        r'api[_-]?key',
        r'token',
        r'authorization',
        r'auth',
    ]
    
    def __init__(self):
        """Initialize sensitive field detector."""
        self.regex_patterns = [re.compile(p, re.IGNORECASE) for p in self.PASSWORD_PATTERNS]
    
    def is_sensitive_field(self, window_title: str) -> bool:
        """
        Check if current field appears to be sensitive.
        
        Args:
            window_title: Window title or context
            
        Returns:
            bool: True if field appears sensitive
        """
        if not window_title:
            return False
        
        # Check against password patterns
        for pattern in self.regex_patterns:
            if pattern.search(window_title):
                logger.debug(f"Detected sensitive field in: {window_title}")
                return True
        
        return False


class ContentFilter:
    """Filter sensitive content patterns (credit cards, SSNs, tokens, etc)."""
    
    FILTERS = {
        'credit_card': r'\d{13,19}',
        'ssn': r'\d{3}-\d{2}-\d{4}',
        'email': r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        'phone': r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',
        'api_key': r'(api[_-]?key|secret)[:\s=][a-zA-Z0-9_\-]{20,}',
        'ipv4': r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
    }
    
    def __init__(self):
        """Initialize content filter."""
        self.compiled_patterns = {
            name: re.compile(pattern) for name, pattern in self.FILTERS.items()
        }
    
    def matches_sensitive_pattern(self, text: str) -> bool:
        """
        Check if text matches any sensitive content pattern.
        
        Args:
            text: Text to check
            
        Returns:
            bool: True if matches sensitive pattern
        """
        for name, pattern in self.compiled_patterns.items():
            if pattern.search(text):
                logger.debug(f"Content matches {name} pattern: {text[:20]}...")
                return True
        
        return False
    
    def mask_pattern(self, text: str) -> str:
        """
        Mask sensitive content in text.
        
        Args:
            text: Text to mask
            
        Returns:
            str: Text with sensitive parts masked
        """
        result = text
        for name, pattern in self.compiled_patterns.items():
            result = pattern.sub(f'<{name}>', result)
        
        return result


class Anonymizer:
    """Anonymize keystroke data based on logging mode."""
    
    @staticmethod
    def get_character_class(char: str) -> str:
        """
        Get character class for anonymized mode.
        
        Args:
            char: Character to classify
            
        Returns:
            str: Character class (LETTER, DIGIT, SYMBOL)
        """
        if char.isalpha():
            return "LETTER"
        elif char.isdigit():
            return "DIGIT"
        elif char == ' ':
            return "SPACE"
        else:
            return "SYMBOL"
    
    @staticmethod
    def get_anonymized_character(char: str) -> str:
        """
        Get anonymized representation of character.
        
        Args:
            char: Character to anonymize
            
        Returns:
            str: Generic representation (e.g. 'L' for letters, '9' for digits)
        """
        if char.isalpha():
            return 'L'
        elif char.isdigit():
            return '9'
        elif char == ' ':
            return ' '
        else:
            return 'S'
    
    @staticmethod
    def anonymize_to_metrics_only(event: KeystrokeEvent) -> dict:
        """
        Convert keystroke to metrics-only log entry.
        
        Args:
            event: KeystrokeEvent
            
        Returns:
            dict: Metrics-only log entry
        """
        return {
            'timestamp': event.timestamp.isoformat(),
            'application': event.application,
            'key_type': event.key_type.value,
            'duration_ms': round(event.duration_ms, 2),
            'mode': 'metrics_only',
        }
    
    @staticmethod
    def anonymize_to_anonymized_text(event: KeystrokeEvent) -> dict:
        """
        Convert keystroke to anonymized-text log entry.
        
        Args:
            event: KeystrokeEvent
            
        Returns:
            dict: Anonymized-text log entry
        """
        char_class = Anonymizer.get_character_class(event.key)
        anon_char = Anonymizer.get_anonymized_character(event.key)
        
        return {
            'timestamp': event.timestamp.isoformat(),
            'application': event.application,
            'character_class': char_class,
            'anonymized_char': anon_char,
            'duration_ms': round(event.duration_ms, 2),
            'mode': 'anonymized',
        }
    
    @staticmethod
    def anonymize_to_full_text(event: KeystrokeEvent, context_window: str = "") -> dict:
        """
        Convert keystroke to full-text log entry.
        
        Args:
            event: KeystrokeEvent
            context_window: Recent text context (will be encrypted)
            
        Returns:
            dict: Full-text log entry (for encryption)
        """
        return {
            'timestamp': event.timestamp.isoformat(),
            'application': event.application,
            'character': event.key,
            'duration_ms': round(event.duration_ms, 2),
            'context_window': context_window,
            'mode': 'full_text',
        }


class FilteringPipeline:
    """
    Complete filtering and anonymization pipeline.
    
    Processes keystroke events through multiple filters before logging.
    """
    
    def __init__(self, config: AppConfig):
        """
        Initialize filtering pipeline.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.app_filter = ApplicationFilter(config)
        self.sensitive_detector = SensitiveFieldDetector()
        self.content_filter = ContentFilter()
        self.anonymizer = Anonymizer()
        
        # Context for full-text mode
        self._context_window = ""
    
    def process(self, event: KeystrokeEvent) -> Optional[dict]:
        """
        Process keystroke through complete filtering pipeline.
        
        Returns:
            dict: Filtered log entry or None if filtered out
        """
        # Stage 1: Application filter
        if not self.app_filter.should_log_app(event.application):
            logger.debug(f"Filtered out by app filter: {event.application}")
            return None
        
        # Stage 2: Sensitive field detection
        is_sensitive = self.sensitive_detector.is_sensitive_field(event.window_title or "")
        
        # Stage 3: Content filter (full-text only)
        if self.config.logging_mode == "full_text":
            if self.content_filter.matches_sensitive_pattern(event.key):
                logger.debug(f"Filtered out by content filter: {event.key}")
                return None
        
        # Stage 4: Anonymization based on mode
        if is_sensitive and self.config.logging_mode in ["full_text"]:
            # In full-text mode, mask sensitive fields
            return self.anonymizer.anonymize_to_full_text(event, context_window="<masked>")
        
        elif self.config.logging_mode == "metrics_only":
            return self.anonymizer.anonymize_to_metrics_only(event)
        
        elif self.config.logging_mode == "anonymized":
            return self.anonymizer.anonymize_to_anonymized_text(event)
        
        elif self.config.logging_mode == "full_text":
            # Update context window
            self._update_context_window(event.key)
            return self.anonymizer.anonymize_to_full_text(event, self._context_window)
        
        return None
    
    def _update_context_window(self, char: str, window_size: int = 20) -> None:
        """
        Update context window for full-text mode.
        
        Args:
            char: New character
            window_size: Size of context window
        """
        self._context_window += char
        if len(self._context_window) > window_size:
            self._context_window = self._context_window[-window_size:]
