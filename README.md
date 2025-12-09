# Ethical Input Analytics Tool

A privacy-first, consent-based input monitoring application designed for typing behavior analytics, accessibility research, and usability studies. This tool explicitly avoids the deceptive practices of traditional keyloggers.

## Key Features

### ✅ Transparency & Consent
- **Always visible**: Tray icon and status indicators show recording status
- **Clear consent dialog** on first run explaining data collection
- **Not hidden**: Visible in Task Manager/Activity Monitor with honest naming
- **User control**: Pause/resume and stop recording with global hotkeys

### 🔒 Privacy & Data Minimization
- **Metrics-only mode** (default): No text stored, only typing metrics
- **Anonymized-text mode**: Character classes instead of actual characters
- **Full-text mode**: Only with explicit extra confirmation
- **Intelligent filtering**:
  - Password field detection (OS APIs, HTML attributes)
  - Application-level allowlist/blocklist
  - Content filters (credit cards, tokens, emails)
  - Sensitive field masking

### 🔐 Security
- **Local storage only** by default (no remote uploads)
- **AES encryption** at rest with user-provided passphrase
- **Restrictive file permissions** (owner read/write only)
- **Configurable retention**: Auto-delete logs older than N days
- **Delete-all capability**: Permanently remove all log data

### 📊 Analysis & Insights
- Typing speed (WPM, key latency)
- Error rate and correction patterns
- Key usage distribution
- Per-application statistics
- Time-based analytics

### 📋 Auditable & Open Design
- **Clear module separation**: Capture → Filter → Store → UI
- **Well-documented code** with data flow clarity
- **Comprehensive unit tests** for filtering and blocking
- **Design-for-audit approach**: Easy to review and verify

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   User Interface (PyQt6)                │
│   ├─ Consent Dialog (First Run)                        │
│   ├─ Main Window (Status, Settings, Analytics)         │
│   ├─ System Tray Icon (Status Indicator)              │
│   └─ Settings/Configuration Panel                      │
└─────────────────────────────────────────────────────────┘
                          ▲
                          │
┌─────────────────────────────────────────────────────────┐
│              Configuration & State Management            │
│   ├─ App Allowlist/Blocklist                           │
│   ├─ Logging Mode (Metrics/Anonymized/Full)           │
│   ├─ Retention Settings                                │
│   ├─ Encryption Passphrase (Hashed)                   │
│   └─ User Preferences                                  │
└─────────────────────────────────────────────────────────┘
                          ▲
                          │
┌─────────────────────────────────────────────────────────┐
│              Input Capture Layer (pynput)               │
│   ├─ Global keyboard listener                          │
│   ├─ Active window detection                           │
│   ├─ Raw keystroke events                             │
│   └─ Timestamp & metadata collection                   │
└─────────────────────────────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────┐
│         Filtering & Anonymization Layer                 │
│   ├─ Application blocklist filter                      │
│   ├─ Password/sensitive field detector                 │
│   ├─ Content pattern filters (cards, tokens, etc)     │
│   ├─ Anonymization engine (metrics/text mode)          │
│   └─ Key classification (letter/digit/control)        │
└─────────────────────────────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────┐
│         Storage & Encryption Layer                      │
│   ├─ Log entry serialization                           │
│   ├─ AES-256 encryption/decryption                     │
│   ├─ Local SQLite database or JSON logs               │
│   ├─ Retention policy enforcement                      │
│   └─ File permission management                        │
└─────────────────────────────────────────────────────────┘
```

## Installation

### Prerequisites
- Python 3.9+
- Windows, macOS, or Linux

### Setup

```bash
# Clone repository
git clone https://github.com/yourusername/ethical-input-analytics.git
cd ethical-input-analytics

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python src/main.py
```

## Usage

### First Run
1. Application launches with **Consent Dialog** explaining:
   - What data is collected
   - Storage location and encryption
   - How to control and delete logs
   - Ethical use guidelines

2. User accepts consent → Configuration wizard guides through:
   - Logging mode selection
   - Application allowlist/blocklist setup
   - Encryption passphrase selection
   - Retention policy configuration

### Operating the Tool

**Modes:**
- **Metrics-Only** (default): Timestamps, key types (LETTER/DIGIT/SYMBOL/CONTROL), app name
- **Anonymized-Text**: Character classes, no actual text, still analyzable
- **Full-Text**: Complete keystroke logging (requires extra confirmation)

**Controls:**
- **Tray Icon**: Click to access menu, shows "Recording ◉" or "Paused ⊘"
- **Global Hotkey** (Ctrl+Shift+K): Toggle pause/resume
- **Settings Panel**: Configure apps, retention, encryption, modes
- **Analytics View**: See typing speed, error rates, key distribution

### Data Management

**Viewing Logs:**
```python
# Require passphrase entry to decrypt and view
analytics_engine.decrypt_and_view_logs(passphrase)
```

**Exporting Data:**
```python
# Export with optional filtering
analytics_engine.export_logs(
    format='csv',  # or 'json'
    date_range=('2024-01-01', '2024-01-31'),
    passphrase=user_passphrase
)
```

**Deleting Logs:**
- UI button "Delete All Logs" → requires passphrase confirmation
- Automatic deletion per retention policy
- Secure deletion (overwrite before deletion)

## Data Collection Modes

### 1. Metrics-Only (Default)
```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "application": "vscode",
  "key_type": "LETTER",
  "duration_ms": 125,
  "typing_speed_wpm": 65,
  "error_rate": 0.02
}
```
**Privacy**: ✅ No text stored | ✅ Minimalist data | ✅ Analyzable

### 2. Anonymized-Text (Opt-in)
```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "application": "vscode",
  "character_class": "LETTER",
  "anonymized_char": "L",  // Generic representation
  "duration_ms": 125
}
```
**Privacy**: ✅ No actual characters | ✅ Pattern analysis possible | ✅ Reduced identifiability

### 3. Full-Text (Explicit Consent Required)
```json
{
  "timestamp": "2024-01-15T10:30:45.123Z",
  "application": "vscode",
  "character": "a",
  "duration_ms": 125,
  "context_window": "typed h[a]llo"
}
```
**Privacy**: ⚠️ Sensitive mode | ✅ Requires extra confirmation | ✅ Encrypted storage

## Content Filtering & Detection

### Automatic Filters
- **Password Fields**: Detected via:
  - HTML input type="password"
  - OS accessibility APIs (screen reader hints)
  - Common field name patterns (password, passwd, pwd, pin)
  
- **Sensitive Content**:
  - Credit card patterns: `\d{13,19}`
  - Social security numbers: `\d{3}-\d{2}-\d{4}`
  - Email addresses: `[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}`
  - API tokens/secrets: Common patterns

- **Application Blocklist** (default):
  - Browsers (Chrome, Firefox, Safari, Edge, etc.)
  - Password managers (1Password, LastPass, KeePass)
  - Banking applications
  - Healthcare systems
  - User-configurable additions

## Security & Encryption

### Encryption Details
- **Algorithm**: AES-256 in CBC mode
- **Key Derivation**: PBKDF2 with SHA-256 (100k iterations)
- **Storage**: Encrypted JSON or SQLite database
- **File Permissions**: 0600 (owner read/write only)

### Example Encryption Flow
```python
from src.storage.encryption import CryptoManager

crypto = CryptoManager()

# Encrypt logs
encrypted_data = crypto.encrypt_logs(
    log_entries=logs,
    passphrase="user_passphrase"
)

# Later: Decrypt with passphrase
decrypted_logs = crypto.decrypt_logs(
    encrypted_data=encrypted_data,
    passphrase="user_passphrase"
)
```

## Ethical & Legal Use

### What This Tool IS
- ✅ Typing behavior analytics for research
- ✅ Accessibility aid for learning typing patterns
- ✅ Usability study and UX research tool
- ✅ Personal productivity analysis

### What This Tool IS NOT
- ❌ Covert surveillance software
- ❌ Spyware or malware
- ❌ Intended for monitoring others without consent
- ❌ Replacement for organizational monitoring (use IT policies instead)

### Legal Compliance
- **Always disclose**: Inform all users that analytics is running
- **Obtain explicit consent**: Get signed consent before use
- **Respect jurisdiction**: Comply with local privacy laws (GDPR, CCPA, etc.)
- **No unauthorized use**: Only use on devices you own or have explicit permission
- **Potential liability**: Misuse may violate privacy laws and criminal statutes

### Best Practices
1. Use only with explicit, informed consent
2. Regularly review what data is collected
3. Delete logs after analysis is complete
4. Use allowlists/blocklists conservatively
5. Document the purpose and scope of monitoring
6. Never monitor without disclosure

## Architecture & Design

### Module Structure

#### `src/core/`
- **input_listener.py**: Global keyboard capture using pynput
- **window_detector.py**: Active application detection (platform-specific)
- **event_processor.py**: Timestamp, metadata, and event enrichment

#### `src/filtering/`
- **app_filter.py**: Allowlist/blocklist enforcement
- **sensitive_detector.py**: Password field and sensitive content detection
- **content_filter.py**: Regex-based content filtering (cards, tokens, emails)
- **anonymizer.py**: Character/text anonymization logic

#### `src/storage/`
- **encryption.py**: AES encryption/decryption with key derivation
- **database.py**: SQLite or JSON-based log storage
- **log_entry.py**: Data models for different logging modes
- **retention.py**: Cleanup and retention policy enforcement

#### `src/ui/`
- **consent_dialog.py**: First-run consent and legal disclosure
- **main_window.py**: Central UI with status and controls
- **tray_icon.py**: System tray integration with menu
- **settings_panel.py**: Configuration UI for modes, apps, encryption
- **analytics_view.py**: Charts and statistics visualization

#### `src/`
- **config.py**: Configuration management and defaults
- **main.py**: Application entry point
- **constants.py**: Global constants and enums

### Data Models

#### LogEntry (Base)
```python
class LogEntry:
    timestamp: datetime
    application: str
    key_type: str  # LETTER, DIGIT, SYMBOL, CONTROL
    duration_ms: float
```

#### MetricsLogEntry (Metrics-Only Mode)
```python
class MetricsLogEntry(LogEntry):
    typing_speed_wpm: float
    error_rate: float
    # No actual character data
```

#### AnonymizedLogEntry (Anonymized Mode)
```python
class AnonymizedLogEntry(LogEntry):
    anonymized_char: str  # Generic representation
    # No actual character
```

#### FullTextLogEntry (Full-Text Mode)
```python
class FullTextLogEntry(LogEntry):
    character: str  # Actual keystroke
    context_window: str  # Recent text for analysis
    # ENCRYPTED in storage
```

## Testing

### Unit Tests
```bash
# Run all tests
pytest tests/

# Run specific test module
pytest tests/test_filtering.py

# Run with coverage
pytest --cov=src tests/
```

### Key Tests
- **test_filtering.py**: Password field detection, blocklist enforcement
- **test_anonymizer.py**: Character anonymization logic
- **test_encryption.py**: AES encryption/decryption, key derivation
- **test_config.py**: Configuration loading and validation

### Example Test
```python
def test_password_field_not_logged():
    """Ensure password fields are never logged."""
    detector = SensitiveFieldDetector()
    html = '<input type="password" name="pass">'
    
    assert detector.is_password_field(html) == True
    # Ensure keystroke in this field is filtered
```

## Performance Considerations

- **Minimal overhead**: Input listener runs in background thread
- **Buffered writes**: Logs batched before encryption/storage
- **Configurable sampling**: Option to sample keystrokes (e.g., 1 in 10)
- **Lazy encryption**: Encrypt logs on disk write, not per keystroke

## Platform Support

| Feature | Windows | macOS | Linux |
|---------|---------|-------|-------|
| Input capture | ✅ | ✅ | ✅ |
| Window detection | ✅ | ✅ | ✅ |
| Tray icon | ✅ | ✅ | ✅ (GNOME) |
| Encryption | ✅ | ✅ | ✅ |
| Consent dialog | ✅ | ✅ | ✅ |

## Contributing

This project is designed for transparency and auditability. We welcome:
- Security audits and reviews
- Performance optimizations
- Platform-specific improvements
- Documentation enhancements
- Test coverage expansion

Please review [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](docs/SECURITY.md).

## License

MIT License - See [LICENSE](LICENSE) for details.

This tool is provided as-is for educational and research purposes. Users are responsible for ensuring compliant and ethical use.

## Support & Resources

- 📖 [Architecture Documentation](docs/ARCHITECTURE.md)
- 🔒 [Security & Privacy Guide](docs/SECURITY.md)
- ⚖️ [Ethical Use Guidelines](docs/ETHICAL_GUIDELINES.md)
- 🧪 [Testing & Validation](docs/TESTING.md)

## Disclaimer

**Ethical Use Notice**: This tool must be used with explicit consent of all parties whose keystrokes may be monitored. Unauthorized surveillance is illegal in most jurisdictions. Respect privacy laws (GDPR, CCPA, etc.) and obtain proper consent before deployment.

---

Built with transparency, security, and privacy in mind. 🔐
