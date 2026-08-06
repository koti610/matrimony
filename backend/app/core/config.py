from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "Telugu Matrimony"

    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "telugu_matrimony"
    POSTGRES_USER: str = "matrimony_user"
    POSTGRES_PASSWORD: str = "change_me_in_production"

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    ELASTICSEARCH_URL: str = "http://elasticsearch:9200"
    PROFILES_INDEX: str = "profiles"

    UPLOADS_DIR: str = "/data/uploads"
    UPLOAD_MAX_BYTES: int = 8 * 1024 * 1024  # 8MB per photo

    SECRET_KEY: str = "change_me_in_production_please"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # a week - matrimony users check back over days/weeks, not a session-per-visit app

    CORS_ORIGINS: str = "*"


settings = Settings()
