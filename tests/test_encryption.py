"""
Unit tests for encryption and decryption.

Tests ensure that encryption/decryption works correctly and
secure key derivation is implemented.
"""

import unittest
import os

from src.storage.encryption import CryptoManager


class TestEncryption(unittest.TestCase):
    """Test encryption and decryption."""
    
    def test_encrypt_decrypt_roundtrip(self):
        """Encrypting and decrypting should recover original text."""
        plaintext = "Hello, World!"
        passphrase = "MySecurePassphrase123!"
        
        encrypted = CryptoManager.encrypt(plaintext, passphrase)
        decrypted = CryptoManager.decrypt(encrypted, passphrase)
        
        self.assertEqual(plaintext, decrypted)
    
    def test_encrypt_decrypt_long_text(self):
        """Should handle long text."""
        plaintext = "The quick brown fox jumps over the lazy dog. " * 100
        passphrase = "LongPassphrase123!"
        
        encrypted = CryptoManager.encrypt(plaintext, passphrase)
        decrypted = CryptoManager.decrypt(encrypted, passphrase)
        
        self.assertEqual(plaintext, decrypted)
    
    def test_encrypt_decrypt_special_chars(self):
        """Should handle special characters."""
        plaintext = "!@#$%^&*()[]{}+-=<>,.?/~`|\\\"'"
        passphrase = "TestPass123!"
        
        encrypted = CryptoManager.encrypt(plaintext, passphrase)
        decrypted = CryptoManager.decrypt(encrypted, passphrase)
        
        self.assertEqual(plaintext, decrypted)
    
    def test_encrypt_decrypt_unicode(self):
        """Should handle unicode characters."""
        plaintext = "Hello 世界 مرحبا мир"
        passphrase = "UniPass123!"
        
        encrypted = CryptoManager.encrypt(plaintext, passphrase)
        decrypted = CryptoManager.decrypt(encrypted, passphrase)
        
        self.assertEqual(plaintext, decrypted)
    
    def test_wrong_passphrase_fails(self):
        """Decrypting with wrong passphrase should fail."""
        plaintext = "Secret message"
        correct_pass = "CorrectPass123!"
        wrong_pass = "WrongPass456!"
        
        encrypted = CryptoManager.encrypt(plaintext, correct_pass)
        
        with self.assertRaises(ValueError):
            CryptoManager.decrypt(encrypted, wrong_pass)
    
    def test_empty_plaintext(self):
        """Should handle empty plaintext."""
        plaintext = ""
        passphrase = "Pass123!"
        
        encrypted = CryptoManager.encrypt(plaintext, passphrase)
        decrypted = CryptoManager.decrypt(encrypted, passphrase)
        
        self.assertEqual(plaintext, decrypted)
    
    def test_encrypt_produces_different_ciphertexts(self):
        """Encrypting same text twice should produce different ciphertexts."""
        plaintext = "Same message"
        passphrase = "Pass123!"
        
        encrypted1 = CryptoManager.encrypt(plaintext, passphrase)
        encrypted2 = CryptoManager.encrypt(plaintext, passphrase)
        
        # Different encryption due to random salt and IV
        self.assertNotEqual(encrypted1, encrypted2)
        
        # But both should decrypt to same plaintext
        decrypted1 = CryptoManager.decrypt(encrypted1, passphrase)
        decrypted2 = CryptoManager.decrypt(encrypted2, passphrase)
        self.assertEqual(decrypted1, plaintext)
        self.assertEqual(decrypted2, plaintext)
    
    def test_corrupted_ciphertext_fails(self):
        """Corrupted ciphertext should fail decryption."""
        plaintext = "Test data"
        passphrase = "Pass123!"
        
        encrypted = CryptoManager.encrypt(plaintext, passphrase)
        
        # Corrupt the encrypted data
        corrupted = encrypted[:-5] + "XXXXX"
        
        with self.assertRaises(ValueError):
            CryptoManager.decrypt(corrupted, passphrase)


class TestKeyDerivation(unittest.TestCase):
    """Test PBKDF2 key derivation."""
    
    def test_same_salt_same_key(self):
        """Same passphrase + salt should produce same key."""
        passphrase = "TestPass123!"
        salt = os.urandom(16)
        
        key1 = CryptoManager._derive_key(passphrase, salt)
        key2 = CryptoManager._derive_key(passphrase, salt)
        
        self.assertEqual(key1, key2)
    
    def test_different_salt_different_key(self):
        """Different salts should produce different keys."""
        passphrase = "TestPass123!"
        salt1 = os.urandom(16)
        salt2 = os.urandom(16)
        
        key1 = CryptoManager._derive_key(passphrase, salt1)
        key2 = CryptoManager._derive_key(passphrase, salt2)
        
        self.assertNotEqual(key1, key2)
    
    def test_key_size(self):
        """Derived key should be 256 bits (32 bytes)."""
        passphrase = "TestPass123!"
        salt = os.urandom(16)
        
        key = CryptoManager._derive_key(passphrase, salt)
        
        self.assertEqual(len(key), 32)  # 256 bits
    
    def test_different_passphrase_different_key(self):
        """Different passphrases should produce different keys."""
        salt = os.urandom(16)
        pass1 = "FirstPass123!"
        pass2 = "SecondPass456!"
        
        key1 = CryptoManager._derive_key(pass1, salt)
        key2 = CryptoManager._derive_key(pass2, salt)
        
        self.assertNotEqual(key1, key2)


class TestPassphraseHashing(unittest.TestCase):
    """Test passphrase hashing and verification."""
    
    def test_hash_and_verify_correct(self):
        """Should verify correct passphrase."""
        passphrase = "MySecurePass123!"
        hash_hex, salt_hex = CryptoManager.hash_passphrase(passphrase)
        
        result = CryptoManager.verify_passphrase_hash(passphrase, hash_hex, salt_hex)
        self.assertTrue(result)
    
    def test_hash_and_verify_incorrect(self):
        """Should reject incorrect passphrase."""
        correct_pass = "CorrectPass123!"
        wrong_pass = "WrongPass456!"
        
        hash_hex, salt_hex = CryptoManager.hash_passphrase(correct_pass)
        
        result = CryptoManager.verify_passphrase_hash(wrong_pass, hash_hex, salt_hex)
        self.assertFalse(result)
    
    def test_hash_produces_different_hashes(self):
        """Same passphrase with different salts should produce different hashes."""
        passphrase = "TestPass123!"
        
        hash1, salt1 = CryptoManager.hash_passphrase(passphrase)
        hash2, salt2 = CryptoManager.hash_passphrase(passphrase)
        
        # Different salts and hashes
        self.assertNotEqual(salt1, salt2)
        self.assertNotEqual(hash1, hash2)
        
        # But both verify the passphrase
        self.assertTrue(CryptoManager.verify_passphrase_hash(passphrase, hash1, salt1))
        self.assertTrue(CryptoManager.verify_passphrase_hash(passphrase, hash2, salt2))
    
    def test_hash_length(self):
        """Hash should be 32 bytes (256 bits)."""
        passphrase = "TestPass123!"
        hash_hex, salt_hex = CryptoManager.hash_passphrase(passphrase)
        
        # Hex string of 32 bytes = 64 hex characters
        self.assertEqual(len(hash_hex), 64)
        # Hex string of 16 bytes = 32 hex characters
        self.assertEqual(len(salt_hex), 32)


class TestVerifyPassphrase(unittest.TestCase):
    """Test passphrase verification without full decryption."""
    
    def test_verify_correct_passphrase(self):
        """Should verify correct passphrase."""
        plaintext = "Test data"
        passphrase = "CorrectPass123!"
        
        encrypted = CryptoManager.encrypt(plaintext, passphrase)
        
        result = CryptoManager.verify_passphrase(encrypted, passphrase)
        self.assertTrue(result)
    
    def test_verify_wrong_passphrase(self):
        """Should reject wrong passphrase."""
        plaintext = "Test data"
        correct_pass = "CorrectPass123!"
        wrong_pass = "WrongPass456!"
        
        encrypted = CryptoManager.encrypt(plaintext, correct_pass)
        
        result = CryptoManager.verify_passphrase(encrypted, wrong_pass)
        self.assertFalse(result)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error handling."""
    
    def test_empty_passphrase(self):
        """Should handle empty passphrase (not recommended but possible)."""
        plaintext = "Test"
        passphrase = ""
        
        encrypted = CryptoManager.encrypt(plaintext, passphrase)
        decrypted = CryptoManager.decrypt(encrypted, passphrase)
        
        self.assertEqual(plaintext, decrypted)
    
    def test_very_long_passphrase(self):
        """Should handle very long passphrases."""
        plaintext = "Test"
        passphrase = "x" * 1000
        
        encrypted = CryptoManager.encrypt(plaintext, passphrase)
        decrypted = CryptoManager.decrypt(encrypted, passphrase)
        
        self.assertEqual(plaintext, decrypted)
    
    def test_whitespace_in_passphrase(self):
        """Should preserve whitespace in passphrase."""
        plaintext = "Test"
        passphrase_with_space = "my pass word  with  spaces"
        passphrase_without_space = "mypasswordwithspaces"
        
        encrypted = CryptoManager.encrypt(plaintext, passphrase_with_space)
        
        # Should fail with wrong passphrase (without spaces)
        with self.assertRaises(ValueError):
            CryptoManager.decrypt(encrypted, passphrase_without_space)
        
        # Should succeed with correct passphrase (with spaces)
        decrypted = CryptoManager.decrypt(encrypted, passphrase_with_space)
        self.assertEqual(plaintext, decrypted)


if __name__ == '__main__':
    unittest.main()
