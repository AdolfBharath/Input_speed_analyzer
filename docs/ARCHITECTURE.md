# Ethical Input Analytics Tool - Architecture Documentation

## 1. System Overview

The Ethical Input Analytics Tool is a privacy-first application designed to collect typing behavior metrics with multiple safety layers to prevent unauthorized data collection and ensure user consent.

### Core Design Principles
1. **Transparency**: User always knows when logging is active
2. **User Control**: Easy pause/resume and full deletion
3. **Data Minimization**: Only collect necessary data by default
4. **Security**: Encrypted storage with user-controlled keys
5. **Auditability**: Clear code structure for security review

---

## 2. Architecture Layers

### Layer 1: Input Capture
**Components**: `InputListener`, `WindowDetector`, `EventProcessor`

**Responsibilities**:
- Capture global keyboard events (using pynput library)
- Detect active application/window
- Enrich events with metadata (timestamp, application, key type)
- Handle platform-specific differences (Windows, macOS, Linux)

**Data Flow**:
```
Physical Keystroke
    ↓
pynput.Listener (raw event)
    ↓
InputListener.on_key_event() (Python object)
    ↓
WindowDetector.get_active_window() (app context)
    ↓
EventProcessor.enrich_event() (complete metadata)
    ↓
KeystrokeEvent object → Pass to Filtering Layer
```

**Key Classes**:
- `InputListener`: Global keyboard listener wrapper
- `KeystrokeEvent`: Raw event with platform data
- `WindowDetector`: Platform-specific window detection (Win32, Cocoa, X11)
- `EventProcessor`: Adds timing, categorization, metadata

---

### Layer 2: Filtering & Anonymization
**Components**: `AppFilter`, `SensitiveFieldDetector`, `ContentFilter`, `Anonymizer`

**Responsibilities**:
- Enforce application allowlist/blocklist
- Detect and skip password/sensitive fields
- Apply content filters (credit cards, tokens, emails)
- Anonymize text based on logging mode
- Transform keystroke into appropriate data model

**Decision Tree**:
```
KeystrokeEvent
    ↓
├─ Is application in blocklist?
│  └─ YES → Drop event, return FILTERED_OUT
│
├─ Is this a password/sensitive field?
│  └─ YES → 
│     ├─ If metrics-only mode → Record key type only
│     └─ If full-text mode → Record as "****"
│
├─ Content filter check (credit card, SSN, token)
│  └─ YES → Drop or mask based on mode
│
└─ Apply anonymization
   ├─ Metrics-only: Only timestamp, app, key type
   ├─ Anonymized: Character class, no actual text
   └─ Full-text: Actual character (encrypted later)
        ↓
    Filtered/Anonymized Event → Storage Layer
```

**Key Classes**:
- `AppFilter`: Enforce allowlist/blocklist
  ```python
  def should_log_app(app_name: str) -> bool:
      if config.mode == "whitelist":
          return app_name in config.allowlist
      else:
          return app_name not in config.blocklist
  ```

- `SensitiveFieldDetector`: Password/PII detection
  ```python
  def is_sensitive_field(window_html: str) -> bool:
      # Check HTML input type="password"
      # Check for common patterns (password, pin, ssn)
      # Check accessibility APIs for sensitive hints
  ```

- `ContentFilter`: Pattern-based filtering
  ```python
  PATTERNS = {
      "credit_card": r"\d{13,19}",
      "ssn": r"\d{3}-\d{2}-\d{4}",
      "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
      "api_token": r"(token|api[_-]?key|secret)[:\s=][a-zA-Z0-9_\-]+",
  }
  ```

- `Anonymizer`: Mode-based anonymization
  ```python
  class Anonymizer:
      def anonymize_metrics_only(event: KeystrokeEvent) -> MetricsLogEntry:
          # No character data
          return MetricsLogEntry(timestamp, app, key_type, duration)
      
      def anonymize_text(event: KeystrokeEvent) -> AnonymizedLogEntry:
          # Character class only
          return AnonymizedLogEntry(timestamp, app, get_char_class(), duration)
      
      def anonymize_full(event: KeystrokeEvent) -> FullTextLogEntry:
          # Full text (will be encrypted)
          return FullTextLogEntry(timestamp, app, event.char, duration)
  ```

---

### Layer 3: Storage & Encryption
**Components**: `CryptoManager`, `LogStore`, `RetentionPolicy`

**Responsibilities**:
- Serialize log entries to storable format
- Encrypt sensitive data (full-text mode)
- Write logs to secure storage
- Enforce retention policies
- Provide decryption interface with passphrase

**Data Models**:

```python
# Metrics-Only Mode - No encryption needed
class MetricsLogEntry(BaseModel):
    timestamp: datetime
    application: str
    key_type: Literal["LETTER", "DIGIT", "SYMBOL", "CONTROL"]
    duration_ms: float
    typing_speed_wpm: float = 0.0
    error_rate: float = 0.0

# Anonymized Mode - No encryption needed
class AnonymizedLogEntry(BaseModel):
    timestamp: datetime
    application: str
    character_class: Literal["LETTER", "DIGIT", "SYMBOL"]
    anonymized_char: str  # 'L' for letter, '9' for digit, etc.
    duration_ms: float

# Full-Text Mode - ENCRYPTED
class FullTextLogEntry(BaseModel):
    timestamp: datetime
    application: str
    character: str  # Will be encrypted
    duration_ms: float
    context_window: str  # Recent 20 chars for analysis (encrypted)
```

**Encryption Process**:

```
FullTextLogEntry object
    ↓
Serialize to JSON
    ↓
Derive encryption key from passphrase:
├─ passphrase (user-provided)
├─ salt (random 16 bytes)
└─ PBKDF2(passphrase, salt, iterations=100000, hash_func=SHA256)
    ↓
AES-256-CBC encrypt using derived key
    ↓
Prepend salt + IV to ciphertext
    ↓
Store as Base64-encoded blob
    ↓
Write to database with permissions 0600 (owner only)
```

**Key Classes**:

- `CryptoManager`: Encryption/decryption interface
  ```python
  class CryptoManager:
      def encrypt_logs(logs: List[LogEntry], passphrase: str) -> bytes:
          salt = os.urandom(16)
          key = PBKDF2(passphrase, salt, iterations=100000)
          iv = os.urandom(16)
          cipher = AES.new(key, AES.MODE_CBC, iv)
          ciphertext = cipher.encrypt(pad(json_data))
          return Base64(salt + iv + ciphertext)
      
      def decrypt_logs(encrypted: bytes, passphrase: str) -> List[LogEntry]:
          encrypted = Base64.decode(encrypted)
          salt, iv, ciphertext = split(encrypted)
          key = PBKDF2(passphrase, salt, iterations=100000)
          cipher = AES.new(key, AES.MODE_CBC, iv)
          plaintext = unpad(cipher.decrypt(ciphertext))
          return parse_json(plaintext)
  ```

- `LogStore`: Database abstraction
  ```python
  class LogStore:
      def write_log(entry: LogEntry, encrypted: Optional[bytes] = None):
          # SQLite or JSON file backend
          # Atomic writes, file locking
          # Set permissions to 0600
      
      def read_logs(passphrase: Optional[str] = None) -> List[LogEntry]:
          # Decrypt if needed before returning
      
      def delete_logs():
          # Secure overwrite before deletion
  ```

- `RetentionPolicy`: Automatic cleanup
  ```python
  class RetentionPolicy:
      def __init__(retention_days: int = 30):
          self.retention_days = retention_days
      
      def cleanup_expired():
          # Remove logs older than retention_days
          # Called on startup and periodically
  ```

---

### Layer 4: Configuration Management
**Components**: `ConfigManager`, `AppConfig`

**Responsibilities**:
- Store and load user settings
- Manage allowlist/blocklist
- Handle encryption passphrase (hashed, not stored)
- Store logging mode preference
- Track consent and first-run state

**Configuration Structure**:

```python
class AppConfig:
    # Logging mode
    logging_mode: Literal["metrics_only", "anonymized", "full_text"]
    
    # Application filtering
    filter_mode: Literal["whitelist", "blacklist"]
    allowed_apps: List[str]
    blocked_apps: List[str]
    
    # Encryption
    encryption_enabled: bool
    passphrase_hash: str  # NEVER store actual passphrase
    
    # Retention
    retention_days: int
    auto_cleanup: bool
    
    # Consent & Legal
    consent_given: bool
    consent_timestamp: datetime
    
    # UI Preferences
    show_tray_icon: bool
    global_hotkey: str
    pause_on_lock: bool
    
    # Advanced
    buffer_size: int
    flush_interval_ms: int
    sampling_rate: float  # 1.0 = all, 0.1 = 10%
```

**Storage**:
```
~/.config/ethical-input-analytics/
├── config.json (user settings, JSON)
├── logs/
│   ├── metrics_YYYYMMDD.json (encrypted if full-text)
│   └── ...
└── .metadata (salt, version info)
```

---

### Layer 5: User Interface
**Components**: `ConsentDialog`, `MainWindow`, `TrayIcon`, `SettingsPanel`, `AnalyticsView`

**Responsibilities**:
- Show clear consent and data collection explanation
- Provide visible status indicators
- Allow pause/resume and shutdown
- Configure filtering and encryption
- Display analytics and typing metrics

**First-Run Flow**:
```
Application Start
    ↓
Check consent_given flag
    ├─ NO: Show ConsentDialog
    │   ├─ Legal notice
    │   ├─ Data collection explanation
    │   ├─ Storage and encryption info
    │   ├─ Controls for pause/delete
    │   └─ "I Understand & Accept" button
    │
    ├─ User reviews and accepts
    │   ↓
    │   Show ConfigurationWizard
    │   ├─ Select logging mode
    │   ├─ Configure allowlist/blocklist
    │   ├─ Set encryption passphrase
    │   ├─ Set retention period
    │   └─ "Start Monitoring" button
    │       ↓
    │       Save config with consent_given=True
    │       Start InputListener in background
    │       Show MainWindow + TrayIcon
    │
    └─ YES: Load config and start immediately
```

**Main UI Components**:

- **ConsentDialog**:
  ```
  ╔═══════════════════════════════════════════════════╗
  ║ Ethical Input Analytics - Consent Required        ║
  ╠═══════════════════════════════════════════════════╣
  ║                                                   ║
  ║ This application monitors your keyboard input    ║
  ║ to collect typing behavior analytics.            ║
  ║                                                   ║
  ║ ✓ Data is stored locally and encrypted           ║
  ║ ✓ You can pause or delete logs at any time       ║
  ║ ✓ Password fields are automatically filtered     ║
  ║ ✓ Your consent can be withdrawn                  ║
  ║                                                   ║
  ║ [Learn More] [Settings] [I Understand & Accept] ║
  ╚═══════════════════════════════════════════════════╝
  ```

- **TrayIcon Status**:
  ```
  ◉ Recording Analytics    (click for menu)
  ⊘ Paused                 (click to resume)
  
  Menu:
  ├─ Status: Recording ◉
  ├─ ─────────────────
  ├─ Pause/Resume (Ctrl+Shift+K)
  ├─ Settings
  ├─ View Logs
  ├─ Delete All Logs...
  └─ Exit
  ```

- **SettingsPanel**:
  ```
  Logging Mode:
    ○ Metrics Only (default)
    ○ Anonymized Text
    ○ Full Text (requires extra confirmation)
  
  Application Filtering:
    ○ Log from All Apps
    ○ Log Only: [browser, vscode, ...] (allowlist)
    ○ Log Except: [chrome, 1password, ...] (blocklist)
  
  Encryption:
    ☑ Enable Encryption
    Passphrase: [••••••••] [Change...]
  
  Data Retention:
    Delete logs older than [30] days
    ☑ Auto-cleanup enabled
    [Delete All Logs Now...]
  ```

- **AnalyticsView**:
  ```
  Typing Speed: 65 WPM
  Error Rate: 2.3%
  
  Key Distribution (pie chart)
  
  Per-Application Stats (table)
  
  Time-Based Trends (line chart)
  ```

---

## 3. Data Flow Example

### Scenario: User types "Hello" in VS Code

```
1. Physical keystroke 'H' detected by OS
   ↓
2. pynput.Listener.on_key_event() called
   - event.key = <Key.h>
   - timestamp = 10:30:45.123
   ↓
3. InputListener.on_key_event()
   - Create KeystrokeEvent(key='h', timestamp, ...)
   ↓
4. WindowDetector.get_active_window()
   - active_app = "vscode"
   - window_title = "main.py"
   ↓
5. EventProcessor.enrich_event()
   - event.application = "vscode"
   - event.key_type = "LETTER"
   - event.duration_ms = 125 (time since last key)
   ↓
6. Filtering Pipeline: AppFilter
   - Is "vscode" in blocklist? NO → Continue
   ↓
7. Filtering Pipeline: SensitiveFieldDetector
   - Is this a password field? NO → Continue
   ↓
8. Filtering Pipeline: ContentFilter
   - Does "h" match credit card pattern? NO → Continue
   ↓
9. Anonymization based on mode:
   
   A) Metrics-Only Mode:
      MetricsLogEntry(
        timestamp=10:30:45.123,
        application="vscode",
        key_type="LETTER",
        duration_ms=125,
        typing_speed_wpm=65,
        error_rate=0.0
      )
      → Write to unencrypted JSON
   
   B) Anonymized Mode:
      AnonymizedLogEntry(
        timestamp=10:30:45.123,
        application="vscode",
        character_class="LETTER",
        anonymized_char="L",
        duration_ms=125
      )
      → Write to unencrypted JSON
   
   C) Full-Text Mode:
      FullTextLogEntry(
        timestamp=10:30:45.123,
        application="vscode",
        character="h",
        duration_ms=125,
        context_window="hell[h]o"
      )
      → Serialize to JSON
      → AES-256 encrypt with user passphrase
      → Write encrypted blob to database
   ↓
10. LogStore.write_log()
    - Append to logs/metrics_20240115.json
    - Set file permissions to 0600
    ↓
11. Batched encryption (if full-text):
    - Every 100 entries or 5 minutes
    - Encrypt batch with passphrase
    - Store encrypted
    - Clear in-memory buffer
```

---

## 4. Security Considerations

### Threat Model

**Threat**: Attacker gains local file access
- Metrics-only logs: Plain JSON (no sensitive data anyway)
- Full-text logs: AES-256 encrypted, requires passphrase
- Encryption key: Derived from passphrase via PBKDF2

**Threat**: Passphrase guessing
- PBKDF2 with 100k iterations slows brute force
- Recommend strong passphrase (16+ chars, mixed case/numbers)
- UI warns about weak passphrases

**Threat**: Memory dumps (malware)
- In-memory logs cleared after flush
- Passphrase not stored (only hash for verification)
- Consider memory locking (mlock) for sensitive data

**Threat**: Keystroke interception
- pynput runs in same process (no isolation)
- For higher security, consider separate privileged process
- Current design accepts this trade-off for simplicity

### Mitigations

1. **File Permissions**: Logs stored with mode 0600 (owner only)
2. **Encryption**: AES-256-CBC with PBKDF2 key derivation
3. **In-Memory Security**: Clear buffers after flush, avoid logging passwords
4. **Audit Trail**: Track all mode changes, filters, and exports
5. **Secure Deletion**: Overwrite files before deletion (optional)

---

## 5. Module Reference

### `src/core/input_listener.py`
```python
class InputListener:
    def __init__(self):
        self.listener = pynput.listener.Listener(on_press=..., on_release=...)
    
    def start(self):
        self.listener.start()
    
    def stop(self):
        self.listener.stop()
```

### `src/core/window_detector.py`
```python
class WindowDetector:
    @staticmethod
    def get_active_window() -> str:
        # Windows: Win32 API GetForegroundWindow()
        # macOS: Cocoa API NSWorkspace
        # Linux: X11 query or similar
```

### `src/core/event_processor.py`
```python
class EventProcessor:
    def enrich_event(event: KeystrokeEvent) -> EnrichedKeystrokeEvent:
        event.application = WindowDetector.get_active_window()
        event.timestamp = datetime.now()
        event.key_type = classify_key(event.key)
        return event
```

### `src/filtering/app_filter.py`
```python
class AppFilter:
    def __init__(self, config: AppConfig):
        self.config = config
    
    def should_log(self, app_name: str) -> bool:
        if self.config.filter_mode == "whitelist":
            return app_name in self.config.allowed_apps
        else:
            return app_name not in self.config.blocked_apps
```

### `src/storage/encryption.py`
```python
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

class CryptoManager:
    @staticmethod
    def derive_key(passphrase: str, salt: bytes) -> bytes:
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        return kdf.derive(passphrase.encode())
    
    @staticmethod
    def encrypt(data: str, passphrase: str) -> str:
        salt = os.urandom(16)
        key = CryptoManager.derive_key(passphrase, salt)
        iv = os.urandom(16)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
        encryptor = cipher.encryptor()
        padded_data = pad(data.encode(), 16)
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        encrypted_blob = salt + iv + ciphertext
        return base64.b64encode(encrypted_blob).decode()
    
    @staticmethod
    def decrypt(encrypted_str: str, passphrase: str) -> str:
        encrypted_blob = base64.b64decode(encrypted_str.encode())
        salt = encrypted_blob[:16]
        iv = encrypted_blob[16:32]
        ciphertext = encrypted_blob[32:]
        key = CryptoManager.derive_key(passphrase, salt)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
        decryptor = cipher.decryptor()
        padded_data = decryptor.update(ciphertext) + decryptor.finalize()
        return unpad(padded_data, 16).decode()
```

---

## 6. Testing Strategy

### Unit Tests
- `test_app_filter.py`: Allowlist/blocklist enforcement
- `test_sensitive_detector.py`: Password field detection
- `test_content_filter.py`: Pattern matching (credit cards, SSNs, emails)
- `test_anonymizer.py`: Anonymization logic
- `test_encryption.py`: Encryption/decryption, key derivation
- `test_config.py`: Config loading, validation, persistence

### Integration Tests
- Full pipeline from keystroke → storage
- Mode switching (metrics → anonymized → full-text)
- Passphrase changes and log reencryption
- Retention policy enforcement

### Security Tests
- Ensure password fields never produce log entries
- Ensure blocked apps produce no logs
- Ensure encrypted logs are unreadable without passphrase
- Ensure file permissions are correct (0600)

---

## 7. Performance & Scalability

### Performance Targets
- Input capture: <1ms latency
- Filtering: <0.5ms per keystroke
- Storage write: Batched (100 keystrokes or 5s)
- Memory: <50MB for active logging

### Optimization Strategies
- Background thread for I/O
- Buffered writes (batch 100 keystrokes)
- Optional sampling (log 1 in 10 keystrokes)
- Async encryption (non-blocking)

### Scaling Considerations
- Current design: Single user, local storage
- Multi-user: Would require per-user encryption keys and secure credential store
- Server-side analytics: Would require network security layer and consent framework

---

## 8. Platform-Specific Implementation

### Windows
```python
# Input: pynput works natively
# Window detection: Win32 GetForegroundWindow(), GetWindowTextA()
# Tray icon: Windows native API or PyQt6
```

### macOS
```python
# Input: pynput works natively (requires Accessibility permission)
# Window detection: Cocoa NSWorkspace API
# Tray icon: macOS native menu bar
```

### Linux
```python
# Input: pynput works natively (requires /dev/input access)
# Window detection: X11 or Wayland (varies by desktop)
# Tray icon: GTK/Qt integration (depends on DE)
```

---

## 9. Future Extensions

- **Export formats**: CSV, JSON, SQL database
- **Analytics**: Machine learning for anomaly detection
- **Accessibility features**: Adjustable key repeat, etc.
- **Team mode**: Shared allowlist/blocklist across organization
- **Cloud backup**: Optional encrypted backup (with explicit consent)
- **Mobile**: Similar tool for mobile input monitoring

---

## 10. References & Standards

- **Encryption**: NIST SP 800-132 (PBKDF2 guidelines)
- **Privacy**: ISO/IEC 27001 (Information Security Management)
- **Consent**: GDPR Article 7 (Conditions for consent)
- **Secure Deletion**: NIST SP 800-88 (Guidelines for Media Sanitization)

---

**Document Version**: 1.0
**Last Updated**: 2024-01-15
**Maintained By**: Ethical Input Analytics Team
