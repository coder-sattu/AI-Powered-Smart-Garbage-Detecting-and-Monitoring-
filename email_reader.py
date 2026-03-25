"""
Email Reader Module
Reads latest email replies from Gmail using IMAP
"""

import imaplib
import email
from email.header import decode_header
import os
from typing import Optional, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailReader:
    """Reads latest email replies from Gmail inbox"""
    
    def __init__(self):
        """Initialize email reader with environment variables"""
        self.email_address = os.getenv('EMAIL_ADDRESS', 'lalitachadana4@gmail.com')
        self.email_password = os.getenv('EMAIL_PASSWORD', 'nspx oedw yqei ufje')  # App password
        self.imap_server = "imap.gmail.com"
        self.imap_port = 993
        
    def connect_to_gmail(self) -> Optional[imaplib.IMAP4_SSL]:
        """Connect to Gmail IMAP server"""
        try:
            mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            mail.login(self.email_address, self.email_password)
            logger.info(f"✅ Successfully connected to Gmail for {self.email_address}")
            return mail
        except Exception as e:
            logger.error(f"❌ Failed to connect to Gmail: {e}")
            return None
    
    def decode_subject(self, subject: str) -> str:
        """Decode email subject header"""
        if subject:
            decoded_parts = decode_header(subject)
            subject = ''
            for part, encoding in decoded_parts:
                if isinstance(part, bytes):
                    subject += part.decode(encoding or 'utf-8', errors='ignore')
                else:
                    subject += part
        return subject
    
    def read_latest_reply(self) -> Optional[Dict[str, Any]]:
        """
        Read latest email reply from inbox
        
        Returns:
            Dictionary with 'subject' and 'body' keys, or None if no email found
        """
        try:
            # Connect to Gmail
            mail = self.connect_to_gmail()
            if not mail:
                return None
            
            # Select inbox
            mail.select('inbox')
            
            # Search for all emails (you can modify this to filter specific subjects)
            search_criteria = '(ALL)'
            _, messages = mail.search(None, search_criteria)
            
            if not messages[0]:
                logger.info("📭 No emails found in inbox")
                mail.logout()
                return None
            
            # Get the latest email ID
            email_ids = messages[0].split()
            latest_email_id = email_ids[-1]  # Get the last email
            
            # Fetch the email
            _, msg_data = mail.fetch(latest_email_id, '(RFC822)')
            
            # Parse the email
            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)
            
            # Extract subject
            subject = self.decode_subject(msg['subject'])
            
            # Extract body
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        try:
                            body = part.get_payload(decode=True).decode('utf-8', errors='ignore')
                            break
                        except:
                            continue
            else:
                try:
                    body = msg.get_payload(decode=True).decode('utf-8', errors='ignore')
                except:
                    body = str(msg.get_payload())
            
            # Close connection
            mail.logout()
            
            logger.info(f"📧 Successfully read email: {subject[:50]}...")
            
            return {
                'subject': subject,
                'body': body.strip(),
                'from': msg['from'],
                'date': msg['date']
            }
            
        except Exception as e:
            logger.error(f"❌ Error reading email: {e}")
            return None

# Test function
def test_email_reader():
    """Test the email reader functionality"""
    reader = EmailReader()
    email_data = reader.read_latest_reply()
    
    if email_data:
        print(f"Subject: {email_data['subject']}")
        print(f"Body: {email_data['body']}")
        print(f"From: {email_data['from']}")
        print(f"Date: {email_data['date']}")
    else:
        print("No email data found")

if __name__ == "__main__":
    test_email_reader()
