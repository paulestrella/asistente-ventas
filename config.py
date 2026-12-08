from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    groq_api_key: SecretStr = Field(
        min_length=1,
        validation_alias="GROQ_API_KEY",
    )
    database_url: SecretStr = Field(
        min_length=1,
        validation_alias="DATABASE_URL",
    )

    @field_validator("groq_api_key", "database_url")
    @classmethod
    def reject_blank_secrets(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().strip():
            raise ValueError("must not be blank")
        return value


settings = Settings()
