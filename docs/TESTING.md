# Testing & Validation Guide

## Overview

This document describes the testing strategy and validation approach for the Ethical Input Analytics Tool.

## Test Structure

```
tests/
├── test_filtering.py        # Application filtering, sensitive field detection
├── test_encryption.py       # Encryption/decryption, key derivation
├── test_config.py          # Configuration loading and validation
└── __init__.py
```

## Running Tests

### Prerequisites

```bash
pip install pytest pytest-cov
```

### Run All Tests

```bash
pytest tests/
```

### Run Specific Test File

```bash
pytest tests/test_filtering.py -v
```

### Run With Coverage Report

```bash
pytest tests/ --cov=src --cov-report=html
```

Coverage report will be generated in `htmlcov/index.html`

### Run Specific Test

```bash
pytest tests/test_filtering.py::TestApplicationFilter::test_blocklist_blocks_browser -v
```

## Test Categories

### 1. Filtering Tests (`test_filtering.py`)

#### TestApplicationFilter
- ✅ Blocklist mode: Browser and password managers blocked
- ✅ Whitelist mode: Only listed apps logged
- ✅ Case-insensitive app name matching
- ✅ Empty app name handling

**Purpose**: Ensure applications are correctly filtered per user settings

**Critical**: Password managers and browsers must never be logged in default configuration

#### TestSensitiveFieldDetector
- ✅ Detects password fields (various naming conventions)
- ✅ Detects API key/token fields
- ✅ Doesn't flag normal fields (email, username, etc.)
- ✅ Case-insensitive field matching

**Purpose**: Ensure sensitive fields are detected and protected

**Critical**: Password fields must never produce keystroke logs

#### TestContentFilter
- ✅ Credit card pattern detection
- ✅ SSN pattern detection
- ✅ Email address detection
- ✅ Phone number detection
- ✅ API key/token detection
- ✅ Normal text not flagged
- ✅ Pattern masking capability

**Purpose**: Ensure sensitive content is detected and can be masked

**Critical**: Financial information patterns must be caught

#### TestAnonymizer
- ✅ Character classification (letter, digit, symbol, space)
- ✅ Metrics-only mode: No characters in output
- ✅ Anonymized mode: Only character classes, no actual text
- ✅ Full-text mode: Contains actual characters (for encryption)

**Purpose**: Ensure proper anonymization per mode

**Critical**: Metrics and anonymized modes must not contain actual characters

#### TestFilteringPipeline
- ✅ Complete pipeline blocks filtered apps
- ✅ Complete pipeline passes non-blocked apps
- ✅ Detects password field context
- ✅ Applies correct mode (metrics/anonymized/full-text)

**Purpose**: End-to-end filtering validation

**Critical**: Pipeline must correctly apply all filters

### 2. Encryption Tests (`test_encryption.py`)

#### TestEncryption
- ✅ Encrypt/decrypt roundtrip works
- ✅ Long text handling
- ✅ Special characters preserved
- ✅ Unicode text preserved
- ✅ Wrong passphrase raises error
- ✅ Empty plaintext handled
- ✅ Different encryptions for same plaintext (random IV/salt)
- ✅ Corrupted ciphertext raises error

**Purpose**: Ensure encryption/decryption correctness and security

**Critical**: Decryption with wrong passphrase must fail immediately

#### TestKeyDerivation
- ✅ Same salt + passphrase = same key
- ✅ Different salts = different keys
- ✅ Key is exactly 32 bytes (256 bits)
- ✅ Different passphrases = different keys

**Purpose**: Ensure PBKDF2 key derivation works correctly

**Critical**: Key derivation must be deterministic and produce correct size

#### TestPassphraseHashing
- ✅ Hash verifies correct passphrase
- ✅ Hash rejects incorrect passphrase
- ✅ Different salts produce different hashes
- ✅ Hash is correct size (64 hex = 32 bytes)

**Purpose**: Ensure passphrase hashing for storage

**Critical**: Password verification must work correctly

#### TestVerifyPassphrase
- ✅ Verify correct passphrase without full decryption
- ✅ Reject wrong passphrase

**Purpose**: Fast passphrase verification without expensive decryption

#### TestEdgeCases
- ✅ Empty passphrase (not recommended)
- ✅ Very long passphrase (1000+ chars)
- ✅ Passphrase with spaces
- ✅ Passphrase case sensitivity

**Purpose**: Ensure robustness and correct error handling

## Security Test Checklist

Before release, manually verify:

- [ ] **Password Field Protection**
  - [ ] Log in to web app with password field
  - [ ] Run tool in full-text mode
  - [ ] Verify password NOT in logs
  - [ ] Verify metrics ARE recorded

- [ ] **Blocked App Protection**
  - [ ] Open Chrome/Firefox
  - [ ] Run tool with default blocklist
  - [ ] Type in browser address bar and content
  - [ ] Verify NO logs created for browser activity

- [ ] **Encryption Correctness**
  - [ ] Enable full-text mode with strong passphrase
  - [ ] Generate logs with sensitive content
  - [ ] Verify encrypted log file is not readable
  - [ ] Decrypt with correct passphrase
  - [ ] Try to decrypt with wrong passphrase (should fail)

- [ ] **File Permissions**
  - [ ] Verify log files have 0600 permissions
  - [ ] Verify config files have 0600 permissions
  - [ ] Other users cannot read logs (on Unix systems)

- [ ] **Data Minimization**
  - [ ] Metrics-only: Verify no characters in logs
  - [ ] Anonymized: Verify no actual text in logs
  - [ ] Full-text: Verify characters present (encrypted)

## Integration Testing

### Test Scenario 1: Full Workflow

```python
# 1. Start application
# 2. Accept consent
# 3. Configure:
#    - Mode: Metrics-only
#    - Blocklist: Add "chrome"
#    - Retention: 7 days
# 4. Type in various apps:
#    - Chrome (should be blocked)
#    - VSCode (should be logged)
#    - Password manager (should be blocked)
# 5. Verify logs created correctly
# 6. Change mode to full-text
# 7. Enter passphrase
# 8. Type in VSCode (should be encrypted)
# 9. View logs (require passphrase)
# 10. Delete all logs
# 11. Verify logs deleted
```

### Test Scenario 2: Password Field Protection

```python
# 1. Open banking website
# 2. Navigate to login form
# 3. Focus on password field
# 4. Type password in password field
# 5. Verify:
#    - Timing metrics recorded
#    - No actual characters recorded
#    - Field classified as "password"
```

### Test Scenario 3: Encryption Workflow

```python
# 1. Set logging mode to full-text
# 2. Set passphrase to "MyP@ssw0rd123!"
# 3. Type text in VSCode
# 4. Stop application
# 5. Manually inspect log file
# 6. Verify content is encrypted (binary/unreadable)
# 7. Restart application
# 8. Try to view logs with wrong passphrase (should fail)
# 9. View logs with correct passphrase (should succeed)
```

### Test Scenario 4: Content Filtering

```python
# 1. Set mode to full-text
# 2. Type credit card number: "4532015112830366"
# 3. Verify it's not logged (filtered)
# 4. Type SSN: "123-45-6789"
# 5. Verify it's not logged (filtered)
# 6. Type email: "test@example.com"
# 7. Verify it's not logged (filtered)
# 8. Type normal text: "hello world"
# 9. Verify it IS logged (not filtered)
```

## Regression Testing

Before each release:

1. Run full test suite
2. Verify 100% pass rate
3. Check code coverage (target: >80%)
4. Run manual integration tests
5. Test on Windows, macOS, Linux (if applicable)

## Performance Testing

Monitor:

- CPU usage during typing
- Memory usage over time
- Lag in keystroke capture
- Disk I/O impact

Target:
- <1% sustained CPU increase
- <50MB memory usage
- <5ms keystroke latency
- <10MB/day disk usage (metrics-only)

## Known Limitations

1. **Incomplete HTML Parsing**: Password field detection relies on common patterns
   - Websites with custom input masking may not be detected
   - Mitigated by: Default allowlist approach, manual configuration

2. **Window Title Limitations**: Some apps don't expose window title
   - Sensitive field detection may not work
   - Mitigated by: Filtering by app name instead

3. **Keystroke Interception**: pynput runs in same process
   - Compromised process can access keystrokes
   - Mitigated by: Recommend privileged process for high-security use

4. **Passphrase Storage**: Passphrase must be entered each time
   - Cannot persist passphrase securely
   - Design decision for security (not stored)

## Future Improvements

- [ ] Machine learning for sensitive field detection
- [ ] Hardware-backed encryption (TPM)
- [ ] Separate privileged input capture process
- [ ] Multi-layer encryption with escrow
- [ ] Audit logging of all access
- [ ] Field-level encryption

---

**Last Updated**: 2024-01-15
**Version**: 1.0
