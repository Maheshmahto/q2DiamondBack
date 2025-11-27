import os
import smtplib
import logging
from typing import List, Optional
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from fastapi import HTTPException
from configparser import ConfigParser
from datetime import datetime, timezone, timedelta
import time


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load your existing config
config = ConfigParser()
config.read("settings.config")

def get_enhanced_smtp_config():
    """Get SMTP configuration with better settings"""
    env = os.getenv("ENV", "development")
    
    if env == "production":
        return {
            'host': os.getenv("PROD_SMTP_HOST"),
            'port': int(os.getenv("PROD_SMTP_PORT", 587)),
            'username': os.getenv("PROD_SMTP_USERNAME"),
            'password': os.getenv("PROD_SMTP_PASSWORD"),
            'from_email': os.getenv("PROD_EMAIL_FROM") or os.getenv("PROD_SMTP_USERNAME")
        }
    else:
        return {
            'host': os.getenv("DEV_SMTP_HOST"),
            'port': int(os.getenv("DEV_SMTP_PORT", 587)),
            'username': os.getenv("DEV_SMTP_USERNAME"),
            'password': os.getenv("DEV_SMTP_PASSWORD"),
            'from_email': os.getenv("DEV_EMAIL_FROM") or os.getenv("DEV_SMTP_USERNAME")
        }

async def send_email(subject: str, email_to: str, body: str, cc: list = None, attachments: list = None):
    """Enhanced email function with better headers and error handling"""
    smtp_config = get_enhanced_smtp_config()
    
    try:
        # Create message with proper headers for better deliverability
        msg = MIMEMultipart('mixed')
        
        # Essential headers for deliverability
        msg['From'] = smtp_config['from_email']
        msg['To'] = email_to
        msg['Subject'] = subject
        msg['Date'] = datetime.now().strftime("%a, %d %b %Y %H:%M:%S %z")
        msg['Message-ID'] = f"<{int(time.time())}.{hash(email_to)}@{smtp_config['from_email'].split('@')[1]}>"
        
        # Anti-spam headers
        msg['X-Mailer'] = 'FastAPI Application v1.0'
        msg['X-Priority'] = '3'
        msg['Importance'] = 'Normal'
        
        if cc:
            msg['Cc'] = ', '.join(cc)
        
        # Enhanced HTML wrapper for better deliverability
        enhanced_body = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{subject}</title>
            <style>
                body {{ 
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif; 
                    line-height: 1.6; 
                    color: #333; 
                    margin: 0; 
                    padding: 20px; 
                    background-color: #f5f5f5;
                }}
                .email-container {{ 
                    max-width: 600px; 
                    margin: 0 auto; 
                    background: #fff; 
                    border-radius: 8px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                .email-header {{ 
                    background: #000000; 
                    color: white;
                    padding: 30px 20px; 
                    text-align: center; 
                    border-radius: 8px 8px 0 0;
                }}
                .email-content {{ 
                    padding: 30px; 
                }}
                .email-footer {{ 
                    background: #f8f9fa; 
                    padding: 20px; 
                    font-size: 12px; 
                    color: #6c757d; 
                    text-align: center; 
                    border-radius: 0 0 8px 8px;
                    border-top: 1px solid #e9ecef;
                }}
            </style>
        </head>
        <body>
            <div class="email-container">
                <div class="email-header">
                    <h1 style="margin: 0; font-size: 24px;">Q2 Diamonds</h1>
                </div>
                <div class="email-content">
                    {body}
                </div>
                <div class="email-footer">
                    <p style="margin: 0;">
                        This is an automated email. Please do not reply to this message.
                        <br>
                        If you have any questions, please contact our support team.
                    </p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Add HTML part
        html_part = MIMEText(enhanced_body, 'html', 'utf-8')
        msg.attach(html_part)
        
        # Send with retry logic (3 attempts)
        max_retries = 3
        last_error = None
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Attempting to send email to {email_to} (attempt {attempt + 1})")
                
                with smtplib.SMTP(smtp_config['host'], smtp_config['port']) as server:
                    server.set_debuglevel(0)  # Set to 1 for debugging
                    server.starttls()
                    server.login(smtp_config['username'], smtp_config['password'])
                    
                    recipients = [email_to] + (cc or [])
                    refused = server.sendmail(smtp_config['from_email'], recipients, msg.as_string())
                    
                    if refused:
                        logger.warning(f"Some recipients were refused: {refused}")
                    
                    logger.info(f"Email sent successfully to {email_to}")
                    return  # Success!
                    
            except smtplib.SMTPAuthenticationError as e:
                logger.error(f"SMTP Authentication failed: {e}")
                raise HTTPException(status_code=500, detail="Email authentication failed. Please check email credentials.")
            
            except smtplib.SMTPRecipientsRefused as e:
                logger.error(f"Recipients refused: {e}")
                raise HTTPException(status_code=400, detail="Invalid recipient email address.")
            
            except Exception as e:
                last_error = e
                logger.warning(f"⚠️ Attempt {attempt + 1} failed: {str(e)}")
                if attempt < max_retries - 1:
                    # Wait before retrying (exponential backoff)
                    import asyncio
                    await asyncio.sleep(2 ** attempt)
                    continue
                else:
                    break
        
        # All retries failed
        logger.error(f"Failed to send email after {max_retries} attempts. Last error: {last_error}")
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(last_error)}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error sending email: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to send email: {str(e)}")













def get_email_template(template_key: str, placeholders: dict = None) -> str:
    """
    Fetch subject/body from settings.config and fill placeholders dynamically.
    Example: get_email_template("CONTACT_FORM_BODY", {"name": "Bhavan"})
    """
    try:
        if not config.has_section("EMAIL_TEMPLATES"):
            raise ValueError("EMAIL_TEMPLATES section missing in settings.config")
        
        value = config.get("EMAIL_TEMPLATES", template_key)
        if placeholders:
            value = value.format(**placeholders)
        return value.strip()
    
    except Exception as e:
        logger.error(f"Error reading email template '{template_key}': {e}")
        return ""
