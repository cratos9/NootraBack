from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application configuration
    app_name: str
    debug: bool
    port: int

    # Database configuration
    database_url: str

    # JWT configuration
    secret_key: str
    jwt_algorithm: str
    jwt_issuer: str
    jwt_audience: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


settings = Settings()
