"""All settings come from .env or environment variables. Nothing is hard-coded."""
from pathlib import Path
from typing import Literal

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env", env_file_encoding="utf-8", extra="ignore",
        hide_input_in_errors=True,
    )

    base_url: str = "https://www.saucedemo.com/"
    sauce_username: str
    sauce_password: SecretStr

    first_name: str
    last_name: str
    postal_code: str

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_security: Literal["starttls", "ssl", "none"] = "starttls"
    smtp_username: str = ""
    smtp_password: SecretStr = SecretStr("")
    email_from: str = ""
    email_to: str = ""

    headless: bool = True
    slow_mo_ms: int = 0
    timeout_ms: int = 15_000

    download_dir: Path = Path("output/downloads")
    screenshot_dir: Path = Path("output/screenshots")
    log_dir: Path = Path("output/logs")

    @field_validator("sauce_username", "sauce_password", "first_name", "last_name", "postal_code")
    @classmethod
    def _not_blank(cls, value):
        raw = value.get_secret_value() if isinstance(value, SecretStr) else value
        if not raw.strip():
            raise ValueError("must not be empty, set it in .env")
        return value

    @field_validator("download_dir", "screenshot_dir", "log_dir")
    @classmethod
    def _from_project_root(cls, value: Path) -> Path:
        path = PROJECT_ROOT / value  # an absolute value replaces PROJECT_ROOT
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def sender(self) -> str:
        return self.email_from or self.smtp_username

    def check_email_settings(self) -> None:
        """Called before the order is placed, so a bad setup never costs an order."""
        required = {
            "SMTP_HOST": self.smtp_host,
            "EMAIL_TO": self.email_to,
            "EMAIL_FROM or SMTP_USERNAME": self.sender,
        }
        if self.smtp_username:
            required["SMTP_PASSWORD"] = self.smtp_password.get_secret_value()
        missing = [name for name, value in required.items() if not value]
        if missing:
            raise ValueError(f"Email settings missing in .env: {', '.join(missing)}")
