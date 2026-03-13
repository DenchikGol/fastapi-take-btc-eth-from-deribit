from pydantic import PostgresDsn, SecretStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DBSettings(BaseSettings):
    """Настройки для подключения к базе данных."""

    name: str
    user: str
    password: SecretStr
    host: str
    port: int
    echo: bool

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="DB_",
        env_file_encoding="utf8",
        extra="ignore",
        case_sensitive=False,
    )

    @computed_field
    @property
    def db_url(self) -> str:
        """Возвращает URL для подключения к базе данных."""
        return str(
            PostgresDsn.build(
                scheme="postgresql+asyncpg",
                username=self.user,
                password=self.password.get_secret_value(),
                host=self.host,
                port=self.port,
                path=self.name,
            ),
        )


class CelerySettings(BaseSettings):
    """Настройки для Celery."""

    connect_url: str
    task_serializer: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="CELERY_",
        env_file_encoding="utf8",
        extra="ignore",
        case_sensitive=False,
    )


class Settings(BaseSettings):
    db_settings: DBSettings = DBSettings()  # pyright: ignore[reportCallIssue]
    celery_settings: CelerySettings = CelerySettings()  # pyright: ignore[reportCallIssue]


settings = Settings()
