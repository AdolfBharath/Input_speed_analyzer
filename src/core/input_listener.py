"""
Input capture and event processing for Ethical Input Analytics Tool.

Handles global keyboard listening with platform-specific window detection.
"""

import threading
import logging
from datetime import datetime
from typing import Callable, Optional
from dataclasses import dataclass
from enum import Enum

from pynput import keyboard
from pynput.keyboard import Key, KeyCode

from src.config import AppConfig
from src.core.window_detector import WindowDetector


logger = logging.getLogger(__name__)


class KeyType(Enum):
    """Classification of key types."""
    LETTER = "LETTER"
    DIGIT = "DIGIT"
    SYMBOL = "SYMBOL"
    CONTROL = "CONTROL"
    SPACE = "SPACE"


@dataclass
class KeystrokeEvent:
    """Represents a single keystroke."""
    timestamp: datetime
    key: str  # The actual key character or name
    key_type: KeyType
    application: str
    window_title: str
    duration_ms: float = 0.0  # Time since last keystroke


class InputListener:
    """
    Global keyboard listener using pynput.
    
    Captures keystrokes and passes them through filtering pipeline.
    """
    
    def __init__(self, config: AppConfig, log_store=None):
        """
        Initialize input listener.
        
        Args:
            config: Application configuration
            log_store: Log storage interface
        """
        self.config = config
        self.log_store = log_store
        # Import here to avoid circular dependency
        from src.filtering.pipeline import FilteringPipeline
        self.filtering_pipeline = FilteringPipeline(config)
        self.window_detector = WindowDetector()
        
        self._listener = None
        self._is_running = False
        self._is_paused = False
        self._last_keystroke_time = datetime.now()
        
        # Threading
        self._listener_thread = None
        self._lock = threading.Lock()
        
        # Callbacks
        self._on_keystroke_callback: Optional[Callable] = None
        self._on_filtered_callback: Optional[Callable] = None
    
    def set_keystroke_callback(self, callback: Callable[[KeystrokeEvent], None]) -> None:
        """
        Set callback for new keystroke events.
        
        Args:
            callback: Function to call with KeystrokeEvent
        """
        self._on_keystroke_callback = callback
    
    def set_filtered_callback(self, callback: Callable[[dict], None]) -> None:
        """
        Set callback for filtered (anonymized) events.
        
        Args:
            callback: Function to call with filtered event dict
        """
        self._on_filtered_callback = callback
    
    def start(self) -> None:
        """Start the keyboard listener."""
        if self._is_running:
            logger.warning("InputListener is already running")
            return
        
        try:
            self._is_running = True
            self._is_paused = False
            
            # Create pynput listener
            self._listener = keyboard.Listener(
                on_press=self._on_key_press,
                on_release=self._on_key_release
            )
            
            # Start listener in background thread
            self._listener_thread = threading.Thread(
                target=self._listener.start,
                daemon=True
            )
            self._listener_thread.start()
            
            logger.info("InputListener started successfully")
        
        except Exception as e:
            logger.error(f"Failed to start InputListener: {e}", exc_info=True)
            self._is_running = False
            raise
    
    def stop(self) -> None:
        """Stop the keyboard listener."""
        if not self._is_running:
            logger.warning("InputListener is not running")
            return
        
        try:
            self._is_running = False
            if self._listener:
                self._listener.stop()
            
            logger.info("InputListener stopped")
        
        except Exception as e:
            logger.error(f"Error stopping InputListener: {e}", exc_info=True)
    
    def pause(self) -> None:
        """Pause keystroke logging without stopping listener."""
        with self._lock:
            self._is_paused = True
        logger.info("Logging paused")
    
    def resume(self) -> None:
        """Resume keystroke logging."""
        with self._lock:
            self._is_paused = False
        logger.info("Logging resumed")
    
    def is_paused(self) -> bool:
        """Check if logging is paused."""
        return self._is_paused
    
    def _on_key_press(self, key) -> None:
        """Handle key press event."""
        if not self._is_running or self._is_paused:
            return
        
        try:
            with self._lock:
                # Get active window info
                active_app = self.window_detector.get_active_window()
                if not active_app:
                    return
                
                # Create keystroke event
                event = self._create_keystroke_event(key, active_app)
                
                # Call raw keystroke callback
                if self._on_keystroke_callback:
                    self._on_keystroke_callback(event)
                
                # Process through filtering pipeline
                filtered_event = self.filtering_pipeline.process(event)
                
                # Store log if not filtered out
                if filtered_event and self.log_store:
                    self.log_store.write_log(filtered_event)
                
                # Call filtered callback for UI update
                if filtered_event and self._on_filtered_callback:
                    self._on_filtered_callback({
                        'timestamp': event.timestamp.isoformat(),
                        'app': event.application,
                        'key_type': event.key_type.value,
                        'duration_ms': event.duration_ms,
                    })
                
                # Update last keystroke time
                self._last_keystroke_time = event.timestamp
        
        except Exception as e:
            logger.error(f"Error processing keystroke: {e}", exc_info=True)
    
    def _on_key_release(self, key) -> None:
        """Handle key release event (currently unused)."""
        pass
    
    def _create_keystroke_event(self, key, application: str) -> KeystrokeEvent:
        """
        Create a KeystrokeEvent from pynput key.
        
        Args:
            key: pynput key object
            application: Active application name
            
        Returns:
            KeystrokeEvent: Enriched keystroke event
        """
        now = datetime.now()
        duration_ms = (now - self._last_keystroke_time).total_seconds() * 1000
        
        # Convert key to string and classify
        key_str, key_type = self._classify_key(key)
        
        # Get window title
        window_title = self.window_detector.get_window_title()
        
        return KeystrokeEvent(
            timestamp=now,
            key=key_str,
            key_type=key_type,
            application=application,
            window_title=window_title,
            duration_ms=max(0, duration_ms)  # Ensure non-negative
        )
    
    @staticmethod
    def _classify_key(key) -> tuple[str, KeyType]:
        """
        Classify a key into type and convert to string.
        
        Args:
            key: pynput key object
            
        Returns:
            tuple: (key_string, KeyType)
        """
        try:
            # Handle special keys
            if isinstance(key, Key):
                key_name = key.name
                
                # Control keys
                if key_name in ['shift', 'ctrl', 'alt', 'cmd', 'enter', 'backspace', 'delete',
                               'tab', 'escape', 'home', 'end', 'page_up', 'page_down',
                               'up', 'down', 'left', 'right']:
                    return key_name, KeyType.CONTROL
                
                # Space
                if key_name == 'space':
                    return ' ', KeyType.SPACE
                
                return key_name, KeyType.CONTROL
            
            # Handle regular keys
            elif isinstance(key, KeyCode):
                char = key.char
                if not char:
                    return str(key), KeyType.CONTROL
                
                # Classify character
                if char.isalpha():
                    return char, KeyType.LETTER
                elif char.isdigit():
                    return char, KeyType.DIGIT
                elif char == ' ':
                    return char, KeyType.SPACE
                else:
                    return char, KeyType.SYMBOL
            
            else:
                return str(key), KeyType.CONTROL
        
        except Exception as e:
            logger.error(f"Error classifying key: {e}")
            return str(key), KeyType.CONTROL
