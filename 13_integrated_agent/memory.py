from collections.abc import Sequence
from typing import Any

from google.adk.memory import InMemoryMemoryService
from google.adk.memory.memory_entry import MemoryEntry


def create_memory_service() -> InMemoryMemoryService:
    """Create searchable process-local memory for the agent runtime."""
    return InMemoryMemoryService()


async def remember_session(memory_service: InMemoryMemoryService, session: Any) -> None:
    """Index user turns and final answers without retaining specialist notes."""
    visible_events = [
        event
        for event in session.events
        if event.author in {"user", "response_reviewer"}
    ]
    memory_session = session.model_copy(update={"events": visible_events})
    await memory_service.add_session_to_memory(memory_session)


def memory_texts(entries: Sequence[MemoryEntry]) -> list[str]:
    texts = []
    for entry in entries:
        text = " ".join(
            part.text
            for part in (entry.content.parts or [])
            if part.text and not part.thought
        ).strip()
        if text:
            texts.append(text)
    return texts