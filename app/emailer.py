# app/emailer.py
import os
from typing import Optional

SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
EMAIL_FROM = os.getenv("EMAIL_FROM", "no-reply@sidefx.local")

def _send_via_sendgrid(to_email: str, subject: str, html: str) -> None:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail
    message = Mail(from_email=EMAIL_FROM, to_emails=to_email, subject=subject, html_content=html)
    sg = SendGridAPIClient(SENDGRID_API_KEY)
    sg.send(message)

def send_email(to_email: str, subject: str, html: str) -> None:
    """Send email via SendGrid if configured; otherwise print to console (dev)."""
    if SENDGRID_API_KEY:
        _send_via_sendgrid(to_email, subject, html)
    else:
        print("=== EMAIL (dev console) ===")
        print("To:", to_email)
        print("Subject:", subject)
        print("Body (HTML):\n", html)
        print("===========================")

def verification_email_html(verify_url: str) -> str:
    return f"""
    <div style="font-family:Arial;max-width:600px">
      <h2>Verify your email</h2>
      <p>Thanks for creating an account on SideFX. Please confirm your email:</p>
      <p><a href="{verify_url}" style="background:#2563eb;color:#fff;padding:10px 16px;border-radius:6px;text-decoration:none">Verify email</a></p>
      <p>Or copy this link into your browser:<br/><code>{verify_url}</code></p>
      <p>This link expires in 1 hour.</p>
    </div>
    """
