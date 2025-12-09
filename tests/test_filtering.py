"""
Unit tests for filtering and anonymization.

Tests ensure that sensitive data is properly filtered and anonymized.
"""

import unittest
from datetime import datetime

from src.filtering.pipeline import (
    ApplicationFilter, SensitiveFieldDetector, ContentFilter,
    Anonymizer, FilteringPipeline
)
from src.core.input_listener import KeystrokeEvent, KeyType
from src.config import AppConfig


class TestApplicationFilter(unittest.TestCase):
    """Test application-level filtering."""
    
    def setUp(self):
        self.config = AppConfig()
        self.filter = ApplicationFilter(self.config)
    
    def test_blocklist_blocks_browser(self):
        """Blocked apps should not be logged."""
        self.config.filter_mode = "blacklist"
        self.config.blocked_apps = ["chrome", "firefox"]
        
        self.assertFalse(self.filter.should_log_app("chrome"))
        self.assertFalse(self.filter.should_log_app("Firefox"))
        self.assertTrue(self.filter.should_log_app("vscode"))
    
    def test_blocklist_blocks_password_manager(self):
        """Password managers should be blocked by default."""
        self.config.filter_mode = "blacklist"
        self.config.blocked_apps = ["1password", "lastpass", "keepass"]
        
        self.assertFalse(self.filter.should_log_app("1password"))
        self.assertFalse(self.filter.should_log_app("LastPass"))
        self.assertTrue(self.filter.should_log_app("slack"))
    
    def test_whitelist_only_allows_listed(self):
        """Whitelist mode should only log listed apps."""
        self.config.filter_mode = "whitelist"
        self.config.allowed_apps = ["vscode", "sublime"]
        
        self.assertTrue(self.filter.should_log_app("vscode"))
        self.assertFalse(self.filter.should_log_app("chrome"))
    
    def test_case_insensitive_matching(self):
        """App matching should be case-insensitive."""
        self.config.filter_mode = "blacklist"
        self.config.blocked_apps = ["chrome"]
        
        self.assertFalse(self.filter.should_log_app("Chrome"))
        self.assertFalse(self.filter.should_log_app("CHROME"))
        self.assertFalse(self.filter.should_log_app("google chrome"))


class TestSensitiveFieldDetector(unittest.TestCase):
    """Test sensitive field detection."""
    
    def setUp(self):
        self.detector = SensitiveFieldDetector()
    
    def test_detects_password_field_common_names(self):
        """Should detect common password field names."""
        sensitive_fields = [
            "password",
            "Password",
            "PASSWORD",
            "passwd",
            "pwd",
            "pin",
            "PIN",
            "secret",
            "api_key",
            "api-key",
        ]
        
        for field_name in sensitive_fields:
            self.assertTrue(
                self.detector.is_sensitive_field(field_name),
                f"Should detect: {field_name}"
            )
    
    def test_does_not_detect_normal_fields(self):
        """Should not detect normal fields as sensitive."""
        normal_fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "comments",
            "text",
        ]
        
        for field_name in normal_fields:
            self.assertFalse(
                self.detector.is_sensitive_field(field_name),
                f"Should not detect: {field_name}"
            )


class TestContentFilter(unittest.TestCase):
    """Test content pattern filtering."""
    
    def setUp(self):
        self.filter = ContentFilter()
    
    def test_detects_credit_card_patterns(self):
        """Should detect credit card numbers."""
        credit_cards = [
            "4532015112830366",
            "5425233010103442",
            "378282246310005",  # AmEx (15 digits)
            "1234567890123456",  # Generic 16-digit
        ]
        
        for cc in credit_cards:
            self.assertTrue(
                self.filter.matches_sensitive_pattern(cc),
                f"Should detect credit card: {cc}"
            )
    
    def test_detects_ssn_patterns(self):
        """Should detect Social Security Numbers."""
        ssns = [
            "123-45-6789",
            "999-99-9999",
        ]
        
        for ssn in ssns:
            self.assertTrue(
                self.filter.matches_sensitive_pattern(ssn),
                f"Should detect SSN: {ssn}"
            )
    
    def test_detects_email_patterns(self):
        """Should detect email addresses."""
        emails = [
            "user@example.com",
            "john.doe@company.co.uk",
            "test+tag@domain.org",
        ]
        
        for email in emails:
            self.assertTrue(
                self.filter.matches_sensitive_pattern(email),
                f"Should detect email: {email}"
            )
    
    def test_does_not_detect_normal_text(self):
        """Should not flag normal text."""
        normal_texts = [
            "hello",
            "the quick brown fox",
            "123 abc",
        ]
        
        for text in normal_texts:
            self.assertFalse(
                self.filter.matches_sensitive_pattern(text),
                f"Should not detect: {text}"
            )
    
    def test_masks_pattern(self):
        """Should mask sensitive patterns."""
        text = "Call me at 555-123-4567 or email john@example.com"
        masked = self.filter.mask_pattern(text)
        
        # Should contain mask markers
        self.assertIn("<email>", masked)
        self.assertIn("<phone>", masked)


class TestAnonymizer(unittest.TestCase):
    """Test anonymization functions."""
    
    def test_letter_classification(self):
        """Should classify letters correctly."""
        self.assertEqual(Anonymizer.get_character_class('a'), "LETTER")
        self.assertEqual(Anonymizer.get_character_class('Z'), "LETTER")
    
    def test_digit_classification(self):
        """Should classify digits correctly."""
        self.assertEqual(Anonymizer.get_character_class('0'), "DIGIT")
        self.assertEqual(Anonymizer.get_character_class('9'), "DIGIT")
    
    def test_symbol_classification(self):
        """Should classify symbols correctly."""
        self.assertEqual(Anonymizer.get_character_class('!'), "SYMBOL")
        self.assertEqual(Anonymizer.get_character_class('@'), "SYMBOL")
        self.assertEqual(Anonymizer.get_character_class('#'), "SYMBOL")
    
    def test_anonymized_character_for_letter(self):
        """Should anonymize letters to 'L'."""
        self.assertEqual(Anonymizer.get_anonymized_character('a'), 'L')
        self.assertEqual(Anonymizer.get_anonymized_character('Z'), 'L')
    
    def test_anonymized_character_for_digit(self):
        """Should anonymize digits to '9'."""
        self.assertEqual(Anonymizer.get_anonymized_character('0'), '9')
        self.assertEqual(Anonymizer.get_anonymized_character('5'), '9')
    
    def test_anonymized_character_for_symbol(self):
        """Should anonymize symbols to 'S'."""
        self.assertEqual(Anonymizer.get_anonymized_character('!'), 'S')
        self.assertEqual(Anonymizer.get_anonymized_character('@'), 'S')
    
    def test_metrics_only_no_text(self):
        """Metrics-only mode should not contain text."""
        event = KeystrokeEvent(
            timestamp=datetime.now(),
            key='a',
            key_type=KeyType.LETTER,
            application='vscode',
            window_title='test.py'
        )
        
        metrics = Anonymizer.anonymize_to_metrics_only(event)
        
        self.assertNotIn('character', metrics)
        self.assertNotIn('anonymized_char', metrics)
        self.assertEqual(metrics['mode'], 'metrics_only')
    
    def test_anonymized_no_actual_chars(self):
        """Anonymized mode should not contain actual characters."""
        event = KeystrokeEvent(
            timestamp=datetime.now(),
            key='s',  # Single character, not full password
            key_type=KeyType.LETTER,
            application='browser',
            window_title='password field'
        )
        
        anon = Anonymizer.anonymize_to_anonymized_text(event)
        
        # Check that the anonymized_char is 'L', not the actual 's'
        self.assertEqual(anon['anonymized_char'], 'L')
        self.assertNotIn('key', anon)  # Should not have 'key' field with actual char
        self.assertEqual(anon['mode'], 'anonymized')
    
    def test_full_text_contains_actual(self):
        """Full-text mode should contain actual characters (for encryption)."""
        event = KeystrokeEvent(
            timestamp=datetime.now(),
            key='a',
            key_type=KeyType.LETTER,
            application='vscode',
            window_title='test.py'
        )
        
        full = Anonymizer.anonymize_to_full_text(event, "context")
        
        self.assertEqual(full['character'], 'a')
        self.assertEqual(full['mode'], 'full_text')


class TestFilteringPipeline(unittest.TestCase):
    """Test complete filtering pipeline."""
    
    def setUp(self):
        self.config = AppConfig()
        self.config.logging_mode = "metrics_only"
        self.config.filter_mode = "blacklist"
        self.config.blocked_apps = ["chrome", "firefox"]
        self.pipeline = FilteringPipeline(self.config)
    
    def test_filters_blocked_app(self):
        """Pipeline should filter blocked applications."""
        event = KeystrokeEvent(
            timestamp=datetime.now(),
            key='a',
            key_type=KeyType.LETTER,
            application='chrome',
            window_title='Google'
        )
        
        result = self.pipeline.process(event)
        self.assertIsNone(result)
    
    def test_allows_non_blocked_app(self):
        """Pipeline should allow non-blocked applications."""
        event = KeystrokeEvent(
            timestamp=datetime.now(),
            key='a',
            key_type=KeyType.LETTER,
            application='vscode',
            window_title='main.py'
        )
        
        result = self.pipeline.process(event)
        self.assertIsNotNone(result)
        self.assertEqual(result['application'], 'vscode')
    
    def test_detects_password_field(self):
        """Pipeline should detect password field context."""
        event = KeystrokeEvent(
            timestamp=datetime.now(),
            key='a',
            key_type=KeyType.LETTER,
            application='browser',
            window_title='password field'
        )
        
        result = self.pipeline.process(event)
        # In metrics-only mode with password field, should still log but only metrics
        self.assertIsNotNone(result)
        self.assertEqual(result['mode'], 'metrics_only')


if __name__ == '__main__':
    unittest.main()
