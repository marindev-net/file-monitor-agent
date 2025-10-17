
# File Monitor Agent

A Python script that monitors a directory for new files and sends email notifications when files starting with 'X' are detected.

## Features

- 📁 **Directory Monitoring**: Continuously monitors a specified directory for new files
- ⏱️ **Configurable Check Interval**: Check for new files at your preferred interval (default: 15 seconds)
- 📧 **Email Notifications**: Automatically sends emails when files starting with 'X' are detected
- 🗑️ **Auto-Cleanup**: Deletes files after processing
- 📝 **Activity Logging**: Logs all activities to file and console
- 🔄 **Duplicate Prevention**: Tracks processed files to avoid reprocessing
- ⚠️ **Error Handling**: Gracefully handles errors and edge cases

## Requirements

- Python 3.6 or higher
- Gmail account for sending emails
- Internet connection for sending emails

## Installation

1. Clone or download this directory to your local machine

2. Install Python 3 if not already installed:
   ```bash
   # On Ubuntu/Debian
   sudo apt update
   sudo apt install python3 python3-pip
   
   # On macOS
   brew install python3
   
   # On Windows
   # Download from https://www.python.org/downloads/
   ```

3. No additional Python packages are required (uses only standard library)

## Gmail Setup

To send emails via Gmail, you need to use an **App Password** (not your regular Gmail password):

### Step 1: Enable 2-Factor Authentication
1. Go to your Google Account: https://myaccount.google.com/
2. Navigate to **Security**
3. Enable **2-Step Verification** if not already enabled

### Step 2: Generate App Password
1. Go to **App passwords**: https://myaccount.google.com/apppasswords
2. Select **Mail** as the app and **Other** as the device
3. Enter "File Monitor Agent" as the custom name
4. Click **Generate**
5. Copy the 16-character password (you won't see it again)

### Step 3: Update Configuration
Use this app password in your `settings.json` file (see Configuration section below)

## Configuration

Edit the `settings.json` file to configure the monitor:

```json
{
  "monitor_directory": "/home/ubuntu/monitored_files",
  "recipient_email": "jc@b1it.com",
  "check_interval_seconds": 15,
  "sender_email": "your-gmail@gmail.com",
  "sender_password": "your-app-specific-password",
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 587,
  "log_file": "file_monitor.log",
  "processed_files_log": "processed_files.json"
}
```

### Configuration Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| `monitor_directory` | Path to the directory to monitor | Yes |
| `recipient_email` | Email address to send notifications to | Yes |
| `check_interval_seconds` | How often to check for new files (in seconds) | Yes |
| `sender_email` | Your Gmail address | Yes |
| `sender_password` | Your Gmail app-specific password | Yes |
| `smtp_server` | SMTP server address | No (default: smtp.gmail.com) |
| `smtp_port` | SMTP server port | No (default: 587) |
| `log_file` | Path to log file | No (default: file_monitor.log) |
| `processed_files_log` | Path to processed files tracking file | No (default: processed_files.json) |

## Usage

### Basic Usage

1. Make sure `settings.json` is configured correctly

2. Run the script:
   ```bash
   python3 file_monitor.py
   ```

3. The script will:
   - Start monitoring the configured directory
   - Check for new files every 15 seconds (or your configured interval)
   - Log all activities to console and log file

4. To stop the monitor, press `Ctrl+C`

### Using Custom Configuration File

You can specify a different configuration file:

```bash
python3 file_monitor.py /path/to/custom_config.json
```

### Running in Background

To run the monitor in the background:

```bash
# On Linux/macOS
nohup python3 file_monitor.py > output.log 2>&1 &

# Or using screen
screen -S file_monitor
python3 file_monitor.py
# Press Ctrl+A, then D to detach
```

## How It Works

### Processing Rules

1. **New File Detection**: Only files that appear after the monitor starts are processed
2. **Empty Files**: If a file is empty, no email is sent (file is still deleted)
3. **Files Starting with 'X'**: If file content starts with 'X', an email is sent
4. **Other Files**: Files not starting with 'X' are deleted without sending email
5. **Cleanup**: All processed files are deleted after processing
6. **Tracking**: Processed files are tracked to prevent reprocessing

### File Processing Flow

```
New File Detected
       ↓
Read File Content
       ↓
   Is Empty? ─── Yes ─→ Delete File
       ↓
      No
       ↓
Starts with 'X'? ─── No ─→ Delete File
       ↓
      Yes
       ↓
  Send Email
       ↓
  Delete File
       ↓
Mark as Processed
```

## Testing

### Test 1: File Starting with 'X'

```bash
# Create a test file
echo "X - This is a test message" > /home/ubuntu/monitored_files/test1.txt

# Expected: Email sent to recipient, file deleted
```

### Test 2: File Not Starting with 'X'

```bash
# Create a test file
echo "This message does not start with X" > /home/ubuntu/monitored_files/test2.txt

# Expected: No email sent, file deleted
```

### Test 3: Empty File

```bash
# Create an empty file
touch /home/ubuntu/monitored_files/test3.txt

# Expected: No email sent, file deleted
```

## Logging

The script creates two types of logs:

### 1. Activity Log (`file_monitor.log`)
Contains timestamped entries of all activities:
- Script start/stop
- New files detected
- Emails sent
- Files deleted
- Errors encountered

Example:
```
2025-10-17 10:15:30 - INFO - File Monitor Agent Started
2025-10-17 10:15:30 - INFO - Monitoring directory: /home/ubuntu/monitored_files
2025-10-17 10:15:45 - INFO - Found 1 new file(s)
2025-10-17 10:15:45 - INFO - Processing new file: test.txt
2025-10-17 10:15:45 - INFO - File test.txt starts with 'X'. Sending email...
2025-10-17 10:15:47 - INFO - Email sent successfully to jc@b1it.com
```

### 2. Processed Files Log (`processed_files.json`)
Tracks which files have been processed:
```json
{
  "processed": [
    "/home/ubuntu/monitored_files/test1.txt",
    "/home/ubuntu/monitored_files/test2.txt"
  ],
  "last_updated": "2025-10-17T10:15:47.123456"
}
```

## Troubleshooting

### Email Not Sending

**Problem**: SMTP Authentication failed
- **Solution**: Make sure you're using an App Password, not your regular Gmail password
- Verify 2-Factor Authentication is enabled on your Google account

**Problem**: Connection refused
- **Solution**: Check your internet connection
- Verify SMTP server and port in `settings.json`

### Files Not Being Detected

**Problem**: Files added before script starts are not processed
- **Solution**: This is by design. The script only processes NEW files that appear after it starts

**Problem**: Files are not being monitored
- **Solution**: 
  - Check that `monitor_directory` path in `settings.json` is correct
  - Ensure the directory exists and you have read permissions
  - Check the log file for error messages

### Permission Errors

**Problem**: Cannot delete files
- **Solution**: Ensure you have write permissions in the monitored directory

**Problem**: Cannot create log files
- **Solution**: Ensure you have write permissions in the script directory

## Advanced Usage

### Multiple Monitors

You can run multiple instances with different configurations:

```bash
# Terminal 1 - Monitor directory A
python3 file_monitor.py config_a.json

# Terminal 2 - Monitor directory B
python3 file_monitor.py config_b.json
```

### Custom Email Template

To customize the email content, modify the `_process_file` method in `file_monitor.py`:

```python
subject = f"Custom Subject: {filename}"
body = f"""
Your custom email template here...
Filename: {filename}
Content: {content}
"""
```

### Integration with Other Tools

The script can be integrated with:
- **Cron jobs**: Schedule start/stop times
- **Systemd**: Run as a system service
- **Docker**: Containerize for deployment
- **CI/CD pipelines**: Trigger on file events

## Security Considerations

1. **Credentials**: Never commit `settings.json` with real credentials to version control
2. **File Permissions**: Ensure proper file permissions on configuration files
3. **App Passwords**: Use Gmail App Passwords, not your main account password
4. **Directory Access**: Monitor only trusted directories
5. **Log Files**: Protect log files as they may contain sensitive information

## License

This script is provided as-is for educational and practical purposes.

## Support

For issues or questions:
1. Check the log file (`file_monitor.log`) for error messages
2. Review the Troubleshooting section above
3. Ensure all configuration parameters are correct
4. Verify Gmail App Password is set up correctly

---

**Created**: 2025-10-17  
**Version**: 1.0  
**Python Version**: 3.6+
