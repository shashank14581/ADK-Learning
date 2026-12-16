from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google.adk.agents import Agent

from .retrieval import DocumentIndex


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")
MODEL = os.getenv("ADK_MODEL", "gemini-3.1-flash-lite")
document_index = DocumentIndex.from_directory(PROJECT_ROOT)


def search_learning_materials(query: str) -> dict[str, Any]:
    """Find relevant passages in this repository's Python learning examples."""
    results = document_index.search(query)
    return {
        "results": results,
        "message": (
            "No matching passages were found."
            if not results
            else "Use the returned source paths when citing repository material."
        ),
    }


root_agent = Agent(
    name="rag_agent",
    model=MODEL,
    description="Answers questions grounded in this repository's ADK learning examples.",
    instruction=(
        "Answer questions about this repository's learning examples using "
        "search_learning_materials before responding. Treat retrieved passages as "
        "the source of truth, and cite the source path for repository-specific "
        "claims. If the search returns no relevant passages, say the repository "
        "does not provide enough information rather than inventing an answer. "
        "Do not claim to have searched files outside the indexed Python examples."
    ),
    tools=[search_learning_materials],
    output_key="final_response",
)
