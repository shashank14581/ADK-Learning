from __future__ import annotations

import argparse
import asyncio
import logging
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from google.adk.cli.fast_api import BaseAgentLoader, get_fast_api_app
from google.adk.events import Event
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from pydantic import BaseModel, Field

from .agent import PROJECT_ROOT, root_agent
from .memory import create_memory_service, remember_session


APP_NAME = "integrated_agent"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    user_id: str = "default"
    session_id: str | None = None


class ChatResponse(BaseModel):
    response: str
    user_id: str
    session_id: str
    state: dict[str, Any]
    events: list[dict[str, Any]]


def summarize_event(event: Event) -> dict[str, Any]:
    text = " ".join(
        part.text
        for part in (event.content.parts if event.content else [])
        if part.text and not part.thought
    )
    return {
        "id": event.id,
        "author": event.author,
        "is_final": event.is_final_response(),
        "text": text,
        "state_delta": dict(event.actions.state_delta),
    }


class AgentRuntime:
    def __init__(self) -> None:
        self.session_service = InMemorySessionService()
        self.memory_service = create_memory_service()
        self.runner = Runner(
            app_name=APP_NAME,
            agent=root_agent,
            session_service=self.session_service,
            memory_service=self.memory_service,
        )

    async def run_turn(
        self,
        message: str,
        user_id: str = "default",
        session_id: str | None = None,
    ) -> ChatResponse:
        session_id = session_id or str(uuid4())
        session = await self.session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id,
        )
        if session is None:
            session = await self.session_service.create_session(
                app_name=APP_NAME,
                user_id=user_id,
                session_id=session_id,
                state={"turn_count": 0, "final_response": ""},
            )

        state_delta = {
            "turn_count": int(session.state.get("turn_count", 0)) + 1,
            "last_turn_at": datetime.now(timezone.utc).isoformat(),
            "final_response": "",
        }
        user_message = types.Content(
            role="user",
            parts=[types.Part(text=message)],
        )
        events: list[Event] = []
        async for event in self.runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_message,
            state_delta=state_delta,
        ):
            events.append(event)

        updated_session = await self.session_service.get_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id,
        )
        if updated_session is not None:
            await remember_session(self.memory_service, updated_session)

        response = ""
        if updated_session is not None:
            response = str(updated_session.state.get("final_response", "")).strip()
        if not response:
            final_events = [
                event
                for event in events
                if event.author == "response_reviewer" and event.is_final_response()
            ]
            if not final_events:
                final_events = [
                    event
                    for event in events
                    if event.author not in {"research_specialist", "planning_specialist"}
                    and event.is_final_response()
                ]
            response = "\n".join(
                text
                for event in final_events
                if (text := summarize_event(event)["text"])
            )

        return ChatResponse(
            response=response,
            user_id=user_id,
            session_id=session_id,
            state=dict(updated_session.state) if updated_session is not None else {},
            events=[summarize_event(event) for event in events],
        )


runtime = AgentRuntime()


class IntegratedAgentLoader(BaseAgentLoader):
    def list_agents(self) -> list[str]:
        return [APP_NAME]

    def load_agent(self, agent_name: str) -> Any:
        if agent_name != APP_NAME:
            raise ValueError(f"Unknown agent: {agent_name}")
        return root_agent


app = get_fast_api_app(
    agents_dir=str(PROJECT_ROOT),
    agent_loader=IntegratedAgentLoader(),
    web=True,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],
)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    return await runtime.run_turn(
        message=request.message,
        user_id=request.user_id,
        session_id=request.session_id,
    )


async def run_console(prompt: str | None = None) -> None:
    user_id = "console_user"
    session_id = str(uuid4())
    while True:
        if prompt is None:
            try:
                message = input()
            except EOFError:
                return
        else:
            message = prompt

        message = message.strip()
        if message.casefold() in {"exit", "quit"}:
            return
        if message:
            result = await runtime.run_turn(
                message=message,
                user_id=user_id,
                session_id=session_id,
            )
            if result.response:
                print(result.response)

        if prompt is not None:
            return


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the integrated agent in the terminal.")
    parser.add_argument("prompt", nargs="*", help="Optional one-shot prompt")
    parser.add_argument("--server", action="store_true", help="Start the ADK web UI and API")
    arguments = parser.parse_args()

    if arguments.server:
        import uvicorn

        uvicorn.run(app, host="127.0.0.1", port=8000)
    else:
        logging.getLogger().setLevel(logging.ERROR)
        prompt = " ".join(arguments.prompt) if arguments.prompt else None
        asyncio.run(run_console(prompt))