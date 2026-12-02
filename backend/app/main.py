"""FastAPI app: the only part of the system that talks to Claude.

Run locally (from backend/):
    .venv/bin/uvicorn app.main:app --reload
Then open http://localhost:8000/docs to try the API in the browser.
"""

import logging
import os

import anthropic
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .matcher import Intake, MatchError, run_match
from .resources import RESOURCES

logger = logging.getLogger(__name__)

app = FastAPI(title="Neighbor Navigator API")

# CORS: browsers block a page on localhost:5173 from calling localhost:8000
# unless the API says that origin is allowed.
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


def get_claude_client():
    """Separate function so tests can swap in a fake client."""
    return anthropic.Anthropic()


@app.get("/api/health")
def health():
    return {"status": "ok", "resources_loaded": len(RESOURCES)}


@app.post("/api/match")
def match(intake: Intake):
    """Match one client's need to vetted resources.

    Errors come back as {"detail": "<message safe to show the volunteer>"}.
    """
    try:
        return run_match(intake, client=get_claude_client())
    except MatchError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except anthropic.AuthenticationError:
        logger.error("Claude API key missing or invalid")
        raise HTTPException(status_code=500, detail="The server is not set up correctly. Please tell the site admin.")
    except anthropic.RateLimitError:
        raise HTTPException(status_code=503, detail="The AI service is busy. Please wait a minute and try again.")
    except (anthropic.APIConnectionError, anthropic.APITimeoutError):
        raise HTTPException(status_code=503, detail="Could not reach the AI service. Please try again.")
    except anthropic.APIStatusError as e:
        logger.error("Claude API error %s (request id %s)", e.status_code, getattr(e, "request_id", None))
        raise HTTPException(status_code=502, detail="The AI service had a problem. Please try again.")
    except anthropic.AnthropicError as e:
        # Includes "no API key found" before any request is sent.
        logger.error("Claude client error: %s", type(e).__name__)
        raise HTTPException(status_code=500, detail="The server is not set up correctly. Please tell the site admin.")
