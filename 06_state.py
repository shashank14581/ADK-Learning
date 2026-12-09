"""
Lesson 6: State.

Session state is short-lived key/value data shared across invocations.
It is passed to a run with state_delta and is persisted by the session service.
"""

# Source: Python standard library. Supports async runner and session operations.
import asyncio
import os

# Source: python-dotenv. Loads GOOGLE_API_KEY from a local .env file without hardcoding secrets.
from dotenv import load_dotenv

# Source: google.adk.agents.agent. Creates the state-using agent.
from google.adk.agents import Agent

# Source: google.adk.runners.runner. Executes the agent.
from google.adk.runners import Runner

# Source: google.adk.sessions.session_service. Creates and retrieves session state.
from google.adk.sessions import InMemorySessionService

# Source: google-genai. Creates an incoming user message.
from google.genai import types


# Load local configuration before constructing the model-backed agent.
load_dotenv()


# Source: this file. Demonstrates creating, updating, and reading session state.
async def main():
    # The Gemini API requires a key unless this project uses a configured Vertex AI environment.
    if not os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
        print("Cannot run the model-backed agent yet.")
        print("Set GOOGLE_API_KEY in your environment or in a local .env file.")
        print("Example .env entry: GOOGLE_API_KEY=your_api_key")
        return

    # Source: google.adk.sessions.InMemorySessionService constructor.
    session_service = InMemorySessionService()
    # Source: InMemorySessionService.create_session.
    # The state argument seeds the conversation with key/value values.
    session = await session_service.create_session(
        app_name="learning_app",
        user_id="user_01",
        session_id="state_session",
        state={"preferred_language": "English", "visit_count": 1},
    )

    agent = Agent(
        name="state_agent",
        model="gemini-3.6-flash",
        description="Demonstrates session state",
        instruction="Use session state if it is relevant to the user's request.",
    )

    runner = Runner(
        app_name="learning_app",
        agent=agent,
        session_service=session_service,
    )

    message = types.Content(
        role="user",
        parts=[types.Part(text="What do you know about my preferences?")],
    )

    async for event in runner.run_async(
        user_id="user_01",
        session_id=session.id,
        new_message=message,
        # Source: Runner.run_async.state_delta. This changes state for this invocation.
        state_delta={"visit_count": 2},
    ):
        # Event.content is google.genai.types.Content.
        # It contains response parts, and Part.text holds the readable model answer.
        if event.content:
            for part in event.content.parts:
                if part.text:
                    print("Agent response:", part.text)

    # Source: InMemorySessionService.get_session. Retrieves the persisted session.
    updated_session = await session_service.get_session(
        app_name="learning_app",
        user_id="user_01",
        session_id=session.id,
    )
    print("Session state:", updated_session.state)


asyncio.run(main())
