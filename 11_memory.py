"""
Lesson 11: Memory.

Memory provides searchable long-term information across sessions.
Session state is conversation-specific; memory is a searchable service that
can receive past session content and return relevant memories.
"""

# Source: Python standard library. Runs the memory operations asynchronously.
import asyncio

# Source: google.adk.memory.in_memory_memory_service.
# It stores and searches memory for the lifetime of this process.
from google.adk.memory import InMemoryMemoryService

# Source: google.adk.sessions.session_service.
# It creates the sample session whose content is sent to memory.
from google.adk.sessions import InMemorySessionService


# Source: this file. Demonstrates adding and searching a memory.
async def main():
    session_service = InMemorySessionService()
    memory_service = InMemoryMemoryService()

    session = await session_service.create_session(
        app_name="learning_app",
        user_id="user_01",
        session_id="memory_session",
        state={"favorite_topic": "AI agents"},
    )

    # Source: InMemoryMemoryService.add_session_to_memory.
    # It ingests the session so search_memory can later find it.
    await memory_service.add_session_to_memory(session)

    # Source: InMemoryMemoryService.search_memory.
    # It returns memories matching the query for this app and user.
    matches = await memory_service.search_memory(
        app_name="learning_app",
        user_id="user_01",
        query="favorite topic",
    )

    print("Session ID:", session.id)
    print("Memory matches:", matches)


asyncio.run(main())
