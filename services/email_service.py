from email.message import EmailMessage
from pathlib import Path
import smtplib
import ssl

from core.config import Settings
from core.errors import EmailOutcomeUnknownError, EmailRejectedError, TemporaryEmailError
from core.models import Order

SMTP_TIMEOUT_SECONDS = 30


def compose(settings: Settings, order: Order) -> EmailMessage:
    message = EmailMessage()
    message["From"] = settings.sender
    message["To"] = settings.email_to
    message["Subject"] = "SauceDemo order receipt (TC-001)"
    items = "\n".join(f"- {name}: ${price}" for name, price in order.items.items())
    message.set_content(
        f"Hello,\n\nThe order receipt is attached.\n\n{items}\n\nTotal: ${order.total}\n\n"
        "Sent automatically by the TC-001 workflow.\n"
    )
    return message


def attach_pdf(message: EmailMessage, pdf: Path) -> None:
    original = pdf.read_bytes()
    message.add_attachment(original, maintype="application", subtype="pdf", filename=pdf.name)
    attached = next(message.iter_attachments()).get_payload(decode=True)
    if attached != original:
        raise EmailRejectedError("The attached PDF differs from the downloaded file")


def send(settings: Settings, message: EmailMessage) -> None:
    server = _connect(settings)
    try:
        server.send_message(message)
    except smtplib.SMTPRecipientsRefused as error:
        codes = [code for code, _ in error.recipients.values()]
        raise _by_code(max(codes), f"Recipient refused: {error.recipients}") from error
    except smtplib.SMTPResponseException as error:
        raise _by_code(error.smtp_code, f"Server refused the email: {error}") from error
    except smtplib.SMTPException as error:
        raise EmailOutcomeUnknownError(f"Sending was interrupted: {error}") from error
    except OSError as error:
        raise EmailOutcomeUnknownError(f"Connection lost while sending: {error}") from error
    finally:
        server.close()  # the email is already accepted or refused by now


def _connect(settings: Settings) -> smtplib.SMTP:
    """Nothing has been sent yet at this point, so network errors here are safe to retry."""
    server = None
    try:
        address = (settings.smtp_host, settings.smtp_port)
        if settings.smtp_security == "ssl":
            server = smtplib.SMTP_SSL(
                *address, timeout=SMTP_TIMEOUT_SECONDS, context=ssl.create_default_context()
            )
        else:
            server = smtplib.SMTP(*address, timeout=SMTP_TIMEOUT_SECONDS)
            if settings.smtp_security == "starttls":
                server.starttls(context=ssl.create_default_context())
        if settings.smtp_username:
            server.login(settings.smtp_username, settings.smtp_password.get_secret_value())
        return server
    except Exception as error:
        if server:
            server.close()
        if isinstance(error, smtplib.SMTPResponseException):
            raise _by_code(error.smtp_code, f"SMTP login or connection refused: {error}") from error
        if isinstance(error, (smtplib.SMTPNotSupportedError, ssl.SSLCertVerificationError)):
            raise EmailRejectedError(f"SMTP setup problem: {error}") from error
        if isinstance(error, (smtplib.SMTPException, OSError)):
            raise TemporaryEmailError(f"Could not reach the SMTP server: {error}") from error
        raise


def _by_code(code: int, message: str) -> Exception:
    """SMTP 4xx means try later, 5xx means no."""
    return TemporaryEmailError(message) if 400 <= code < 500 else EmailRejectedError(message)
