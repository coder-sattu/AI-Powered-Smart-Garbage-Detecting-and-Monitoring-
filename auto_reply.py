"""
Auto Reply Module
Sends automatic confirmation emails after processing replies
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AutoReply:
    """Sends automatic confirmation emails"""
    
    def __init__(self):
        """Initialize email settings"""
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = os.getenv('EMAIL_ADDRESS', 'lalitachadana4@gmail.com')
        self.sender_password = os.getenv('EMAIL_PASSWORD', 'nspx oedw yqei ufje')  # App password
        
    def send_confirmation_email(self, recipient_email: str, cleaning_days: int) -> bool:
        """
        Send automatic confirmation email with cleaning schedule
        
        Args:
            recipient_email: Email address to send confirmation to
            cleaning_days: Cleaning time in minutes
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            msg['Subject'] = "Cleaning Schedule Recorded - Swachh Vision"
            
            # Email body
            body = f"""Thank you for your response.

We have recorded your cleaning schedule.
Garbage will be cleaned within {cleaning_days} minutes.

Best Regards,
Swachh Vision Team

---
This is an automated message. Please do not reply to this email.
"""
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Connect to SMTP server and send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            
            text = msg.as_string()
            server.sendmail(self.sender_email, recipient_email, text)
            server.quit()
            
            logger.info(f"✅ Confirmation email sent to {recipient_email}")
            logger.info(f"📧 Message: Cleaning scheduled in {cleaning_days} minutes")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to send confirmation email: {e}")
            return False
    
    def send_error_notification(self, recipient_email: str, error_message: str) -> bool:
        """
        Send error notification email
        
        Args:
            recipient_email: Email address to send error to
            error_message: Error details
            
        Returns:
            True if successful, False otherwise
        """
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            msg['Subject'] = "Error Processing Your Reply - Swachh Vision"
            
            body = f"""We encountered an error while processing your reply.

Error details: {error_message}

Please try again or contact support.

Best Regards,
Swachh Vision Team
"""
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            
            text = msg.as_string()
            server.sendmail(self.sender_email, recipient_email, text)
            server.quit()
            
            logger.info(f"📧 Error notification sent to {recipient_email}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to send error notification: {e}")
            return False

# Test function
def test_auto_reply():
    """Test the auto reply functionality"""
    reply = AutoReply()
    
    # Test confirmation email
    print("Testing confirmation email...")
    success = reply.send_confirmation_email("test@example.com", 5)
    print(f"Confirmation email result: {success}")
    
    # Test error notification
    print("\nTesting error notification...")
    error_success = reply.send_error_notification("test@example.com", "Test error message")
    print(f"Error notification result: {error_success}")

if __name__ == "__main__":
    test_auto_reply()
