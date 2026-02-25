"""
config.py
─────────
Centralised settings loaded from environment variables.
Copy .env.example → .env and fill in values before running.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass
class Settings:
    # LM Studio (Qwen3) endpoint
    LM_STUDIO_BASE_URL: str = field(
        default_factory=lambda: os.getenv("LM_STUDIO_BASE_URL", "http://lmstudio:1234/v1")
    )
    MODEL_NAME: str = field(
        default_factory=lambda: os.getenv("MODEL_NAME", "qwen3-vl-4b")
    )

    # Excel MCP Server
    MCP_SERVER_URL: str = field(
        default_factory=lambda: os.getenv("MCP_SERVER_URL", "http://excel-mcp:8000")
    )

    # Data paths
    TRANSACTIONS_FILE: str = field(
        default_factory=lambda: os.getenv("TRANSACTIONS_FILE", "/data/transactions.xlsx")
    )
    REPORTS_DIR: str = field(
        default_factory=lambda: os.getenv("REPORTS_DIR", "/reports")
    )

    # API server
    HOST: str = field(default_factory=lambda: os.getenv("HOST", "0.0.0.0"))
    PORT: int = field(default_factory=lambda: int(os.getenv("PORT", "8080")))

    # Logging
    LOG_LEVEL: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))


settings = Settings()