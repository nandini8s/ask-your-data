"""Check connectivity to the configured Gemini model endpoint.

Run from the repository root after configuring GEMINI_API_KEY in .env:
    python scripts/ping_api.py
"""

from pathlib import Path
import os
import sys
import time

import openai
from dotenv import load_dotenv
from openai import OpenAI

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

load_dotenv(PROJECT_ROOT / ".env")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    raise SystemExit("Set GEMINI_API_KEY in your .env file.")

client = OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=API_KEY,
    timeout=20.0,
    max_retries=0,
)

started = time.monotonic()
try:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": "Reply with OK."}],
    )
    elapsed = time.monotonic() - started
    print(f"Gemini API reachable ({MODEL}) in {elapsed:.1f}s.")
    print(response.choices[0].message.content or "(empty response)")
except openai.APITimeoutError:
    print(f"Gemini API request timed out after {time.monotonic() - started:.1f}s.")
    raise SystemExit(1)
except openai.APIError as error:
    print(
        f"Gemini API request failed: {type(error).__name__} "
        f"(HTTP {getattr(error, 'status_code', None)})."
    )
    raise SystemExit(1)
