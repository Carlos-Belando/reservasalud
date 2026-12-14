from email.message import EmailMessage
import os
import smtplib


class NotificadorSMTP:
    def __init__(self, host: str | None = None, puerto: int | None = None) -> None:
        self._host = host
        self._puerto = puerto

    def enviar(self, telefono: str, asunto: str, cuerpo: str) -> None:
        host = self._host or os.environ.get("SMTP_HOST", "127.0.0.1")
        puerto = self._puerto or int(os.environ.get("SMTP_PORT", "11025"))
        dominio = os.environ.get("SMS_DOMAIN", "sms.reservasalud.test")
        msg = EmailMessage()
        msg["Subject"] = asunto
        msg["From"] = "citas@reservasalud.local"
        msg["To"] = f"{telefono.lstrip('+')}@{dominio}"
        msg.set_content(cuerpo)
        with smtplib.SMTP(host, puerto, timeout=5) as smtp:
            smtp.send_message(msg)
