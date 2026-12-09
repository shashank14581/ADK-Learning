"""
Lesson 2: Session lifecycle.

A session represents a single conversation boundary for an app and user.
It is stored temporarily because InMemorySessionService keeps data in process memory.
"""

# Source: Python standard library. It provides support for async/await execution.
import asyncio

# Source: google.adk.sessions.session_service.
# InMemorySessionService implements session storage without an external database.
from google.adk.sessions import InMemorySessionService


# Source: this file. This is the lesson's async entry point.
async def main():

    # Constructor source: google-adk InMemorySessionService.
    # It creates a new temporary session service for this running process.
    session_service = InMemorySessionService()

    # Method source: InMemorySessionService.create_session.
    # It creates and stores a session, then returns the Session object.
    # await pauses this coroutine until the async operation has completed.
    session = await session_service.create_session(
        app_name="learning_app",  # Logical application name.
        user_id="user_01",  # Identifies the person or principal using the app.
        session_id="session_01"  # Identifies this particular conversation.
    )

    # Python built-in function: prints the Session object's details.
    print(session)


# Source: Python standard library asyncio.
# It starts the event loop and executes main() until it finishes.
asyncio.run(main())