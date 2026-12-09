"""
Lesson 12: Deployment.

This lesson wraps an agents directory in a FastAPI application.
The CLI helper creates the HTTP routes and optionally serves the ADK web UI.
"""

# Source: google.adk.cli.fast_api.
# This helper builds a FastAPI app that discovers and serves ADK agents.
from google.adk.cli.fast_api import get_fast_api_app


# Source: get_fast_api_app. It accepts agent-directory and server configuration.
app = get_fast_api_app(
    agents_dir=".",
    web=True,
    allow_origins=["http://localhost:8000"],
)


# __main__ is Python's module-name guard. The server starts only when this file is run directly.
if __name__ == "__main__":
    # Source: Uvicorn package. It serves ASGI applications such as FastAPI.
    import uvicorn

    # Source: uvicorn.run. This starts the HTTP server on localhost:8000.
    uvicorn.run(app, host="127.0.0.1", port=8000)
