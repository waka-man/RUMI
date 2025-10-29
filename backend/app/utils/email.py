"""
Email utility module for sending transactional emails
Supports SendGrid for email delivery
"""
import os
from datetime import datetime
from flask import current_app, render_template_string
import logging

logger = logging.getLogger(__name__)

# Check if SendGrid is available
try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail, Email, To, Content
    SENDGRID_AVAILABLE = True
except ImportError:
    SENDGRID_AVAILABLE = False
    logger.warning("SendGrid library not installed. Email sending will be disabled.")


class EmailService:
    """Email service for sending transactional emails"""
    
    def __init__(self):
        self.api_key = current_app.config.get('SENDGRID_API_KEY')
        self.from_email = current_app.config.get('SENDGRID_FROM_EMAIL', 'noreply@rumi-app.com')
        self.from_name = current_app.config.get('SENDGRID_FROM_NAME', 'RUMI')
        self.enabled = current_app.config.get('EMAIL_ENABLED', True) and SENDGRID_AVAILABLE
        
        if not self.enabled:
            logger.info("Email service is disabled")
        elif not self.api_key:
            logger.warning("SendGrid API key not configured. Email sending will fail.")
    
    def send_email(self, to_email, subject, html_content, text_content=None):
        """
        Send an email using SendGrid
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML version of email body
            text_content: Plain text version (optional)
        
        Returns:
            bool: True if sent successfully, False otherwise
        """
        if not self.enabled:
            logger.info(f"Email disabled - Would send to {to_email}: {subject}")
            return False
        
        if not self.api_key:
            logger.error("Cannot send email: SendGrid API key not configured")
            return False
        
        try:
            message = Mail(
                from_email=Email(self.from_email, self.from_name),
                to_emails=To(to_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            if text_content:
                message.add_content(Content("text/plain", text_content))
            
            sg = SendGridAPIClient(self.api_key)
            response = sg.send(message)
            
            if response.status_code in [200, 201, 202]:
                logger.info(f"Email sent successfully to {to_email}: {subject}")
                return True
            else:
                logger.error(f"Failed to send email to {to_email}. Status: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending email to {to_email}: {str(e)}")
            return False


def send_verification_email(user, verification_token):
    """
    Send email verification link to user
    
    Args:
        user: User object
        verification_token: Verification token
    
    Returns:
        bool: True if sent successfully
    """
    frontend_url = current_app.config.get('FRONTEND_URL', 'http://localhost:5173')
    verification_link = f"{frontend_url}/verify-email/{verification_token}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; background-color: #f9f9f9; }}
            .button {{ display: inline-block; padding: 12px 24px; margin: 20px 0; background-color: #4CAF50; color: white; text-decoration: none; border-radius: 4px; }}
            .footer {{ padding: 20px; text-align: center; font-size: 12px; color: #666; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>RUMI - Verify Your Email</h1>
            </div>
            <div class="content">
                <p>Hi {user.name},</p>
                <p>Thank you for signing up for RUMI! Please verify your email address by clicking the button below:</p>
                <p style="text-align: center;">
                    <a href="{verification_link}" class="button">Verify Email Address</a>
                </p>
                <p>Or copy and paste this link into your browser:</p>
                <p style="word-break: break-all;">{verification_link}</p>
                <p>This link will expire in 24 hours.</p>
                <p>If you didn't create an account, you can safely ignore this email.</p>
            </div>
            <div class="footer">
                <p>&copy; {datetime.now().year} RUMI. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    text_content = f"""
    Hi {user.name},
    
    Thank you for signing up for RUMI! Please verify your email address by visiting:
    
    {verification_link}
    
    This link will expire in 24 hours.
    
    If you didn't create an account, you can safely ignore this email.
    
    © {datetime.now().year} RUMI. All rights reserved.
    """
    
    email_service = EmailService()
    return email_service.send_email(
        to_email=user.email,
        subject="Verify Your RUMI Account",
        html_content=html_content,
        text_content=text_content
    )


def send_password_reset_email(user, reset_token):
    """
    Send password reset link to user
    
    Args:
        user: User object
        reset_token: Password reset token
    
    Returns:
        bool: True if sent successfully
    """
    frontend_url = current_app.config.get('FRONTEND_URL', 'http://localhost:5173')
    reset_link = f"{frontend_url}/reset-password/{reset_token}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #FF9800; color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; background-color: #f9f9f9; }}
            .button {{ display: inline-block; padding: 12px 24px; margin: 20px 0; background-color: #FF9800; color: white; text-decoration: none; border-radius: 4px; }}
            .warning {{ background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 12px; margin: 20px 0; }}
            .footer {{ padding: 20px; text-align: center; font-size: 12px; color: #666; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>RUMI - Password Reset Request</h1>
            </div>
            <div class="content">
                <p>Hi {user.name},</p>
                <p>We received a request to reset your password. Click the button below to create a new password:</p>
                <p style="text-align: center;">
                    <a href="{reset_link}" class="button">Reset Password</a>
                </p>
                <p>Or copy and paste this link into your browser:</p>
                <p style="word-break: break-all;">{reset_link}</p>
                <div class="warning">
                    <strong>⏱ This link will expire in 1 hour.</strong>
                </div>
                <p>If you didn't request a password reset, please ignore this email or contact support if you have concerns.</p>
            </div>
            <div class="footer">
                <p>&copy; {datetime.now().year} RUMI. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    text_content = f"""
    Hi {user.name},
    
    We received a request to reset your password. Visit the following link to create a new password:
    
    {reset_link}
    
    This link will expire in 1 hour.
    
    If you didn't request a password reset, please ignore this email.
    
    © {datetime.now().year} RUMI. All rights reserved.
    """
    
    email_service = EmailService()
    return email_service.send_email(
        to_email=user.email,
        subject="Reset Your RUMI Password",
        html_content=html_content,
        text_content=text_content
    )


def send_password_changed_notification(user):
    """
    Send notification when password has been changed
    
    Args:
        user: User object
    
    Returns:
        bool: True if sent successfully
    """
    # Check if user wants this notification
    if not user.notification_preferences or not user.notification_preferences.get('password_changed', True):
        return False
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background-color: #2196F3; color: white; padding: 20px; text-align: center; }}
            .content {{ padding: 20px; background-color: #f9f9f9; }}
            .alert {{ background-color: #e3f2fd; border-left: 4px solid #2196F3; padding: 12px; margin: 20px 0; }}
            .footer {{ padding: 20px; text-align: center; font-size: 12px; color: #666; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>RUMI - Password Changed</h1>
            </div>
            <div class="content">
                <p>Hi {user.name},</p>
                <div class="alert">
                    <strong>✓ Your password has been successfully changed.</strong>
                </div>
                <p>This is a confirmation that your RUMI account password was recently changed.</p>
                <p><strong>Changed at:</strong> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                <p>If you made this change, no further action is needed.</p>
                <p><strong>⚠ If you didn't change your password:</strong></p>
                <ul>
                    <li>Reset your password immediately</li>
                    <li>Review your account activity</li>
                    <li>Contact support if you suspect unauthorized access</li>
                </ul>
            </div>
            <div class="footer">
                <p>&copy; {datetime.now().year} RUMI. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    text_content = f"""
    Hi {user.name},
    
    Your password has been successfully changed.
    
    Changed at: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
    
    If you made this change, no further action is needed.
    
    If you didn't change your password:
    - Reset your password immediately
    - Review your account activity
    - Contact support if you suspect unauthorized access
    
    © {datetime.now().year} RUMI. All rights reserved.
    """
    
    email_service = EmailService()
    return email_service.send_email(
        to_email=user.email,
        subject="Your RUMI Password Has Been Changed",
        html_content=html_content,
        text_content=text_content
    )


def send_expense_notification(user, expense, notification_type):
    """
    Send expense-related notification
    
    Args:
        user: User object
        expense: Expense object
        notification_type: 'expense_added', 'approval_needed', etc.
    
    Returns:
        bool: True if sent successfully
    """
    # Check if user wants this notification
    if not user.notification_preferences or not user.notification_preferences.get(notification_type, True):
        return False
    
    # Implementation for expense notifications
    # This is a placeholder - will be fully implemented when needed
    logger.info(f"Expense notification ({notification_type}) for user {user.email}")
    return True


def send_settlement_reminder(user, settlement):
    """
    Send settlement reminder notification
    
    Args:
        user: User object
        settlement: Settlement object
    
    Returns:
        bool: True if sent successfully
    """
    # Check if user wants this notification
    if not user.notification_preferences or not user.notification_preferences.get('settlement_due', True):
        return False
    
    # Implementation for settlement reminders
    # This is a placeholder - will be fully implemented when needed
    logger.info(f"Settlement reminder for user {user.email}")
    return True
