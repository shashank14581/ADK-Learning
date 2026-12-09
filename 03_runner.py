"""
Lesson 3: Runner.

A Runner connects an agent, session service, and incoming message. It executes
one invocation and produces a stream of Event objects.
"""

# Source: Python standard library. It manages the async event loop.
import asyncio

# Source: google.adk.agents.agent. Creates the agent that will answer the message.
from google.adk.agents import Agent

# Source: google.adk.runners.runner. Executes the agent for a session.
from google.adk.runners import Runner

# Source: google.adk.sessions.session_service. Temporarily stores conversation sessions.
from google.adk.sessions import InMemorySessionService

# Source: google-genai. Creates message and message-part objects.
from google.genai import types


# Source: this file. It wires together the lesson's agent, session, runner, and message.
async def main():
    # Source: google.adk.agents.Agent, demonstrated in Lesson 1.
    agent = Agent(
        name="runner_demo",
        model="gemini-2.5-flash",
        description="Demonstrates running an agent with Runner",
        instruction="Reply with one short sentence.",
    )

    # Source: google.adk.sessions.InMemorySessionService.
    # It stores the session for this process only.
    session_service = InMemorySessionService()

    # Source: InMemorySessionService.create_session.
    session = await session_service.create_session(
        app_name="learning_app",
        user_id="user_01",
        session_id="runner_session",
    )

    # Source: google.adk.runners.Runner.
    # The runner owns execution but uses the session service for conversation state.
    runner = Runner(
        app_name="learning_app",
        agent=agent,
        session_service=session_service,
    )

    # Source: google.genai.types.Content and types.Part.
    # This packages the user's text in the format expected by the Runner.
    message = types.Content(
        role="user",
        parts=[types.Part(text="Explain what a runner does.")],
    )

    # Source: google.adk.runners.Runner.run_async.
    # It starts execution and yields an asynchronous stream of events.
    async for event in runner.run_async(
        user_id="user_01",
        session_id=session.id,
        new_message=message,
    ):
        # Python built-in print function: displays each generated Event.
        print(event)


# Source: Python standard library asyncio. Starts main() in an event loop.
asyncio.run(main())
