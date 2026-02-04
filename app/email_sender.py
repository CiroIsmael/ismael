import os
import smtplib
from email.message import EmailMessage

def send_email(to_address: str, subject: str, body: str, attachments=None) -> str:
    host = os.getenv("SMTP_HOST")
    port = int(os.getenv("SMTP_PORT", "587"))
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    sender = os.getenv("SMTP_SENDER", user or "")
    if not host or not user or not password or not sender:
        return "skipped"
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = to_address
    msg["Subject"] = subject
    msg.set_content(body)
    for p in attachments or []:
        try:
            with open(p, "rb") as f:
                data = f.read()
            msg.add_attachment(data, maintype="application", subtype="pdf", filename=os.path.basename(p))
        except Exception:
            pass
    try:
        with smtplib.SMTP(host, port) as s:
            s.starttls()
            s.login(user, password)
            s.send_message(msg)
        return "sent"
    except Exception:
        return "failed"
