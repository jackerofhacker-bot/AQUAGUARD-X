"""
AQUAGUARD X - Vercel Serverless Function Entry Point
Exposes the FastAPI application to Vercel's Python runtime.
"""

import sys
from pathlib import Path

# Ensure workspace root is in Python sys.path so modules (backend, ai, sensors, utils) resolve
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Import the FastAPI application instance
from backend.api import app

# Vercel's Python builder automatically detects `app` as ASGI handler
