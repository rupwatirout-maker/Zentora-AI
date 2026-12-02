"""Application configuration and startup environment validation."""

from pydantic_settings import BaseSettings, SettingsConfigDict


# List of insecure placeholder prefixes rejected during validation
UNSAFE_SECRET_PREFIXES = (
    "replace-with",
    "change-me",
    "your-",
    "example",
    "secret",
)


class Settings(BaseSettings):
    """Loads and validates environment variables from .env."""

    # Load environment configuration from .env file
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Model provider settings
    AI_PROVIDER: str = "ollama"
    OLLAMA_URL: str = "http://localhost:11434/api/generate"
    OLLAMA_MODEL: str = "phi3"
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    GROQ_API_KEY: str = ""
    CLAUDE_API_KEY: str = ""

    # Database and storage paths
    DATABASE_URL: str = "sqlite:///./zentora.db"
    CHROMA_DB_PATH: str = "./chroma_db"
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = 10

    # Authentication and token settings
    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Frontend origins allowed for cross-origin requests
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Application metadata
    APP_NAME: str = "Zentora"
    DEBUG: bool = False

    # Parse comma-separated CORS origins into a clean list
    @property
    def cors_origins(self) -> list[str]:
        return [
            origin.strip().rstrip("/")
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]

    # Validate critical environment variables before starting the server
    def validate_runtime_config(self) -> None:
        secret = self.JWT_SECRET_KEY.strip()

        # Reject missing or short JWT secrets
        if len(secret) < 32:
            raise RuntimeError(
                "JWT_SECRET_KEY must contain at least 32 characters."
            )

        # Reject placeholder secrets copied directly from examples
        lowered_secret = secret.lower()
        if any(lowered_secret.startswith(prefix) for prefix in UNSAFE_SECRET_PREFIXES):
            raise RuntimeError(
                "JWT_SECRET_KEY uses a placeholder value. Set a strong random secret."
            )

        # Enforce symmetric HS256 signing algorithm
        if self.JWT_ALGORITHM != "HS256":
            raise RuntimeError(
                "JWT_ALGORITHM must be HS256."
            )

        # Keep token lifetime within safe bounds
        if not 5 <= self.ACCESS_TOKEN_EXPIRE_MINUTES <= 1440:
            raise RuntimeError(
                "ACCESS_TOKEN_EXPIRE_MINUTES must be between 5 and 1440."
            )

        # Ensure database URL is configured
        if not self.DATABASE_URL.strip():
            raise RuntimeError(
                "DATABASE_URL must be configured."
            )

        # Enforce bounded upload limit
        if not 1 <= self.MAX_UPLOAD_SIZE_MB <= 50:
            raise RuntimeError(
                "MAX_UPLOAD_SIZE_MB must be between 1 and 50."
            )

        # Reject empty or wildcard CORS origins
        origins = self.cors_origins
        if not origins or "*" in origins:
            raise RuntimeError(
                "CORS_ORIGINS must contain explicit origins without wildcards."
            )


# Create shared settings instance
settings = Settings()
