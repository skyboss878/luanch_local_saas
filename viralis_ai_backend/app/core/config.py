from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import EmailStr

# This file defines and loads all configuration variables for the application.
# It uses Pydantic's BaseSettings to load variables from environment files (.env)
# or system environment variables, ensuring type safety and clear configuration management.

class Settings(BaseSettings):
    # --- Application Settings ---
    SECRET_KEY: str
    FRONTEND_URL: str

    # --- Database Settings ---
    DATABASE_URL: str

    # --- Redis Settings ---
    REDIS_URL: str

    # --- AI Service ---
    REPLICATE_API_TOKEN: str

    # --- Stripe Payment Integration ---
    STRIPE_SECRET_KEY: str
    STRIPE_PRICE_ID: str
    STRIPE_WEBHOOK_SECRET: str
    
    # --- Email Settings (NEW) ---
    # These settings are required to connect to an SMTP server (like Gmail, SendGrid, etc.)
    # to send transactional emails, such as password reset links.
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: EmailStr
    MAIL_PORT: int = 587
    MAIL_SERVER: str
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False

    # --- JWT Settings ---
    # Defines the algorithm and expiration time for JSON Web Tokens.
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    ALGORITHM: str = "HS256"

    # Pydantic settings configuration to load from a .env file.
    model_config = SettingsConfigDict(env_file=".env")


# Create a single, reusable instance of the settings.
settings = Settings()
