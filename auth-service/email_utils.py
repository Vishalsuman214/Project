import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail as SendGridMail, Email, To, Content
from typing import Optional

async def send_otp_email(email: str, otp_code: str) -> bool:
    """Send OTP email using SendGrid or SMTP fallback"""
    try:
        sendgrid_api_key = os.environ.get('SENDGRID_API_KEY')
        system_sender_email = os.environ.get('SYSTEM_SENDER_EMAIL', 'noreply@alertify.app')

        body = f"""
        Hello!

        Your OTP for Alertify Reminder App is:

        {otp_code}

        This code will expire in 10 minutes.

        If you didn't request this OTP, please ignore this email.

        ---
        This is an automated email from Alertify Reminder App.
        """

        if sendgrid_api_key:
            # Use SendGrid
            sg = SendGridAPIClient(sendgrid_api_key)
            from_email = Email(system_sender_email)
            to_email = To(email)
            subject = "Your OTP for Alertify Reminder App"
            content = Content("text/plain", body)
            mail = SendGridMail(from_email, to_email, subject, content)

            response = sg.send(mail)
            if response.status_code == 202:
                print(f"✅ OTP email sent to {email} via SendGrid")
                return True
            else:
                print(f"❌ SendGrid error: {response.status_code}")
                return False
        else:
            # Fallback to SMTP
            system_password = os.environ.get('SYSTEM_SENDER_PASSWORD')
            smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
            smtp_port = int(os.environ.get('SMTP_PORT', '587'))

            if system_password:
                msg = MIMEMultipart()
                msg['From'] = system_sender_email
                msg['To'] = email
                msg['Subject'] = "Your OTP for Alertify Reminder App"
                msg.attach(MIMEText(body, 'plain'))

                server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                server.starttls()
                server.login(system_sender_email, system_password)
                text = msg.as_string()
                server.sendmail(system_sender_email, email, text)
                server.quit()

                print(f"✅ OTP email sent to {email} via SMTP")
                return True

        # Fallback for development
        print("⚠️ Email service not configured, logging OTP for development")
        print(f"📧 OTP for {email}: {otp_code}")
        return True

    except Exception as e:
        print(f"❌ Error sending OTP email to {email}: {e}")
        return False

async def send_password_reset_email(email: str, reset_token: str, user_name: str) -> bool:
    """Send password reset email"""
    try:
        sendgrid_api_key = os.environ.get('SENDGRID_API_KEY')
        system_sender_email = os.environ.get('SYSTEM_SENDER_EMAIL', 'noreply@alertify.app')
        base_url = os.environ.get('BASE_URL', 'http://localhost:8000')

        reset_link = f"{base_url}/reset-password?token={reset_token}"
        body = f"""
        Hello {user_name},

        You requested a password reset for your Alertify account.

        Click the link below to reset your password:
        {reset_link}

        This link will expire in 1 hour.

        If you didn't request this, please ignore this email.

        ---
        This is an automated email from Alertify Reminder App.
        """

        if sendgrid_api_key:
            # Use SendGrid
            sg = SendGridAPIClient(sendgrid_api_key)
            from_email = Email(system_sender_email)
            to_email = To(email)
            subject = "Password Reset for Alertify Reminder App"
            content = Content("text/plain", body)
            mail = SendGridMail(from_email, to_email, subject, content)

            response = sg.send(mail)
            if response.status_code == 202:
                print(f"✅ Password reset email sent to {email} via SendGrid")
                return True
        else:
            # Fallback to SMTP
            system_password = os.environ.get('SYSTEM_SENDER_PASSWORD')
            smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
            smtp_port = int(os.environ.get('SMTP_PORT', '587'))

            if system_password:
                msg = MIMEMultipart()
                msg['From'] = system_sender_email
                msg['To'] = email
                msg['Subject'] = "Password Reset for Alertify Reminder App"
                msg.attach(MIMEText(body, 'plain'))

                server = smtplib.SMTP(smtp_server, smtp_port, timeout=30)
                server.starttls()
                server.login(system_sender_email, system_password)
                text = msg.as_string()
                server.sendmail(system_sender_email, email, text)
                server.quit()

                print(f"✅ Password reset email sent to {email} via SMTP")
                return True

        # Fallback for development
        print("⚠️ Email service not configured, logging reset link for development")
        print(f"📧 Password reset for {email}: {reset_link}")
        return True

    except Exception as e:
        print(f"❌ Error sending password reset email to {email}: {e}")
        return False
