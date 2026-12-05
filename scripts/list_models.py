"""List models exposed by the configured Gemini OpenAI-compatible endpoint.

Run from the repository root after configuring GEMINI_API_KEY in .env:
    python scripts/list_models.py
"""

from pathlib import Path
import sys

from dotenv import load_dotenv
from openai import OpenAI

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")

api_key = __import__("os").environ.get("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("Set GEMINI_API_KEY in your .env file.")

client = OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=api_key,
    timeout=20.0,
    max_retries=0,
)

for model in client.models.list():
    print(model.id)
