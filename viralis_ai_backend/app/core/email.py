from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType
from pydantic import EmailStr
from typing import List
from viralis_ai_backend.app.core.config import settings

# This file contains the utility functions for sending emails.

# Configure the connection to the email server using the settings from config.py.
# This object will be used to send all emails from the application.
conf = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME,
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_STARTTLS=settings.MAIL_STARTTLS,
    MAIL_SSL_TLS=settings.MAIL_SSL_TLS,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
)

async def send_email(email: List[EmailStr], subject: str, html_content: str):
    """
    Sends an email to a list of recipients.

    Args:
        email: A list of recipient email addresses.
        subject: The subject line of the email.
        html_content: The HTML body of the email.
    """
    message = MessageSchema(
        subject=subject,
        recipients=email,
        body=html_content,
        subtype=MessageType.html,
    )

    fm = FastMail(conf)
    await fm.send_message(message)


def generate_password_reset_html(token: str) -> str:
    """
    Generates the HTML content for a password reset email.

    Args:
        token: The unique password reset token.

    Returns:
        A string containing the formatted HTML for the email.
    """
    reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    
    # It's best practice to use a more robust templating engine (like Jinja2)
    # for complex emails, but for a simple reset, an f-string is sufficient.
    html_content = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; background-color: #f4f4f4; color: #333; }}
            .container {{ max-width: 600px; margin: 20px auto; padding: 20px; background-color: #fff; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); }}
            .header {{ font-size: 24px; font-weight: bold; color: #4F46E5; text-align: center; margin-bottom: 20px; }}
            .content {{ font-size: 16px; line-height: 1.6; }}
            .button {{ display: inline-block; padding: 12px 24px; margin: 20px 0; font-size: 16px; color: #fff; background-color: #4F46E5; text-decoration: none; border-radius: 5px; }}
            .footer {{ font-size: 12px; color: #777; text-align: center; margin-top: 20px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">Luanch Local LLC Password Reset</div>
            <div class="content">
                <p>Hello,</p>
                <p>You are receiving this email because a password reset request was initiated for your account.</p>
                <p>Please click the button below to reset your password. This link will expire in 15 minutes.</p>
                <a href="{reset_url}" class="button">Reset Your Password</a>
                <p>If you did not request a password reset, please disregard this email. Your account remains secure.</p>
                <p>Thank you,<br>The Luanch Local Team</p>
            </div>
            <div class="footer">
                <p>&copy; 2025 Luanch Local LLC. All rights reserved.</p>
                <p>info@luanchlocal.com</p>
            </div>
        </div>
    </body>
    </html>
    """
    return html_content
