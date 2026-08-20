import os
from pathlib import Path

from dotenv import load_dotenv


# =========================================================
# Project paths
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

CHROMA_DIR = DATA_DIR / "chroma"


# =========================================================
# Environment variables
# =========================================================

ENV_FILE = BASE_DIR / ".env"

load_dotenv(
    ENV_FILE
)


# =========================================================
# Gemini
# =========================================================

GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY",
    "",
)


# =========================================================
# GitHub
# =========================================================

GITHUB_TOKEN = os.getenv(
    "GITHUB_TOKEN",
    "",
)