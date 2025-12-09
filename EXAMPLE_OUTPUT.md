# Example Output - Ethical Input Analytics Tool

## Current Status

**✓ Application is RUNNING**
- Input listener: Active
- Window detector: Monitoring
- Mode: `anonymized` (character classes only, no actual text)

---

## Console Output (When Starting)

```
2025-12-09 11:31:26,183 - __main__ - INFO - Consent already given, proceeding...
2025-12-09 11:31:26,184 - __main__ - INFO - Initializing input listener...
2025-12-09 11:31:26,187 - src.core.window_detector - INFO - Windows window detection initialized
2025-12-09 11:31:26,194 - src.core.input_listener - INFO - InputListener started successfully
2025-12-09 11:31:26,194 - __main__ - INFO - Input listener started
2025-12-09 11:31:26,924 - __main__ - INFO - Application started successfully
```

---

## Log File Location

**Path**: `C:\Users\bhara\.config\ethical-input-analytics\logs\`

**File naming**:
- Anonymized mode: `logs_20251209.jsonl`
- Full-text mode: `logs_encrypted_20251209.jsonl`

---

## Example Log Output (Anonymized Mode)

When you type "hello world" in Notepad, the logs look like this:

```json
{"timestamp": "2025-12-09T11:32:15.123456", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", "duration_ms": 120.5, "mode": "anonymized"}
{"timestamp": "2025-12-09T11:32:15.245678", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", "duration_ms": 122.1, "mode": "anonymized"}
{"timestamp": "2025-12-09T11:32:15.367890", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", "duration_ms": 122.2, "mode": "anonymized"}
{"timestamp": "2025-12-09T11:32:15.490123", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", "duration_ms": 122.2, "mode": "anonymized"}
{"timestamp": "2025-12-09T11:32:15.612345", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", "duration_ms": 122.2, "mode": "anonymized"}
{"timestamp": "2025-12-09T11:32:15.734567", "application": "notepad", "character_class": "SPACE", "anonymized_char": " ", "duration_ms": 122.2, "mode": "anonymized"}
{"timestamp": "2025-12-09T11:32:15.856789", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", "duration_ms": 122.2, "mode": "anonymized"}
{"timestamp": "2025-12-09T11:32:15.978901", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", "duration_ms": 122.1, "mode": "anonymized"}
{"timestamp": "2025-12-09T11:32:16.101234", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", "duration_ms": 122.3, "mode": "anonymized"}
{"timestamp": "2025-12-09T11:32:16.223456", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", "duration_ms": 122.2, "mode": "anonymized"}
{"timestamp": "2025-12-09T11:32:16.345678", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", "duration_ms": 122.2, "mode": "anonymized"}
```

**Note**: You see patterns (L=letter, 9=digit, S=symbol) but NOT the actual text "hello world"

---

## Example Log Output (Metrics-Only Mode)

Even more private - only timestamps and key types:

```json
{"timestamp": "2025-12-09T11:32:15.123456", "application": "notepad", "key_type": "LETTER", "duration_ms": 120.5, "mode": "metrics_only"}
{"timestamp": "2025-12-09T11:32:15.245678", "application": "notepad", "key_type": "LETTER", "duration_ms": 122.1, "mode": "metrics_only"}
{"timestamp": "2025-12-09T11:32:15.367890", "application": "notepad", "key_type": "SPACE", "duration_ms": 122.2, "mode": "metrics_only"}
```

**Note**: No character information at all - pure metrics for typing speed analysis

---

## Example Log Output (Full-Text Mode with Encryption)

Actual keystrokes, but encrypted:

```json
{"timestamp": "2025-12-09T11:32:15.123456", "application": "notepad", "key": "h", "key_type": "LETTER", "duration_ms": 120.5, "encrypted": true, "ciphertext": "aGF0dGVycnku...base64...", "mode": "full_text"}
```

**Note**: Requires passphrase to decrypt. Without passphrase, data is unreadable.

---

## What Gets Logged vs. Blocked

### ✅ LOGGED (Allowed Apps)
- Notepad
- VSCode
- PowerShell
- Command Prompt
- Word processors (unless blocked)
- Text editors
- IDEs

### ❌ BLOCKED (No Logging)
- Chrome
- Firefox
- Edge
- Safari
- 1Password
- LastPass
- KeePass
- Outlook
- Thunderbird
- Banking apps

---

## How to View Output

### 1. View Latest Logs
```powershell
Get-Content "$env:USERPROFILE\.config\ethical-input-analytics\logs\*.log" -Tail 20
```

### 2. Watch Logs in Real-Time
```powershell
Get-Content "$env:USERPROFILE\.config\ethical-input-analytics\logs\logs_*.jsonl" -Wait
```

### 3. Count Log Entries
```powershell
(Get-Content "$env:USERPROFILE\.config\ethical-input-analytics\logs\logs_*.jsonl").Count
```

### 4. View Today's Logs
```powershell
$today = Get-Date -Format "yyyyMMdd"
Get-Content "$env:USERPROFILE\.config\ethical-input-analytics\logs\logs_$today.jsonl"
```

### 5. Parse JSON Logs
```powershell
Get-Content "$env:USERPROFILE\.config\ethical-input-analytics\logs\logs_*.jsonl" | 
    ForEach-Object { ConvertFrom-Json $_ } | 
    Select-Object timestamp, application, anonymized_char | 
    Format-Table
```

---

## GUI Output

The main window shows:

```
╔════════════════════════════════════════╗
║   Ethical Input Analytics Tool         ║
╠════════════════════════════════════════╣
║                                        ║
║  Status: ● Running                     ║
║  Mode: anonymized                      ║
║  Filter: blacklist                     ║
║                                        ║
║  [Pause]  [Settings]  [View Logs]     ║
║                      [Quit]            ║
║                                        ║
╚════════════════════════════════════════╝
```

**Controls**:
- **Pause**: Stops logging temporarily
- **Settings**: Configure mode, blocklist, retention
- **View Logs**: Opens log directory
- **Quit**: Stops app and closes

**Hotkey**: Press `Ctrl+Shift+K` to pause/resume

---

## Testing the Output

### Quick Test:
1. **Open Notepad**: `notepad.exe`
2. **Type something**: "test 123"
3. **Check logs**:
   ```powershell
   Get-Content "$env:USERPROFILE\.config\ethical-input-analytics\logs\logs_*.jsonl" -Tail 10
   ```

### Expected Result:
You should see JSON entries like:
```json
{"timestamp": "2025-12-09T...", "application": "notepad", "character_class": "LETTER", "anonymized_char": "L", ...}
```

---

## Performance Metrics

From the logs, you can analyze:
- **Typing speed**: Average duration_ms between keystrokes
- **Active applications**: Which apps you use most
- **Typing patterns**: When you type most frequently
- **Key distribution**: Letter vs digit vs symbol usage

---

## Privacy Protection

✅ **What's Protected**:
- Passwords (blocked in detected password fields)
- Browser activity (browsers are blocked)
- Credit cards (pattern detected and masked)
- SSNs (pattern detected and masked)
- Emails (can be filtered)

✅ **Default Mode**:
- `anonymized`: You see "LLLLL 999" not "hello 123"
- Only character classes, not actual text

✅ **Full Control**:
- Change modes anytime
- Pause logging instantly (Ctrl+Shift+K)
- Delete all logs with one click
- Add apps to blocklist

---

## Summary

**Current Status**: App is running successfully
**Output Location**: `C:\Users\bhara\.config\ethical-input-analytics\logs\`
**Current Mode**: `anonymized` (safe, no plaintext)
**To See Output**: Type in Notepad, then check the logs directory

**No logs yet?** That's because you haven't typed in an allowed application. Blocked apps (browsers, password managers) produce NO logs by design.
