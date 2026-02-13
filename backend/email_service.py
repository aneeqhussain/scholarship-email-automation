"""
Email Service for sending scholarship emails with attachments
"""

import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def send_email(
    sender_email: str,
    sender_password: str,
    recipient_email: str,
    subject: str,
    body: str,
    attachments: List[str] = None
) -> Dict[str, any]:
    """
    Send an email with optional attachments
    
    Args:
        sender_email: Sender's email address
        sender_password: Sender's app password (16 characters for Gmail)
        recipient_email: Recipient's email address
        subject: Email subject
        body: Email body (plain text)
        attachments: List of file paths to attach
    
    Returns:
        Dict with 'success' (bool) and 'message' (str)
    """
    
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject
        
        # Attach body
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach files
        if attachments:
            for file_path in attachments:
                if not os.path.exists(file_path):
                    logger.warning(f"Attachment not found: {file_path}")
                    continue
                
                try:
                    with open(file_path, "rb") as attachment:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(attachment.read())
                        encoders.encode_base64(part)
                        
                        # Get filename
                        filename = os.path.basename(file_path)
                        part.add_header(
                            "Content-Disposition",
                            f"attachment; filename= {filename}"
                        )
                        msg.attach(part)
                        logger.info(f"Attached: {filename}")
                        
                except Exception as e:
                    logger.error(f"Failed to attach {file_path}: {e}")
        
        # Connect to SMTP server
        logger.info(f"Connecting to Gmail SMTP...")
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(sender_email, sender_password)
        
        # Send email
        text = msg.as_string()
        server.sendmail(sender_email, recipient_email, text)
        server.quit()
        
        logger.info(f"Email sent successfully to {recipient_email}")
        
        return {
            "success": True,
            "message": f"Email sent successfully to {recipient_email}"
        }
        
    except smtplib.SMTPAuthenticationError:
        error_msg = "Authentication failed. Please check your email and app password."
        logger.error(error_msg)
        return {"success": False, "message": error_msg}
        
    except smtplib.SMTPException as e:
        error_msg = f"SMTP error: {str(e)}"
        logger.error(error_msg)
        return {"success": False, "message": error_msg}
        
    except Exception as e:
        error_msg = f"Failed to send email: {str(e)}"
        logger.error(error_msg)
        return {"success": False, "message": error_msg}


def validate_email_credentials(email: str, password: str) -> Dict[str, any]:
    """
    Validate email credentials by attempting to connect
    
    Args:
        email: Email address
        password: App password
    
    Returns:
        Dict with 'valid' (bool) and 'message' (str)
    """
    try:
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(email, password)
        server.quit()
        
        return {
            "valid": True,
            "message": "Credentials are valid"
        }
        
    except smtplib.SMTPAuthenticationError:
        return {
            "valid": False,
            "message": "Invalid email or password. For Gmail, use an App Password (16 characters)."
        }
        
    except Exception as e:
        return {
            "valid": False,
            "message": f"Connection failed: {str(e)}"
        }


# Test function
if __name__ == "__main__":
    print("Email Service Test")
    print("="*70)
    
    # Test validation (will fail without real credentials)
    result = validate_email_credentials("test@gmail.com", "testpassword1234")
    print(f"Validation test: {result}")
    
    print("\nTo test sending, provide real credentials and uncomment the code below:")
    print("""
    # result = send_email(
    #     sender_email="your-email@gmail.com",
    #     sender_password="your-16-char-app-password",
    #     recipient_email="recipient@example.com",
    #     subject="Test Email",
    #     body="This is a test email from the scholarship system.",
    #     attachments=["CV_Aneeq_Hussain.pdf"]
    # )
    # print(result)
    """)
