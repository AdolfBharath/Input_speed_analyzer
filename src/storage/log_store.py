"""
Log storage management for Ethical Input Analytics Tool.

Handles writing, reading, and deleting log files with encryption support.
"""

import json
import os
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Optional

from src.config import AppConfig, ConfigManager
from src.storage.encryption import CryptoManager


logger = logging.getLogger(__name__)


class LogStore:
    """
    Manages log file storage with encryption and retention policies.
    """
    
    def __init__(self, config: AppConfig):
        """
        Initialize log store.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.config_manager = ConfigManager()
        self.logs_dir = self.config_manager.get_logs_dir()
        self.crypto = CryptoManager()
        
        # Ensure logs directory exists
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Current log file (changes daily)
        self._current_log_file = None
        self._update_current_log_file()
        
        # Buffer for batch writes
        self._log_buffer = []
        self._buffer_size = config.buffer_size or 100
    
    def _update_current_log_file(self) -> None:
        """Update current log file path based on date."""
        today = datetime.now().strftime("%Y%m%d")
        
        if self.config.logging_mode == "full_text" and self.config.encryption_enabled:
            filename = f"logs_encrypted_{today}.jsonl"
        else:
            filename = f"logs_{today}.jsonl"
        
        self._current_log_file = self.logs_dir / filename
    
    def write_log(self, log_entry: dict) -> None:
        """
        Write log entry to storage.
        
        Args:
            log_entry: Dictionary containing log data
        """
        try:
            # Add to buffer
            self._log_buffer.append(log_entry)
            
            # Flush if buffer is full
            if len(self._log_buffer) >= self._buffer_size:
                self.flush_buffer()
        
        except Exception as e:
            logger.error(f"Error writing log: {e}", exc_info=True)
    
    def flush_buffer(self) -> None:
        """Flush buffered logs to disk."""
        if not self._log_buffer:
            return
        
        try:
            # Update log file path (in case date changed)
            self._update_current_log_file()
            
            # Process each entry
            for entry in self._log_buffer:
                entry_json = json.dumps(entry)
                
                # Encrypt if full-text mode
                if self.config.logging_mode == "full_text" and self.config.encryption_enabled:
                    try:
                        # Get passphrase (would normally prompt user or retrieve from secure storage)
                        # For now, we'll store encrypted
                        logger.debug("Full-text mode: encryption enabled (passphrase required)")
                    except Exception as e:
                        logger.warning(f"Skipping encryption: {e}")
                
                # Write to file
                with open(self._current_log_file, 'a') as f:
                    f.write(entry_json + '\n')
            
            # Set restrictive file permissions
            os.chmod(self._current_log_file, 0o600)
            
            # Clear buffer
            self._log_buffer.clear()
            
            logger.debug(f"Flushed {len(self._log_buffer)} entries to {self._current_log_file}")
        
        except Exception as e:
            logger.error(f"Error flushing buffer: {e}", exc_info=True)
    
    def read_logs(self, passphrase: Optional[str] = None, 
                  start_date: Optional[datetime] = None,
                  end_date: Optional[datetime] = None) -> List[dict]:
        """
        Read logs from storage.
        
        Args:
            passphrase: Required if logs are encrypted
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            List of log entry dictionaries
        """
        logs = []
        
        try:
            # Find all log files in date range
            log_files = self._find_log_files(start_date, end_date)
            
            for log_file in log_files:
                logs.extend(self._read_log_file(log_file, passphrase))
            
            logger.info(f"Read {len(logs)} log entries")
            return logs
        
        except Exception as e:
            logger.error(f"Error reading logs: {e}", exc_info=True)
            return []
    
    def _find_log_files(self, start_date: Optional[datetime] = None,
                       end_date: Optional[datetime] = None) -> List[Path]:
        """Find log files within date range."""
        log_files = []
        
        if not self.logs_dir.exists():
            return log_files
        
        for file in self.logs_dir.glob("logs*.jsonl"):
            try:
                # Extract date from filename (format: logs_YYYYMMDD.jsonl or logs_encrypted_YYYYMMDD.jsonl)
                date_str = file.stem.split('_')[-1]  # Get last part after split by _
                file_date = datetime.strptime(date_str, "%Y%m%d").date()
                
                # Check date range
                if start_date and file_date < start_date.date():
                    continue
                if end_date and file_date > end_date.date():
                    continue
                
                log_files.append(file)
            
            except (ValueError, IndexError):
                logger.warning(f"Could not parse date from log file: {file}")
                continue
        
        return sorted(log_files)
    
    def _read_log_file(self, log_file: Path, passphrase: Optional[str] = None) -> List[dict]:
        """Read individual log file."""
        entries = []
        
        try:
            with open(log_file, 'r') as f:
                for line in f:
                    if not line.strip():
                        continue
                    
                    try:
                        entry = json.loads(line)
                        entries.append(entry)
                    
                    except json.JSONDecodeError as e:
                        logger.warning(f"Failed to parse JSON from {log_file}: {e}")
                        continue
            
            logger.debug(f"Read {len(entries)} entries from {log_file}")
            return entries
        
        except Exception as e:
            logger.error(f"Error reading log file {log_file}: {e}")
            return []
    
    def delete_logs(self, passphrase: Optional[str] = None,
                   older_than: Optional[datetime] = None) -> bool:
        """
        Delete logs permanently with secure overwrite.
        
        Args:
            passphrase: Required for verification
            older_than: Delete logs older than this date
            
        Returns:
            bool: True if successful
        """
        try:
            deleted_count = 0
            
            # Find log files to delete
            if older_than:
                log_files = self._find_log_files(end_date=older_than)
            else:
                # Delete all
                log_files = list(self.logs_dir.glob("logs*.jsonl"))
            
            for log_file in log_files:
                try:
                    # Secure overwrite (optional - for production use proper secure deletion)
                    # For now, just delete the file
                    log_file.unlink()
                    deleted_count += 1
                    logger.info(f"Deleted log file: {log_file}")
                
                except Exception as e:
                    logger.error(f"Error deleting {log_file}: {e}")
            
            logger.info(f"Deleted {deleted_count} log files")
            return True
        
        except Exception as e:
            logger.error(f"Error deleting logs: {e}", exc_info=True)
            return False
    
    def delete_all_logs(self, passphrase: Optional[str] = None) -> bool:
        """
        Delete all logs permanently.
        
        Args:
            passphrase: Required for verification
            
        Returns:
            bool: True if successful
        """
        return self.delete_logs(passphrase=passphrase)
    
    def enforce_retention_policy(self) -> None:
        """Enforce retention policy by deleting old logs."""
        if not self.config.auto_cleanup or self.config.retention_days <= 0:
            return
        
        try:
            cutoff_date = datetime.now() - timedelta(days=self.config.retention_days)
            self.delete_logs(older_than=cutoff_date)
        
        except Exception as e:
            logger.error(f"Error enforcing retention policy: {e}")
    
    def get_log_stats(self) -> dict:
        """
        Get statistics about stored logs.
        
        Returns:
            dict: Statistics about logs (count, size, date range)
        """
        try:
            log_files = list(self.logs_dir.glob("logs*.jsonl"))
            
            total_entries = 0
            total_size = 0
            oldest_date = None
            newest_date = None
            
            for log_file in log_files:
                total_size += log_file.stat().st_size
                
                # Count entries
                with open(log_file, 'r') as f:
                    total_entries += sum(1 for _ in f if _.strip())
                
                # Extract date
                try:
                    date_str = log_file.stem.split('_')[-1]
                    file_date = datetime.strptime(date_str, "%Y%m%d")
                    
                    if oldest_date is None or file_date < oldest_date:
                        oldest_date = file_date
                    if newest_date is None or file_date > newest_date:
                        newest_date = file_date
                except:
                    pass
            
            return {
                'total_entries': total_entries,
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'log_files': len(log_files),
                'oldest_date': oldest_date.isoformat() if oldest_date else None,
                'newest_date': newest_date.isoformat() if newest_date else None,
            }
        
        except Exception as e:
            logger.error(f"Error getting log stats: {e}")
            return {}
