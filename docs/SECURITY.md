# Security & Privacy Documentation

## Overview

This document outlines the security and privacy measures implemented in the Ethical Input Analytics Tool.

## Security Model

### Threat Model

We consider the following threats:

1. **Local file access by malware/attacker**
   - Mitigation: File permissions (0600), encryption for full-text logs
   
2. **Passphrase guessing**
   - Mitigation: PBKDF2 with 100k iterations, strong passphrase requirements
   
3. **Memory dumps (e.g., by rootkit/hypervisor)**
   - Mitigation: Clear buffers after flush, don't store passphrases in memory
   
4. **Keystroke interception in transit**
   - Mitigation: No network transmission by default, local storage only
   
5. **Unauthorized access to logs**
   - Mitigation: File permissions, encryption, user control over access

### Out of Scope

- Physical security (someone accessing your computer)
- OS-level vulnerabilities
- Compromised system with root/admin access
- Side-channel attacks (timing, power consumption)

## Encryption Details

### Algorithm Selection

- **Cipher**: AES-256 in CBC mode
  - 256-bit keys provide strong security
  - CBC mode requires IV for each encryption
  
- **Key Derivation**: PBKDF2-SHA256 with 100,000 iterations
  - Follows NIST SP 800-132 recommendations
  - Slows brute-force attacks significantly
  - Each derivation takes ~100ms on modern CPU

- **Random Generation**: os.urandom() for salt and IV
  - Cryptographically secure random number generator
  - Salt size: 128 bits
  - IV size: 128 bits

### Encryption Flow

```
User Passphrase
    ↓
PBKDF2(passphrase, salt, 100000 iterations, SHA256)
    ↓
256-bit encryption key
    ↓
AES-256-CBC encrypt(plaintext, key, IV)
    ↓
salt (16 bytes) + IV (16 bytes) + ciphertext → Base64 encode
    ↓
Store in file with 0600 permissions
```

### Decryption Flow

```
Read encrypted file
    ↓
Base64 decode
    ↓
Extract: salt (first 16 bytes), IV (next 16 bytes), ciphertext (rest)
    ↓
Ask user for passphrase
    ↓
PBKDF2(passphrase, salt, 100000 iterations, SHA256)
    ↓
AES-256-CBC decrypt(ciphertext, key, IV)
    ↓
Verify integrity (plaintext decodes as valid JSON)
    ↓
Return plaintext
```

## File Permissions

### Log Files

- **Permissions**: 0600 (owner read/write, no group/other access)
- **Platform-specific**:
  - Linux/macOS: Standard Unix permissions
  - Windows: ACLs set to owner-only via ctypes
  
### Configuration Files

- **Permissions**: 0600 (same as log files)
- **Contains**: User preferences, encryption salt (not passphrase)
- **Access control**: Enforced at file creation time

### OS-Level Protections

- Linux: SELinux/AppArmor can provide additional confinement
- Windows: NTFS permissions restrict access
- macOS: TCC (Transparency, Consent, Compliance) controls keyboard access

## Passphrase Management

### What We Do NOT Do

❌ Store the actual passphrase anywhere
❌ Cache passphrase in memory longer than needed
❌ Log passphrase in any debug output
❌ Transmit passphrase over network
❌ Use passphrase as encryption key directly

### What We DO Do

✅ Derive encryption key from passphrase via PBKDF2
✅ Clear passphrase from memory after use
✅ Require passphrase entry to decrypt logs
✅ Use different salt per user/device
✅ Hash passphrase with strong KDF for verification

### Passphrase Requirements

Recommended:
- Minimum 16 characters
- Mix of: uppercase, lowercase, numbers, symbols
- Not a dictionary word
- Not personal information

Example strong passphrase:
```
MyK3yL0gT00l!@#2024SecurePass
```

## Data Minimization

### Default Mode: Metrics-Only

No personal data stored:
```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "application": "vscode",
  "key_type": "LETTER",
  "duration_ms": 125
}
```

**Privacy**: Cannot identify what was typed

### Anonymized Mode

Character classes only:
```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "application": "vscode",
  "character_class": "LETTER",
  "anonymized_char": "L",
  "duration_ms": 125
}
```

**Privacy**: General typing patterns analyzable, but not actual text

### Full-Text Mode (Encrypted)

Actual keystrokes, but encrypted:
```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "application": "vscode",
  "character": "a",
  "duration_ms": 125,
  "context_window": "hello[a]nd"
}
```

**Privacy**: Encrypted with AES-256, requires passphrase to read

## Content Filtering

### Automatic Detection

The following content is filtered/masked:

1. **Password Fields**
   - HTML: input type="password"
   - Common names: password, passwd, pwd, pin, secret, token
   
2. **Sensitive Patterns**
   - Credit cards: \d{13,19}
   - Social Security Numbers: \d{3}-\d{2}-\d{4}
   - Email addresses: [a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}
   - Phone numbers: \d{3}[-.\s]?\d{3}[-.\s]?\d{4}
   - API keys/tokens: (api[_-]?key|secret)[:\s=][a-zA-Z0-9_\-]{20,}

3. **Application Blocklist** (default)
   - All major browsers: Chrome, Firefox, Safari, Edge, Brave, etc.
   - Password managers: 1Password, LastPass, KeePass, Bitwarden, etc.
   - Banking apps
   - Healthcare systems

### Custom Filtering

Users can configure:
- Add applications to blocklist
- Create allowlist (whitelist mode)
- Set retention periods
- Define sensitive content patterns

## Privacy by Design

### Principles

1. **Data Minimization**: Collect only what's needed
2. **Transparency**: User always knows logging is active
3. **Retention Limits**: Auto-delete old logs
4. **User Control**: Easy pause/resume and deletion
5. **Local Storage**: No cloud transmission by default
6. **Encryption**: Strong encryption for full-text mode
7. **Auditability**: Clear code structure for review

### Consent Flow

1. First run → Consent dialog (can be declined)
2. Configuration wizard → Choose mode and apps
3. Active indicator → Always visible when logging
4. Settings accessible → Change privacy settings anytime
5. Deletion possible → Complete data removal option

## Compliance

### GDPR (EU)

- **Article 7 (Consent)**: Explicit, informed consent required
- **Article 13 (Transparency)**: Privacy notice provided at consent
- **Article 15 (Access)**: Users can view their own logs
- **Article 17 (Right to delete)**: Delete All Logs feature
- **Article 32 (Security)**: AES-256 encryption, file permissions

### CCPA (California)

- **Consumer Rights**: Users can access, delete, and export data
- **Transparency**: Clear disclosure of data collection
- **Opt-out**: Decline consent on first run
- **Data Sale**: No third-party sharing (logs are local only)

### HIPAA (Healthcare)

- Not recommended for healthcare applications without additional controls
- Full-text mode in healthcare requires BAA (Business Associate Agreement)

## Vulnerability Disclosure

If you discover a security vulnerability:

1. **Do NOT** disclose publicly
2. Email: security@example.com
3. Include:
   - Description of vulnerability
   - Steps to reproduce
   - Suggested fix (if applicable)
4. Allow 90 days for fix before public disclosure

## Security Audit Checklist

Before deployment, verify:

- [ ] Encryption key derivation uses PBKDF2 with 100k+ iterations
- [ ] Log files have 0600 permissions
- [ ] Passphrases never stored or logged
- [ ] Password fields detected and filtered
- [ ] Sensitive patterns masked
- [ ] Application blocklist includes major services
- [ ] Retention policies enforced
- [ ] User consent obtained before logging
- [ ] Consent dialog clearly explains data collection
- [ ] Delete logs functionality works
- [ ] Encryption/decryption tested with various passphrases
- [ ] No plaintext sensitive data in logs (except full-text encrypted mode)
- [ ] Network access disabled (local storage only)
- [ ] Source code reviewed for hardcoded credentials
- [ ] Dependencies scanned for known vulnerabilities

## Resources

- [NIST SP 800-132 - PBKDF2](https://pages.nist.gov/800-63-3/sp800-132.html)
- [OWASP Cryptographic Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
- [GDPR Data Protection](https://gdpr-info.eu/)
- [CCPA Privacy Rights](https://oag.ca.gov/privacy/ccpa)

---

**Last Updated**: 2024-01-15
**Version**: 1.0
