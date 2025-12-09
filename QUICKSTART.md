# Quick Start Guide

## Installation (5 minutes)

### 1. Prerequisites
- Python 3.9 or higher
- pip package manager

### 2. Setup Environment

```bash
# Clone or download the project
cd ethical-input-analytics

# Create virtual environment
python -m venv venv

# Activate (choose one based on your OS)
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python -m src.main
```

On first run:
1. **Consent Dialog** will appear - read and accept consent
2. **Configuration Wizard** will guide you through setup
3. **Main Window** will show recording status

## Using the Application

### Status Indicators
- **◉ Recording Analytics** (green): Logging is active
- **⊘ Logging Paused** (orange): Logging is paused

### Controls
- **Pause/Resume**: Click button or press Ctrl+Shift+K
- **Stop Logging**: Click "Stop Logging" (exits application)
- **Delete All Logs**: Click button (requires confirmation)

### Settings
Switch to **Settings** tab to:
- Change logging mode (Metrics, Anonymized, Full-Text)
- View app filtering settings
- Check data retention configuration

### Analytics
Switch to **Analytics** tab to:
- View logging statistics
- Check log file count and size
- See date range of logs

## Logging Modes

### Metrics-Only (Default)
- ✅ No actual keystrokes stored
- ✅ Only timestamps and key types
- ✅ Best for privacy
- ✅ Use for: Typing speed analysis

### Anonymized-Text
- ✅ Character classes instead of text (L/D/S)
- ✅ No actual characters stored
- ✅ Good for: Pattern analysis
- Use for: Error rate, rhythm analysis

### Full-Text (Extra Confirmation Required)
- ⚠️ Actual keystrokes logged
- ✅ Encrypted with AES-256
- ⚠️ Requires strong passphrase
- Use for: Complete keystroke analysis with research

## Data Protection

### Automatic Filtering
- ✅ Password fields: Never logged
- ✅ Browsers (Chrome, Firefox, Safari, etc.): Blocked by default
- ✅ Password managers (1Password, LastPass, etc.): Blocked by default
- ✅ Credit card patterns: Filtered
- ✅ Email addresses: Filtered
- ✅ SSNs and phone numbers: Filtered

### Encryption
- Full-Text mode uses **AES-256** encryption
- Requires passphrase to decrypt logs
- File permissions: Owner-only (0600)

### Retention
- Default: Delete logs older than 30 days
- Configurable in settings
- Can manually delete all logs

## File Locations

### Configuration & Logs
```
Linux/macOS:
~/.config/ethical-input-analytics/
├── config.json
└── logs/
    ├── logs_20240115.jsonl
    └── logs_encrypted_20240115.jsonl

Windows:
%USERPROFILE%\.config\ethical-input-analytics\
├── config.json
└── logs\
    ├── logs_20240115.jsonl
    └── logs_encrypted_20240115.jsonl
```

## Running Tests

### All Tests
```bash
pytest tests/ -v
```

### With Coverage
```bash
pytest tests/ --cov=src --cov-report=html
```

### Specific Test Module
```bash
pytest tests/test_filtering.py -v
pytest tests/test_encryption.py -v
```

## Common Tasks

### Task: Change Logging Mode

1. Open **Settings** tab
2. Select new mode from dropdown
3. If Full-Text: Confirm extra confirmation dialog
4. Changes take effect immediately

### Task: Add App to Blocklist

1. Stop and restart application
2. Edit `config.json` in `~/.config/ethical-input-analytics/`
3. Add app name to `blocked_apps` list
4. Save and restart

### Task: View Logs

1. Logs are JSON files in `logs/` directory
2. Metrics-only and Anonymized modes: Plain text
3. Full-text mode: Encrypted (requires passphrase)
4. Use **Delete All Logs** button to remove

### Task: Change Retention Period

1. Settings tab → Check "Data Retention" section
2. Modify `retention_days` in config.json
3. Old logs auto-delete after new period
4. Or use **Delete All Logs** for immediate deletion

## Troubleshooting

### Issue: Application won't start

**Windows:**
- Run terminal as Administrator
- Make sure display scaling isn't too high

**macOS:**
- Grant accessibility permission:
  - System Preferences → Security & Privacy → Accessibility
  - Add terminal/IDE to allowed apps

**Linux:**
- May need `/dev/input` access for keyboard capture
- Run with: `sudo python -m src.main`

### Issue: Input not being captured

**All platforms:**
- Check if application is in blocklist
- Verify logging is not paused
- Check status indicator shows "◉ Recording"

### Issue: Tests not running

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest tests/ -v
```

### Issue: Logs not appearing

1. Check if app is blocked (default for browsers)
2. Check if password field (not logged in full-text)
3. Check log directory: `~/.config/ethical-input-analytics/logs/`
4. Check config.json for retention_days = 0 (disables logging)

## Documentation

- **README.md**: Feature overview and installation
- **docs/ARCHITECTURE.md**: How the tool works
- **docs/SECURITY.md**: Encryption and privacy
- **docs/ETHICAL_GUIDELINES.md**: Legal and ethical use
- **docs/TESTING.md**: Testing guide
- **IMPLEMENTATION_SUMMARY.md**: Complete technical details

## Support

For issues or questions:
1. Check documentation files
2. Review code comments
3. Run tests to verify functionality: `pytest tests/ -v`
4. Check GitHub issues if available

## Legal Notice

⚠️ **IMPORTANT:**

This tool must ONLY be used with explicit informed consent of all parties whose keystrokes may be monitored.

**Using this tool to monitor others without consent is ILLEGAL** and may violate:
- Computer Fraud and Abuse Act (CFAA)
- Wiretap Act
- GDPR (EU)
- CCPA (California)
- Similar laws in your jurisdiction

See **docs/ETHICAL_GUIDELINES.md** for complete legal information.

## Next Steps

1. ✅ Install and run: `python -m src.main`
2. ✅ Accept consent on first run
3. ✅ Configure logging mode and filters
4. ✅ Review analytics in main window
5. ✅ Run tests: `pytest tests/ -v`
6. ✅ Read documentation for advanced usage

---

**Quick Start Version**: 1.0
**Last Updated**: 2024-01-15
**Estimated Setup Time**: 5-10 minutes
