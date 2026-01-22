"""
Configuration management for Sentinel Monitor.
Uses environment variables with sensible defaults.
"""

import os
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field

# Get the project directory
# __file__ refers to this file (config.py)
# .parent goes up one level (to core/)
# .parent goes up again (to src/)
# .parent goes up again (to backend/)
BACKEND_DIR = Path(__file__).parent.parent.parent


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    To override defaults, create a .env file in the backend directory.
    Example .env file:
        DATABASE_URL=postgresql://user:pass@localhost:5432/dbname
        DEBUG=True
    """

    # ===== Application Settings =====
    app_name: str = "Sentinel Monitor"
    debug: bool = False
    log_level: str = "INFO"

    # ===== Server Settings =====
    host: str = "0.0.0.0"
    port: int = 8000

    # ===== Database Settings =====
    database_url: str = "postgresql://admin:admin123@localhost:5432/sentinel"

    # ===== Redis Settings =====
    redis_url: str = "redis://localhost:6379"

    # ===== CORS Settings =====
    # FIXED: Using default_factory for mutable list
    cors_origins: List[str] = Field(
        default_factory=lambda: ["http://localhost:3000"]
    )

    # ===== Security Settings =====
    secret_key: str = Field(
        default="your-secret-key-change-in-production",
        min_length=32
    )

    # ===== Monitoring Settings =====
    metrics_retention_days: int = 30  # Keep metrics for 30 days
    alert_retention_days: int = 90  # Keep alerts for 90 days

    class Config:
        # .env file location (in backend directory)
        env_file = BACKEND_DIR / ".env"
        env_file_encoding = "utf-8"

        # Allow extra fields (don't crash on unknown env vars)
        extra = "ignore"


# Create a global settings instance
# This can be imported anywhere in the app
settings = Settings()


# Optional: Helper function to print settings (for debugging)
def print_settings():
    """Print current settings (without sensitive data)."""
    print(f"=== {settings.app_name} Configuration ===")
    print(f"Debug mode: {settings.debug}")
    print(f"Log level: {settings.log_level}")
    print(f"Server: {settings.host}:{settings.port}")
    print(f"CORS origins: {settings.cors_origins}")

    # Mask password in database URL for security
    db_url = settings.database_url
    if "@" in db_url:
        # Hide password in output
        parts = db_url.split("@")
        if ":" in parts[0]:
            user_pass = parts[0].split(":")
            if len(user_pass) > 1:
                user_pass[1] = "***"  # Mask password
                parts[0] = ":".join(user_pass)
        masked_url = "@".join(parts)
        print(f"Database: {masked_url}")
    else:
        print(f"Database: {db_url}")

    print("=" * 40)


# Run this if file is executed directly
if __name__ == "__main__":
    print_settings()