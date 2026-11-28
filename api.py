"""
AQUAGUARD X - Root FastAPI Application Entrypoint for Vercel
Exposes the FastAPI application instance `app` from backend.api.
Prevents Vercel from mistaking the Streamlit `app.py` as the FastAPI backend.
"""

import sys
from pathlib import Path

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Import the existing FastAPI instance
from backend.api import app

__all__ = ["app"]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
