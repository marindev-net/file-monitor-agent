
#!/usr/bin/env python3
"""
File Monitor Agent
==================
Monitors a directory for new files and sends email notifications when files
starting with 'X' are detected.

Author: AI Assistant
Date: 2025-10-17
"""

import os
import time
import json
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from pathlib import Path
from typing import Set, Dict, Any


class FileMonitor:
    """
    A class to monitor a directory for new files and process them according to rules.
    """
    
    def __init__(self, config_path: str = "settings.json"):
        """
        Initialize the FileMonitor with configuration from a JSON file.
        
        Args:
            config_path (str): Path to the configuration JSON file
        """
        self.config = self._load_config(config_path)
        self.processed_files: Set[str] = self._load_processed_files()
        self._setup_logging()
        self._validate_config()
        
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """
        Load configuration from JSON file.
        
        Args:
            config_path (str): Path to configuration file
            
        Returns:
            Dict containing configuration parameters
        """
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            return config
        except FileNotFoundError:
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in configuration file: {e}")
    
    def _validate_config(self):
        """Validate that all required configuration parameters are present."""
        required_keys = [
            'monitor_directory',
            'recipient_email',
            'check_interval_seconds',
            'sender_email',
            'sender_password'
        ]
        
        missing_keys = [key for key in required_keys if key not in self.config]
        if missing_keys:
            raise ValueError(f"Missing required configuration keys: {missing_keys}")
        
        # Create monitor directory if it doesn't exist
        os.makedirs(self.config['monitor_directory'], exist_ok=True)
        logging.info(f"Monitor directory: {self.config['monitor_directory']}")
    
    def _setup_logging(self):
        """Setup logging configuration."""
        log_file = self.config.get('log_file', 'file_monitor.log')
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()  # Also print to console
            ]
        )
        logging.info("=" * 60)
        logging.info("File Monitor Agent Started")
        logging.info("=" * 60)
    
    def _load_processed_files(self) -> Set[str]:
        """
        Load the list of already processed files from disk.
        
        Returns:
            Set of processed file paths
        """
        processed_file = self.config.get('processed_files_log', 'processed_files.json')
        
        if os.path.exists(processed_file):
            try:
                with open(processed_file, 'r') as f:
                    data = json.load(f)
                    return set(data.get('processed', []))
            except (json.JSONDecodeError, IOError) as e:
                logging.warning(f"Could not load processed files log: {e}")
                return set()
        return set()
    
    def _save_processed_files(self):
        """Save the list of processed files to disk."""
        processed_file = self.config.get('processed_files_log', 'processed_files.json')
        
        try:
            with open(processed_file, 'w') as f:
                json.dump({
                    'processed': list(self.processed_files),
                    'last_updated': datetime.now().isoformat()
                }, f, indent=2)
        except IOError as e:
            logging.error(f"Could not save processed files log: {e}")
    
    def _get_directory_files(self) -> Set[str]:
        """
        Get all files in the monitored directory.
        
        Returns:
            Set of file paths in the monitored directory
        """
        directory = self.config['monitor_directory']
        
        try:
            files = set()
            for entry in os.listdir(directory):
                file_path = os.path.join(directory, entry)
                # Only include files, not directories
                if os.path.isfile(file_path):
                    files.add(file_path)
            return files
        except OSError as e:
            logging.error(f"Error accessing directory {directory}: {e}")
            return set()
    
    def _read_file_content(self, file_path: str) -> str:
        """
        Read the content of a file.
        
        Args:
            file_path (str): Path to the file
            
        Returns:
            File content as string, or empty string if error
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except UnicodeDecodeError:
            # Try with different encoding if UTF-8 fails
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    content = f.read()
                return content
            except Exception as e:
                logging.error(f"Could not read file {file_path}: {e}")
                return ""
        except Exception as e:
            logging.error(f"Error reading file {file_path}: {e}")
            return ""
    
    def _send_email(self, subject: str, body: str) -> bool:
        """
        Send an email notification using Gmail SMTP.
        
        Args:
            subject (str): Email subject
            body (str): Email body content
            
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.config['sender_email']
            msg['To'] = self.config['recipient_email']
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Connect to Gmail SMTP server
            smtp_server = self.config.get('smtp_server', 'smtp.gmail.com')
            smtp_port = self.config.get('smtp_port', 587)
            
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()  # Enable TLS encryption
            
            # Login
            server.login(self.config['sender_email'], self.config['sender_password'])
            
            # Send email
            text = msg.as_string()
            server.sendmail(
                self.config['sender_email'],
                self.config['recipient_email'],
                text
            )
            
            server.quit()
            
            logging.info(f"Email sent successfully to {self.config['recipient_email']}")
            return True
            
        except smtplib.SMTPAuthenticationError:
            logging.error("SMTP Authentication failed. Check your email and password.")
            return False
        except smtplib.SMTPException as e:
            logging.error(f"SMTP error occurred: {e}")
            return False
        except Exception as e:
            logging.error(f"Error sending email: {e}")
            return False
    
    def _process_file(self, file_path: str):
        """
        Process a single file according to the rules.
        
        Args:
            file_path (str): Path to the file to process
        """
        filename = os.path.basename(file_path)
        logging.info(f"Processing new file: {filename}")
        
        # Read file content
        content = self._read_file_content(file_path)
        
        # Check if file is empty
        if not content or content.strip() == "":
            logging.info(f"File {filename} is empty. No action taken.")
        # Check if content starts with 'X'
        elif content.startswith('X'):
            logging.info(f"File {filename} starts with 'X'. Sending email...")
            
            subject = f"New File Alert: {filename}"
            body = f"""
A new file has been detected in the monitored directory.

Filename: {filename}
Detected at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
File path: {file_path}

File content:
{'-' * 60}
{content}
{'-' * 60}

This is an automated message from the File Monitor Agent.
"""
            
            if self._send_email(subject, body):
                logging.info(f"Email notification sent for file: {filename}")
            else:
                logging.warning(f"Failed to send email for file: {filename}")
        else:
            logging.info(f"File {filename} does not start with 'X'. No email sent.")
        
        # Delete the file after processing
        try:
            os.remove(file_path)
            logging.info(f"File {filename} deleted successfully")
        except OSError as e:
            logging.error(f"Could not delete file {file_path}: {e}")
        
        # Mark file as processed
        self.processed_files.add(file_path)
        self._save_processed_files()
    
    def _check_for_new_files(self):
        """Check for new files in the monitored directory and process them."""
        current_files = self._get_directory_files()
        
        # Find new files (files that exist now but haven't been processed)
        new_files = current_files - self.processed_files
        
        if new_files:
            logging.info(f"Found {len(new_files)} new file(s)")
            for file_path in new_files:
                try:
                    self._process_file(file_path)
                except Exception as e:
                    logging.error(f"Error processing file {file_path}: {e}")
                    # Still mark as processed to avoid repeated errors
                    self.processed_files.add(file_path)
                    self._save_processed_files()
    
    def run(self):
        """
        Main monitoring loop. Continuously checks for new files at the configured interval.
        """
        check_interval = self.config['check_interval_seconds']
        
        logging.info(f"Monitoring directory: {self.config['monitor_directory']}")
        logging.info(f"Check interval: {check_interval} seconds")
        logging.info(f"Recipient email: {self.config['recipient_email']}")
        logging.info("Press Ctrl+C to stop monitoring")
        logging.info("-" * 60)
        
        try:
            while True:
                self._check_for_new_files()
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logging.info("\n" + "=" * 60)
            logging.info("File Monitor Agent Stopped")
            logging.info("=" * 60)
        except Exception as e:
            logging.error(f"Unexpected error in main loop: {e}")
            raise


def main():
    """Main entry point for the script."""
    import sys
    
    # Allow custom config path as command line argument
    config_path = sys.argv[1] if len(sys.argv) > 1 else "settings.json"
    
    try:
        monitor = FileMonitor(config_path)
        monitor.run()
    except Exception as e:
        print(f"Error starting File Monitor: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
