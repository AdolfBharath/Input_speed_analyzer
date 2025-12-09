"""
Cross-platform window detection for Ethical Input Analytics Tool.

Provides active window and window title detection across Windows, macOS, and Linux.
"""

import sys
import logging
from typing import Optional


logger = logging.getLogger(__name__)


class WindowDetector:
    """Detects active window across different platforms."""
    
    def __init__(self):
        """Initialize window detector based on platform."""
        self.platform = sys.platform
        self._initialize_platform_specific()
    
    def _initialize_platform_specific(self) -> None:
        """Initialize platform-specific window detection."""
        if self.platform == 'win32':
            self._init_windows()
        elif self.platform == 'darwin':
            self._init_macos()
        elif self.platform == 'linux':
            self._init_linux()
    
    def _init_windows(self) -> None:
        """Initialize Windows-specific APIs."""
        try:
            import ctypes
            self.win32_lib = ctypes.windll.user32
            logger.info("Windows window detection initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Windows APIs: {e}")
            self.win32_lib = None
    
    def _init_macos(self) -> None:
        """Initialize macOS-specific APIs."""
        try:
            from Foundation import NSWorkspace
            self.NSWorkspace = NSWorkspace
            logger.info("macOS window detection initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize macOS APIs: {e}")
            self.NSWorkspace = None
    
    def _init_linux(self) -> None:
        """Initialize Linux-specific APIs."""
        try:
            # Try X11
            import Xlib
            self.Xlib = Xlib
            logger.info("X11 window detection initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize X11: {e}")
            self.Xlib = None
    
    def get_active_window(self) -> Optional[str]:
        """
        Get the active application name.
        
        Returns:
            str: Application name or executable name, or None if detection fails
        """
        try:
            if self.platform == 'win32':
                return self._get_active_window_windows()
            elif self.platform == 'darwin':
                return self._get_active_window_macos()
            elif self.platform == 'linux':
                return self._get_active_window_linux()
            else:
                logger.warning(f"Unsupported platform: {self.platform}")
                return None
        
        except Exception as e:
            logger.error(f"Error getting active window: {e}")
            return None
    
    def get_window_title(self) -> Optional[str]:
        """
        Get the active window title.
        
        Returns:
            str: Window title or None if detection fails
        """
        try:
            if self.platform == 'win32':
                return self._get_window_title_windows()
            elif self.platform == 'darwin':
                return self._get_window_title_macos()
            elif self.platform == 'linux':
                return self._get_window_title_linux()
            else:
                return None
        
        except Exception as e:
            logger.error(f"Error getting window title: {e}")
            return None
    
    # Windows implementation
    def _get_active_window_windows(self) -> Optional[str]:
        """Get active window on Windows."""
        if not self.win32_lib:
            return None
        
        try:
            import ctypes
            
            # Get foreground window
            hwnd = self.win32_lib.GetForegroundWindow()
            
            # Get process ID
            pid = ctypes.c_ulong()
            self.win32_lib.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            
            # Get executable name from process ID
            try:
                import psutil
                process = psutil.Process(pid.value)
                return process.name().replace('.exe', '').lower()
            except:
                # Fallback: try to get from window class
                class_name = ctypes.create_string_buffer(256)
                self.win32_lib.GetClassNameA(hwnd, class_name, 256)
                return class_name.value.decode('utf-8', errors='ignore')
        
        except Exception as e:
            logger.error(f"Error getting Windows active window: {e}")
            return None
    
    def _get_window_title_windows(self) -> Optional[str]:
        """Get window title on Windows."""
        if not self.win32_lib:
            return None
        
        try:
            import ctypes
            
            hwnd = self.win32_lib.GetForegroundWindow()
            window_title = ctypes.create_string_buffer(512)
            self.win32_lib.GetWindowTextA(hwnd, window_title, 512)
            return window_title.value.decode('utf-8', errors='ignore')
        
        except Exception as e:
            logger.error(f"Error getting Windows title: {e}")
            return None
    
    # macOS implementation
    def _get_active_window_macos(self) -> Optional[str]:
        """Get active window on macOS."""
        if not self.NSWorkspace:
            return None
        
        try:
            workspace = self.NSWorkspace.sharedWorkspace()
            active_app = workspace.activeApplication()
            if active_app:
                return active_app.get('NSApplicationName', '').lower()
            return None
        
        except Exception as e:
            logger.error(f"Error getting macOS active window: {e}")
            return None
    
    def _get_window_title_macos(self) -> Optional[str]:
        """Get window title on macOS."""
        try:
            from Quartz import CGWindowListCopyWindowInfo, kCGWindowListOptionOnScreenOnly, kCGNullWindowID
            
            windows = CGWindowListCopyWindowInfo(kCGWindowListOptionOnScreenOnly, kCGNullWindowID)
            if windows and len(windows) > 0:
                return windows[0].get('kCGWindowName', '')
            return None
        
        except Exception as e:
            logger.error(f"Error getting macOS title: {e}")
            return None
    
    # Linux implementation
    def _get_active_window_linux(self) -> Optional[str]:
        """Get active window on Linux."""
        try:
            import subprocess
            
            # Try wmctrl
            try:
                result = subprocess.run(['wmctrl', '-l'], capture_output=True, text=True, timeout=2)
                for line in result.stdout.split('\n'):
                    if ' -1 ' in line:  # -1 indicates current window
                        parts = line.split()
                        if len(parts) > 4:
                            return parts[3].lower()
            except FileNotFoundError:
                pass
            
            # Try xdotool
            try:
                result = subprocess.run(['xdotool', 'getactivewindow', 'getwindowname'], 
                                      capture_output=True, text=True, timeout=2)
                if result.stdout:
                    return result.stdout.strip().lower()
            except FileNotFoundError:
                pass
            
            # Try xprop (fallback)
            try:
                result = subprocess.run(['xprop', '-root', '_NET_ACTIVE_WINDOW'], 
                                      capture_output=True, text=True, timeout=2)
                if result.stdout:
                    # Parse window ID and get class
                    window_id = result.stdout.split('#')[-1].strip()
                    result = subprocess.run(['xprop', '-id', window_id, 'WM_CLASS'], 
                                          capture_output=True, text=True, timeout=2)
                    if result.stdout:
                        return result.stdout.lower()
            except FileNotFoundError:
                pass
            
            return None
        
        except Exception as e:
            logger.error(f"Error getting Linux active window: {e}")
            return None
    
    def _get_window_title_linux(self) -> Optional[str]:
        """Get window title on Linux."""
        try:
            import subprocess
            
            # Try xdotool
            try:
                result = subprocess.run(['xdotool', 'getactivewindow', 'getwindowname'], 
                                      capture_output=True, text=True, timeout=2)
                if result.stdout:
                    return result.stdout.strip()
            except FileNotFoundError:
                pass
            
            # Try wmctrl
            try:
                result = subprocess.run(['wmctrl', '-l'], capture_output=True, text=True, timeout=2)
                for line in result.stdout.split('\n'):
                    if ' -1 ' in line:
                        parts = line.split(None, 4)
                        if len(parts) > 4:
                            return parts[4]
            except FileNotFoundError:
                pass
            
            return None
        
        except Exception as e:
            logger.error(f"Error getting Linux title: {e}")
            return None


# Singleton instance
_window_detector = None


def get_window_detector() -> WindowDetector:
    """Get or create singleton WindowDetector instance."""
    global _window_detector
    if _window_detector is None:
        _window_detector = WindowDetector()
    return _window_detector
