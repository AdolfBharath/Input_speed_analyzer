"""
Encryption and secure storage for Ethical Input Analytics Tool.

Implements AES-256 encryption with PBKDF2 key derivation.
"""

import os
import base64
import logging
from typing import Optional

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding as sym_padding


logger = logging.getLogger(__name__)


class CryptoManager:
    """
    Manages encryption and decryption of sensitive log data.
    
    Uses AES-256 in CBC mode with PBKDF2 key derivation.
    """
    
    # Encryption parameters
    KEY_SIZE = 32  # 256 bits for AES-256
    SALT_SIZE = 16  # 128 bits
    IV_SIZE = 16  # 128 bits for AES block size
    ITERATIONS = 100000  # PBKDF2 iterations (per NIST recommendations)
    BLOCK_SIZE = 128  # AES block size in bits
    
    @staticmethod
    def _derive_key(passphrase: str, salt: bytes) -> bytes:
        """
        Derive encryption key from passphrase using PBKDF2.
        
        Args:
            passphrase: User-provided passphrase
            salt: Random salt bytes
            
        Returns:
            bytes: Derived encryption key (256 bits)
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=CryptoManager.KEY_SIZE,
            salt=salt,
            iterations=CryptoManager.ITERATIONS,
            backend=default_backend()
        )
        return kdf.derive(passphrase.encode('utf-8'))
    
    @staticmethod
    def encrypt(data: str, passphrase: str) -> str:
        """
        Encrypt plaintext data using AES-256-CBC.
        
        Args:
            data: Plaintext to encrypt
            passphrase: User-provided passphrase
            
        Returns:
            str: Base64-encoded encrypted data with salt and IV
            
        Raises:
            ValueError: If encryption fails
        """
        try:
            # Generate random salt and IV
            salt = os.urandom(CryptoManager.SALT_SIZE)
            iv = os.urandom(CryptoManager.IV_SIZE)
            
            # Derive encryption key
            key = CryptoManager._derive_key(passphrase, salt)
            
            # Pad plaintext to AES block size
            padder = sym_padding.PKCS7(CryptoManager.BLOCK_SIZE).padder()
            padded_data = padder.update(data.encode('utf-8')) + padder.finalize()
            
            # Encrypt
            cipher = Cipher(
                algorithms.AES(key),
                modes.CBC(iv),
                backend=default_backend()
            )
            encryptor = cipher.encryptor()
            ciphertext = encryptor.update(padded_data) + encryptor.finalize()
            
            # Combine salt + IV + ciphertext
            encrypted_blob = salt + iv + ciphertext
            
            # Encode as Base64 for storage
            encoded = base64.b64encode(encrypted_blob).decode('ascii')
            
            logger.debug(f"Encrypted {len(data)} bytes")
            return encoded
        
        except Exception as e:
            logger.error(f"Encryption failed: {e}", exc_info=True)
            raise ValueError(f"Encryption failed: {e}") from e
    
    @staticmethod
    def decrypt(encrypted_str: str, passphrase: str) -> str:
        """
        Decrypt AES-256-CBC encrypted data.
        
        Args:
            encrypted_str: Base64-encoded encrypted data
            passphrase: User-provided passphrase
            
        Returns:
            str: Decrypted plaintext
            
        Raises:
            ValueError: If decryption fails or passphrase is wrong
        """
        try:
            # Decode Base64
            encrypted_blob = base64.b64decode(encrypted_str.encode('ascii'))
            
            # Extract salt, IV, and ciphertext
            if len(encrypted_blob) < CryptoManager.SALT_SIZE + CryptoManager.IV_SIZE:
                raise ValueError("Encrypted data too short")
            
            salt = encrypted_blob[:CryptoManager.SALT_SIZE]
            iv = encrypted_blob[CryptoManager.SALT_SIZE:CryptoManager.SALT_SIZE + CryptoManager.IV_SIZE]
            ciphertext = encrypted_blob[CryptoManager.SALT_SIZE + CryptoManager.IV_SIZE:]
            
            # Derive key using same salt
            key = CryptoManager._derive_key(passphrase, salt)
            
            # Decrypt
            cipher = Cipher(
                algorithms.AES(key),
                modes.CBC(iv),
                backend=default_backend()
            )
            decryptor = cipher.decryptor()
            padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()
            
            # Remove padding
            unpadder = sym_padding.PKCS7(CryptoManager.BLOCK_SIZE).unpadder()
            plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()
            
            logger.debug(f"Decrypted {len(plaintext)} bytes")
            return plaintext.decode('utf-8')
        
        except ValueError as e:
            logger.error(f"Decryption failed: {e}")
            raise ValueError(f"Decryption failed - wrong passphrase or corrupted data: {e}") from e
        
        except Exception as e:
            logger.error(f"Decryption failed: {e}", exc_info=True)
            raise ValueError(f"Decryption failed: {e}") from e
    
    @staticmethod
    def verify_passphrase(encrypted_data: str, passphrase: str) -> bool:
        """
        Verify if passphrase is correct without full decryption.
        
        Args:
            encrypted_data: Encrypted data
            passphrase: Passphrase to verify
            
        Returns:
            bool: True if passphrase is correct
        """
        try:
            CryptoManager.decrypt(encrypted_data, passphrase)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def hash_passphrase(passphrase: str, salt: Optional[bytes] = None) -> tuple[str, str]:
        """
        Create a hash of passphrase for verification.
        
        Args:
            passphrase: Passphrase to hash
            salt: Optional salt (will be generated if None)
            
        Returns:
            tuple: (hash_hex, salt_hex) for storage
        """
        if salt is None:
            salt = os.urandom(16)
        
        # Use PBKDF2 to hash passphrase
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        hash_bytes = kdf.derive(passphrase.encode('utf-8'))
        
        return hash_bytes.hex(), salt.hex()
    
    @staticmethod
    def verify_passphrase_hash(passphrase: str, hash_hex: str, salt_hex: str) -> bool:
        """
        Verify passphrase against stored hash.
        
        Args:
            passphrase: Passphrase to verify
            hash_hex: Stored hash
            salt_hex: Stored salt
            
        Returns:
            bool: True if passphrase matches
        """
        try:
            salt = bytes.fromhex(salt_hex)
            computed_hash, _ = CryptoManager.hash_passphrase(passphrase, salt)
            return computed_hash == hash_hex
        except Exception as e:
            logger.error(f"Error verifying passphrase: {e}")
            return False


class LogEntry:
    """Base log entry class."""
    pass


class MetricsLogEntry(LogEntry):
    """Log entry in metrics-only mode (no text stored)."""
    
    def __init__(self, timestamp: str, application: str, key_type: str, 
                 duration_ms: float = 0.0, typing_speed_wpm: float = 0.0,
                 error_rate: float = 0.0):
        self.timestamp = timestamp
        self.application = application
        self.key_type = key_type
        self.duration_ms = duration_ms
        self.typing_speed_wpm = typing_speed_wpm
        self.error_rate = error_rate
        self.mode = 'metrics_only'
    
    def to_dict(self) -> dict:
        return {
            'timestamp': self.timestamp,
            'application': self.application,
            'key_type': self.key_type,
            'duration_ms': self.duration_ms,
            'typing_speed_wpm': self.typing_speed_wpm,
            'error_rate': self.error_rate,
            'mode': self.mode,
        }


class AnonymizedLogEntry(LogEntry):
    """Log entry in anonymized-text mode (no actual characters)."""
    
    def __init__(self, timestamp: str, application: str, character_class: str,
                 anonymized_char: str, duration_ms: float = 0.0):
        self.timestamp = timestamp
        self.application = application
        self.character_class = character_class
        self.anonymized_char = anonymized_char
        self.duration_ms = duration_ms
        self.mode = 'anonymized'
    
    def to_dict(self) -> dict:
        return {
            'timestamp': self.timestamp,
            'application': self.application,
            'character_class': self.character_class,
            'anonymized_char': self.anonymized_char,
            'duration_ms': self.duration_ms,
            'mode': self.mode,
        }


class FullTextLogEntry(LogEntry):
    """Log entry in full-text mode (encrypted)."""
    
    def __init__(self, timestamp: str, application: str, character: str,
                 duration_ms: float = 0.0, context_window: str = ""):
        self.timestamp = timestamp
        self.application = application
        self.character = character
        self.duration_ms = duration_ms
        self.context_window = context_window
        self.mode = 'full_text'
    
    def to_dict(self) -> dict:
        return {
            'timestamp': self.timestamp,
            'application': self.application,
            'character': self.character,
            'duration_ms': self.duration_ms,
            'context_window': self.context_window,
            'mode': self.mode,
        }
