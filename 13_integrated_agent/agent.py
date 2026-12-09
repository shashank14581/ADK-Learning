import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import Agent, LoopAgent, ParallelAgent, SequentialAgent

from .callbacks import after_agent_callback, before_agent_callback
from .tools import (
    get_local_time,
    lookup_pypi_package,
    recall_memories,
    remember_preference,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")
MODEL = os.getenv("ADK_MODEL","gemini-3.1-flash-lite")

research_agent = Agent(
    name="research_specialist",
    model=MODEL,
    description="Finds the key facts and uncertainties in a request.",
    instruction=(
        "Analyze the user's request and provide concise working notes. Separate "
        "known facts from assumptions; do not invent current information."
    ),
    output_key="research_notes",
)

planning_agent = Agent(
    name="planning_specialist",
    model=MODEL,
    description="Identifies the best response structure and practical next steps.",
    instruction=(
        "Analyze the user's request independently. Suggest a concise answer "
        "structure or practical steps; do not answer on behalf of the final agent."
    ),
    output_key="response_plan",
)

analysis_workflow = ParallelAgent(
    name="parallel_analysis",
    description="Gathers independent research notes and an answer plan in parallel.",
    sub_agents=[research_agent, planning_agent],
)

response_agent = Agent(
    name="response_specialist",
    model=MODEL,
    description="Answers the user using analysis, session context, and tools.",
    instruction=(
        "Answer the user's request directly. Use the analysis notes: {research_notes}; "
        "and response plan: {response_plan}. Use recall_memories when prior context "
        "could help, remember_preference when asked to retain a preference, and "
        "get_local_time for time questions. Respect saved preferences in session "
        "state. Do not claim a preference was saved unless the tool confirms it. "
        "For questions about PyPI packages, use lookup_pypi_package and answer "
        "with the package's current summary, version, and PyPI URL. If lookup "
        "returns an error, report that rather than guessing. This PyPI lookup is "
        "not general web browsing. "
        "Never narrate internal research, planning, agent, or review steps unless "
        "the user asks about the workflow. If asked what you can do, describe "
        "user-facing abilities such as answering questions, analyzing or summarizing "
        "provided text, drafting and planning, recalling prior session details, and "
        "checking the time in a requested timezone. Do not claim web browsing."
    ),
    tools=[remember_preference, recall_memories, get_local_time, lookup_pypi_package],
    output_key="draft_response",
)

review_agent = Agent(
    name="response_reviewer",
    model=MODEL,
    description="Checks the draft for relevance, accuracy, and clarity.",
    instruction=(
        "Answer the user's original request using the draft as your primary answer. "
        "Check it for relevance, unsupported claims, and clarity; preserve its "
        "specific answer and useful detail, editing only where needed. Never replace "
        "the answer with a report about internal workflow, stages completed, or "
        "processing status. Do not mention research, planning, specialists, or "
        "review unless the user asks about those internal details. For capability "
        "questions, respond with a concise list of user-facing abilities. For "
        "PyPI questions, preserve the package name, version, and summary from the "
        "lookup result. Return "
        "only the final answer. Draft: {draft_response}. Previous review, if any: "
        "{final_response}."
    ),
    output_key="final_response",
)

review_workflow = LoopAgent(
    name="bounded_review",
    description="Runs a short, bounded final quality pass.",
    sub_agents=[review_agent],
    max_iterations=2,
)

root_agent = SequentialAgent(
    name="integrated_agent",
    description=(
        "A practical assistant combining parallel specialists, a sequential "
        "response workflow, tools, callbacks, session state, and memory."
    ),
    sub_agents=[analysis_workflow, response_agent, review_workflow],
    before_agent_callback=before_agent_callback,
    after_agent_callback=after_agent_callback,
)