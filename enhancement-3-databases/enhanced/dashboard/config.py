"""Configuration file for CS-340 Graziosio Dash app"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

_REQUIRED_VARS = [
    "MONGO_USER",
    "MONGO_PASSWORD",
    "MONGO_HOST",
    "MONGO_PORT",
    "MONGO_DB",
    "MONGO_COLLECTION",
]

# Prevent configuration values from changing after they are loaded.
@dataclass(frozen=True)
class Config:
    """Database connection settings."""

    mongo_user: str
    mongo_password: str
    mongo_host: str
    mongo_port: int
    mongo_db: str
    mongo_collection: str


def load_config() -> Config:
    """Build Config from the env, fail if incomplete."""
    missing = [var for var in _REQUIRED_VARS if not os.getenv(var)]
    if missing:
        raise RuntimeError(
            f"Missing required environment variables: {', '.join(missing)}. "
            "Rename .env.example to .env and fill in your values!"
        )
    return Config(
        mongo_user=os.environ["MONGO_USER"],
        mongo_password=os.environ["MONGO_PASSWORD"],
        mongo_host=os.environ["MONGO_HOST"],
        mongo_port=int(os.environ["MONGO_PORT"]),
        mongo_db=os.environ["MONGO_DB"],
        mongo_collection=os.environ["MONGO_COLLECTION"],
    )