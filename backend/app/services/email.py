"""
Service de notifications email pour Signacte.
Utilise SMTP (configurable via variables d'environnement).
En développement, les emails sont loggés dans la console.
"""
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional
from ..config import settings

logger = logging.getLogger(__name__)


def _send_smtp(to: str, subject: str, body_html: str, body_text: str) -> bool:
    smtp_host = getattr(settings, "SMTP_HOST", "")
    smtp_port = int(getattr(settings, "SMTP_PORT", 587))
    smtp_user = getattr(settings, "SMTP_USER", "")
    smtp_pass = getattr(settings, "SMTP_PASSWORD", "")
    from_addr = getattr(settings, "EMAIL_FROM", "noreply@signacte.fr")

    if not smtp_host:
        # Mode dev : log console
        logger.info(f"[EMAIL DEV] À: {to} | Objet: {subject}\n{body_text}")
        return True

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"Signacte <{from_addr}>"
    msg["To"] = to
    msg.attach(MIMEText(body_text, "plain", "utf-8"))
    msg.attach(MIMEText(body_html, "html", "utf-8"))

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.ehlo()
            server.starttls()
            if smtp_user:
                server.login(smtp_user, smtp_pass)
            server.sendmail(from_addr, [to], msg.as_string())
        return True
    except Exception as e:
        logger.error(f"Échec envoi email à {to}: {e}")
        return False


def notify_signification(
    partie_email: str,
    partie_name: str,
    act_reference: str,
    act_subject: str,
    huissier_name: str,
    tx_hash: Optional[str] = None,
) -> bool:
    """Notifie la partie qu'un acte lui a été signifié."""
    subject = f"[Signacte] Acte signifié — {act_reference}"

    body_text = f"""
Bonjour {partie_name},

Un acte vous a été signifié par voie électronique.

Référence : {act_reference}
Objet      : {act_subject}
Huissier   : {huissier_name}
{f"Preuve blockchain : {tx_hash}" if tx_hash else ""}

Connectez-vous sur la plateforme Signacte pour consulter l'acte.

Cet email a été généré automatiquement par la plateforme Signacte.
"""

    body_html = f"""
<!DOCTYPE html>
<html lang="fr">
<body style="font-family: Arial, sans-serif; color: #222; max-width: 600px; margin: auto; padding: 20px;">
  <div style="background: #1a237e; padding: 20px; border-radius: 8px 8px 0 0;">
    <h1 style="color: #ffd700; margin: 0; font-size: 24px;">Signacte</h1>
    <p style="color: #c5cae9; margin: 4px 0 0;">Plateforme de signification électronique</p>
  </div>
  <div style="border: 1px solid #e0e0e0; border-top: none; padding: 24px; border-radius: 0 0 8px 8px;">
    <p>Bonjour <strong>{partie_name}</strong>,</p>
    <p>Un acte vous a été <strong>signifié par voie électronique</strong>.</p>
    <table style="width: 100%; border-collapse: collapse; margin: 16px 0;">
      <tr style="background: #f5f5f5;">
        <td style="padding: 8px 12px; font-weight: bold; width: 40%;">Référence</td>
        <td style="padding: 8px 12px; font-family: monospace;">{act_reference}</td>
      </tr>
      <tr>
        <td style="padding: 8px 12px; font-weight: bold;">Objet</td>
        <td style="padding: 8px 12px;">{act_subject}</td>
      </tr>
      <tr style="background: #f5f5f5;">
        <td style="padding: 8px 12px; font-weight: bold;">Huissier</td>
        <td style="padding: 8px 12px;">{huissier_name}</td>
      </tr>
      {f'<tr><td style="padding: 8px 12px; font-weight: bold;">Preuve blockchain</td><td style="padding: 8px 12px; font-family: monospace; font-size: 12px;">{tx_hash}</td></tr>' if tx_hash else ""}
    </table>
    <p>
      <a href="#" style="background: #1a237e; color: white; padding: 12px 24px; border-radius: 6px; text-decoration: none; font-weight: bold;">
        Consulter l'acte sur Signacte
      </a>
    </p>
    <hr style="border: none; border-top: 1px solid #eee; margin: 24px 0;">
    <p style="font-size: 12px; color: #777;">
      Cet email a été généré automatiquement. La signification électronique est conforme
      au règlement eIDAS (UE) 910/2014. L'ancrage blockchain constitue une preuve
      d'horodatage irréfutable.
    </p>
  </div>
</body>
</html>
"""
    return _send_smtp(partie_email, subject, body_html, body_text)


def notify_registration(email: str, full_name: str) -> bool:
    """Email de bienvenue lors de l'inscription."""
    subject = "[Signacte] Bienvenue sur la plateforme"
    body_text = f"Bonjour {full_name},\n\nVotre compte Signacte a été créé avec succès.\n"
    body_html = f"""
<html><body style="font-family: Arial, sans-serif;">
<div style="background:#1a237e;padding:20px;border-radius:8px 8px 0 0;">
  <h1 style="color:#ffd700;margin:0;">Signacte</h1>
</div>
<div style="padding:24px;border:1px solid #e0e0e0;border-top:none;border-radius:0 0 8px 8px;">
  <p>Bonjour <strong>{full_name}</strong>,</p>
  <p>Votre compte a été créé avec succès. Vous pouvez maintenant vous connecter.</p>
</div>
</body></html>
"""
    return _send_smtp(email, subject, body_html, body_text)
