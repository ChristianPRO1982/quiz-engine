"""Installation-specific settings for the privacy policy."""

from configparser import ConfigParser
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PrivacySettings:
    directory: Path
    standalone_mode: bool
    backup_enabled: bool
    email_provider_enabled: bool
    values: dict[str, str | int]

    @classmethod
    def load(cls, config: ConfigParser, *, site_name: str, blocked_days: int):
        def value(key: str) -> str:
            return config.get("privacy", key, fallback="").strip()

        default_directory = Path(__file__).resolve().parent.parent / "docs" / "policy"
        directory = (
            Path(value("policy_directory"))
            if value("policy_directory")
            else default_directory
        )
        keys = {
            "privacy_updated_at": "updated_at",
            "privacy_controller_name": "controller_name",
            "privacy_contact_email": "contact_email",
            "hosting_provider": "hosting_provider",
            "hosting_location": "hosting_location",
            "backup_provider": "backup_provider",
            "backup_location": "backup_location",
            "backup_retention_duration": "backup_retention_duration",
            "email_provider": "email_provider",
            "privacy_supervisory_authority_name": "supervisory_authority_name",
            "privacy_supervisory_authority_url": "supervisory_authority_url",
            "legal_basis_account": "legal_basis_account",
            "legal_basis_security": "legal_basis_security",
            "legal_basis_rights": "legal_basis_rights",
            "legal_basis_email": "legal_basis_email",
            "legal_basis_other": "legal_basis_other",
            "technical_logs_information": "technical_logs_information",
        }
        values = {variable: value(key) for variable, key in keys.items()}
        values.update(site_name=site_name, blocked_account_retention_days=blocked_days)
        standalone = (
            config.get("preparation_database", "schema", fallback="").strip() != ""
            and config.get("preparation_database", "users", fallback="local") == "local"
            and config.get("preparation_database", "groups", fallback="local")
            == "local"
        )
        return cls(
            directory=directory,
            standalone_mode=standalone,
            backup_enabled=config.getboolean(
                "privacy", "backup_enabled", fallback=False
            ),
            email_provider_enabled=config.getboolean(
                "privacy", "email_provider_enabled", fallback=False
            ),
            values=values,
        )
