# Quick Start Guide - File Monitor Agent

Get up and running in 5 minutes! ⚡

## Step 1: Configure Gmail (2 minutes)

### Get Your App Password

1. **Enable 2-Factor Authentication** on your Gmail account
   - Go to: https://myaccount.google.com/security
   - Turn on "2-Step Verification"

2. **Generate App Password**
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Name it "File Monitor Agent"
   - Click "Generate"
   - **Copy the 16-character password** (you'll need it in the next step)

## Step 2: Edit Configuration (1 minute)

Edit `settings.json`:

```json
{
  "monitor_directory": "/home/ubuntu/monitored_files",
  "recipient_email": "jc@b1it.com",
  "check_interval_seconds": 15,
  "sender_email": "YOUR-GMAIL@gmail.com",          ← Change this
  "sender_password": "YOUR-16-CHAR-APP-PASSWORD",  ← Change this
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 587,
  "log_file": "file_monitor.log",
  "processed_files_log": "processed_files.json"
}
```

**Change only these two lines:**
- `sender_email`: Your Gmail address
- `sender_password`: The 16-character app password from Step 1

## Step 3: Run the Monitor (30 seconds)

```bash
# Start the monitor
python3 file_monitor.py
```

You should see:
```
2025-10-17 10:15:30 - INFO - File Monitor Agent Started
2025-10-17 10:15:30 - INFO - Monitoring directory: /home/ubuntu/monitored_files
2025-10-17 10:15:30 - INFO - Check interval: 15 seconds
2025-10-17 10:15:30 - INFO - Recipient email: jc@b1it.com
2025-10-17 10:15:30 - INFO - Press Ctrl+C to stop monitoring
```

## Step 4: Test It! (1 minute)

**In a new terminal window**, create a test file:

```bash
# This should trigger an email
echo "X - Alert! This is a test message" > /home/ubuntu/monitored_files/test.txt
```

**Check the log output** - you should see:
```
2025-10-17 10:16:00 - INFO - Found 1 new file(s)
2025-10-17 10:16:00 - INFO - Processing new file: test.txt
2025-10-17 10:16:00 - INFO - File test.txt starts with 'X'. Sending email...
2025-10-17 10:16:02 - INFO - Email sent successfully to jc@b1it.com
2025-10-17 10:16:02 - INFO - File test.txt deleted successfully
```

**Check your email** - jc@b1it.com should have received the notification!

## Common Issues & Solutions

### ❌ "SMTP Authentication failed"
**Solution**: Make sure you're using the App Password, not your regular Gmail password

### ❌ "No module named 'X'"
**Solution**: This script uses only standard Python libraries. Make sure you're using Python 3.6+:
```bash
python3 --version
```

### ❌ Files not being detected
**Solution**: Files must be created AFTER the monitor starts. The monitor only processes NEW files.

## What's Next?

### Run in Background

To run the monitor 24/7:

```bash
# Using nohup
nohup python3 file_monitor.py > output.log 2>&1 &

# Using screen (recommended)
screen -S file_monitor
python3 file_monitor.py
# Press Ctrl+A, then D to detach
# To reattach: screen -r file_monitor
```

### View Logs

```bash
# Watch logs in real-time
tail -f file_monitor.log

# View all logs
cat file_monitor.log
```

### Stop the Monitor

Press `Ctrl+C` in the terminal where the monitor is running

## Testing Different Scenarios

```bash
# Test 1: File starting with X (should send email)
echo "X - Priority alert" > /home/ubuntu/monitored_files/alert.txt

# Test 2: Normal file (no email)
echo "Normal message" > /home/ubuntu/monitored_files/normal.txt

# Test 3: Empty file (no email)
touch /home/ubuntu/monitored_files/empty.txt

# Test 4: File with X later in content (no email)
echo "This has X in the middle" > /home/ubuntu/monitored_files/no_alert.txt
```

## Need More Help?

Check the full documentation in `README.md` for:
- Advanced configuration options
- Troubleshooting guide
- Security best practices
- Integration examples

---

**Happy monitoring! 🎉**
