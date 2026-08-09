from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict

# Values that must never survive into a production boot - see
# Settings.insecure_defaults_in_use() and the startup guard in main.py.
_INSECURE_DEFAULTS = {
    "SECRET_KEY": "change_me_in_production_please",
    "POSTGRES_PASSWORD": "change_me_in_production",
    "DEFAULT_ADMIN_PASSWORD": "administrator",
    "VAPID_PRIVATE_KEY_PEM_B64": (
        "LS0tLS1CRUdJTiBQUklWQVRFIEtFWS0tLS0tCk1JR0hBZ0VBTUJNR0J5cUdTTTQ5QWdFR0NDcUdTTTQ5QXdFSEJHMHdhd0lCQVFRZ1hqeEdJUloyem41RlZVejEKZUtRN0FXRXl4ZmRtN0lVdlFLcDk4T3loRFVPaFJBTkNBQVNsRW40U2IybjNFUEZoZElDMmhqNFVDUEdaUXdTdwpGS2ZMTGRVcXFLSmZ1VVRXQm50aDYybm92cVJLQWFJbUdPVXVtSFI1TGdIUzFrTjE2S050RlRiWAotLS0tLUVORCBQUklWQVRFIEtFWS0tLS0tCg=="
    ),
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "Telugu Matrimony"

    # development | production - see Settings.insecure_defaults_in_use()
    ENVIRONMENT: str = "development"
    FRONTEND_URL: str = "http://localhost:8080"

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

    # Pluggable storage - see app/services/storage_service.py.
    # "local" (default) writes to UPLOADS_DIR; "s3" needs the S3_* vars below.
    STORAGE_BACKEND: str = "local"
    UPLOADS_DIR: str = "/data/uploads"
    UPLOAD_MAX_BYTES: int = 8 * 1024 * 1024  # 8MB per photo
    S3_BUCKET: str = ""
    S3_REGION: str = "ap-south-1"
    S3_ENDPOINT_URL: str = ""  # set for S3-compatible services (MinIO, R2, ...)
    S3_ACCESS_KEY_ID: str = ""
    S3_SECRET_ACCESS_KEY: str = ""
    S3_PUBLIC_BASE_URL: str = ""  # CDN/public URL prefix for served objects

    SECRET_KEY: str = "change_me_in_production_please"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # a week - matrimony users check back over days/weeks, not a session-per-visit app

    CORS_ORIGINS: str = "*"

    RATE_LIMIT_LOGIN: str = "5/minute"
    RATE_LIMIT_REGISTER: str = "10/hour"
    RATE_LIMIT_OTP: str = "5/hour"
    RATE_LIMIT_CONTACT: str = "5/hour"

    DEFAULT_ADMIN_EMAIL: str = "admin@telugumatrimony.com"
    DEFAULT_ADMIN_PASSWORD: str = "administrator"

    # Pluggable outbound email - see app/services/email_service.py.
    # "console" (default) just logs; "smtp" sends for real once SMTP_* are set.
    EMAIL_PROVIDER: str = "console"
    EMAIL_FROM: str = "no-reply@telugumatrimony.local"
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_USE_TLS: bool = True

    OTP_EXPIRE_MINUTES: int = 10
    PASSWORD_RESET_EXPIRE_MINUTES: int = 30

    FREE_TIER_DAILY_INTEREST_LIMIT: int = 5

    SENTRY_DSN: Optional[str] = None

    # Pluggable SMS - see app/services/sms_service.py.
    # "console" (default) just logs; "twilio" sends for real once TWILIO_* are set.
    SMS_PROVIDER: str = "console"
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_FROM_NUMBER: str = ""

    # Pluggable content moderation - see app/services/moderation_service.py.
    # "none" (default) approves everything except the built-in text blocklist;
    # "rekognition" calls AWS Rekognition once AWS credentials are configured
    # (reuses the S3_* AWS credentials above).
    PHOTO_MODERATION_PROVIDER: str = "none"

    # Payments - see app/services/payment_service.py. Falls back to a
    # clearly-labeled simulated checkout (no real gateway, no card fields)
    # until both Razorpay TEST keys below are set, at which point checkout
    # switches to Razorpay's real Orders/Payments API in test mode - real
    # hosted checkout UI, real signature verification, zero real money
    # (test mode never touches a real card network). Get test keys free
    # at dashboard.razorpay.com under Settings > API Keys > Test Mode.
    RAZORPAY_KEY_ID: str = ""
    RAZORPAY_KEY_SECRET: str = ""

    # Web Push (VAPID) - standards-based, no external account/SaaS needed
    # (unlike Firebase Cloud Messaging). The defaults below are a real,
    # working keypair generated for local/demo use - regenerate your own
    # for any real deployment (base64-encode a fresh EC P-256 private key
    # PEM for VAPID_PRIVATE_KEY_PEM_B64, and the matching uncompressed
    # public point, base64url, for VAPID_PUBLIC_KEY).
    VAPID_PRIVATE_KEY_PEM_B64: str = (
        "LS0tLS1CRUdJTiBQUklWQVRFIEtFWS0tLS0tCk1JR0hBZ0VBTUJNR0J5cUdTTTQ5QWdFR0NDcUdTTTQ5QXdFSEJHMHdhd0lCQVFRZ1hqeEdJUloyem41RlZVejEKZUtRN0FXRXl4ZmRtN0lVdlFLcDk4T3loRFVPaFJBTkNBQVNsRW40U2IybjNFUEZoZElDMmhqNFVDUEdaUXdTdwpGS2ZMTGRVcXFLSmZ1VVRXQm50aDYybm92cVJLQWFJbUdPVXVtSFI1TGdIUzFrTjE2S050RlRiWAotLS0tLUVORCBQUklWQVRFIEtFWS0tLS0tCg=="
    )
    VAPID_PUBLIC_KEY: str = "BKUSfhJvafcQ8WF0gLaGPhQI8ZlDBLAUp8st1Sqool-5RNYGe2Hraei-pEoBoiYY5S6YdHkuAdLWQ3Xoo20VNtc"
    VAPID_CONTACT_EMAIL: str = "admin@telugumatrimony.com"

    def insecure_defaults_in_use(self) -> list[str]:
        """Settings still sitting on their placeholder value - safe in
        development, must never be true when ENVIRONMENT=production."""
        return [name for name, default in _INSECURE_DEFAULTS.items() if getattr(self, name) == default]


settings = Settings()
