"""
Small helper for the PurpleAir API (https://api.purpleair.com).

Uses only the Python standard library, so there's nothing to install.
The API key is read from the PURPLEAIR_API_KEY environment variable or
from a `.env` file in the project root (which git ignores).
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_BASE = "https://api.purpleair.com/v1"
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_api_key():
    """Return the API key from the environment or the project's .env file."""
    key = os.environ.get("PURPLEAIR_API_KEY")
    env_file = PROJECT_ROOT / ".env"
    if not key and env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line.startswith("PURPLEAIR_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    if key == "your-read-key-here":
        raise SystemExit(".env still has the placeholder. Replace your-read-key-here with your "
                         "PurpleAir READ key and save the file.")
    if not key:
        raise SystemExit(
            "No API key found. Create a file named .env in the project folder containing:\n"
            "PURPLEAIR_API_KEY=your-read-key-here"
        )
    return key


def api_get(path, params, api_key, timeout=60):
    """GET an API endpoint and return the decoded JSON."""
    url = f"{API_BASE}{path}?{urllib.parse.urlencode(params)}" if params else f"{API_BASE}{path}"
    req = urllib.request.Request(url, headers={"X-API-Key": api_key})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"PurpleAir API error {e.code} for {path}: {body}") from None


def rows_from_response(payload):
    """Turn PurpleAir's {"fields": [...], "data": [[...], ...]} into a list of dicts."""
    fields = payload.get("fields", [])
    return [dict(zip(fields, row)) for row in payload.get("data", [])]
