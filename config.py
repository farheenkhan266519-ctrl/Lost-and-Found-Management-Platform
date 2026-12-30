"""Project settings. Usually only DB_SERVER needs to be changed."""
import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Copy this from the "Server name" box in SSMS.
# Examples:  r"localhost\SQLEXPRESS"   or   "localhost"
DB_SERVER = os.environ.get("DB_SERVER", r"localhost\SQLEXPRESS")
DB_NAME = os.environ.get("DB_NAME", "LostFoundDB")

# Leave these empty to use Windows Authentication.
# For SQL Server login, set them as environment variables, not in this file.
DB_USER = os.environ.get("DB_USER", "")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")

UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # images up to 5 MB
PAGE_SIZE = 9


def get_secret_key():
    """Create a random key once and reuse it, so users stay logged in."""
    key_file = BASE_DIR / "instance" / "secret_key.txt"
    if not key_file.exists():
        key_file.parent.mkdir(exist_ok=True)
        key_file.write_text(secrets.token_hex(32))
    return key_file.read_text().strip()
