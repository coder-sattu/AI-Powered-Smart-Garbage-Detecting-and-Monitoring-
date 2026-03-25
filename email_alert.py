import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime
from email_config import (
    SMTP_SERVER, SMTP_PORT, SMTP_USE_TLS, SMTP_USE_SSL,
    EMAIL_ADDRESS, EMAIL_PASSWORD, RECIPIENT_EMAILS, 
    EMAIL_ENABLED, EMAIL_SUBJECT_PREFIX
)

def send_email_alert(location="Unknown Location", image_path=None, detection_confidence=0.0):
    """Send email alert with garbage detection details and photo attachment"""
    
    # Check if email is disabled
    if not EMAIL_ENABLED:
        print("Email alerts are disabled")
        return False
    
    # Check if credentials are configured
    if EMAIL_ADDRESS == "your_email@gmail.com" or EMAIL_PASSWORD == "your_app_password":
        print("Email credentials not configured. Please update email_config.py")
        return False
    
    if not RECIPIENT_EMAILS:
        print("No recipient emails configured")
        return False
    
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = ', '.join(RECIPIENT_EMAILS)
        
        # Create subject with timestamp and location
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        subject = f"{EMAIL_SUBJECT_PREFIX} - {location} - {timestamp}"
        msg['Subject'] = subject
        
        # Create email body with professional prompt for authorized personnel
        email_body = f"""
Dear Authorized Personnel,

🚨 IMMEDIATE ACTION REQUIRED 🚨

The Smart Garbage Monitoring System has detected garbage accumulation at the following location:

📍 LOCATION: {location}
⏰ DETECTION TIME: {timestamp}
🎯 CONFIDENCE LEVEL: {detection_confidence:.2%}

ACTION REQUIRED:
Please dispatch cleaning personnel to the specified location immediately to maintain cleanliness and environmental standards.

SYSTEM DETAILS:
- Alert Type: Automated Garbage Detection
- Monitoring System: AI-Powered Computer Vision
- Priority: HIGH

This is an automated alert from the Smart City Garbage Monitoring System. 
Please acknowledge receipt and take appropriate action.

Best regards,
Smart Garbage Monitoring System
City Management Department

---
Note: This is an automated message. Please do not reply to this email.
For system issues, contact the IT department.
        """
        
        # Attach the email body
        msg.attach(MIMEText(email_body, 'plain'))
        
        # Attach image if provided
        if image_path:
            print(f"🔍 Checking image path: {image_path}")
            if os.path.exists(image_path):
                print(f"✅ Image file found, attaching...")
                try:
                    # Determine content type
                    if image_path.lower().endswith(('.jpg', '.jpeg')):
                        img_type = 'jpeg'
                    elif image_path.lower().endswith('.png'):
                        img_type = 'png'
                    else:
                        img_type = 'jpeg'  # default
                    
                    with open(image_path, 'rb') as f:
                        img_data = f.read()
                    
                    image = MIMEImage(img_data, _subtype=img_type)
                    image.add_header('Content-Disposition', f'attachment; filename="{os.path.basename(image_path)}"')
                    msg.attach(image)
                    print(f"✅ Image attached successfully: {os.path.basename(image_path)}")
                    
                except Exception as img_error:
                    print(f"❌ Failed to attach image {image_path}: {img_error}")
            else:
                print(f"❌ Image file not found: {image_path}")
        else:
            print("ℹ️ No image path provided for email attachment")
        
        # Connect to SMTP server and send email
        if SMTP_USE_SSL:
            server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT)
        else:
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            if SMTP_USE_TLS:
                server.starttls()
        
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        
        # Send to all recipients
        text = msg.as_string()
        for recipient in RECIPIENT_EMAILS:
            server.sendmail(EMAIL_ADDRESS, recipient, text)
            print(f"Email sent successfully to {recipient}")
        
        server.quit()
        return True
        
    except Exception as e:
        print(f"Email sending failed: {e}")
        return False

def send_simple_email_alert():
    """Send simple email alert without image (for backward compatibility)"""
    return send_email_alert()

# Test function
def test_email_configuration():
    """Test email configuration by sending a test email"""
    print("Testing email configuration...")
    success = send_email_alert(
        location="Test Location",
        image_path=None,
        detection_confidence=0.95
    )
    if success:
        print("✅ Email configuration test successful!")
    else:
        print("❌ Email configuration test failed!")
    return success

if __name__ == "__main__":
    # Run test when script is executed directly
    test_email_configuration()
