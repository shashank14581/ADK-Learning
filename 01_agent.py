"""
Lesson 1: Agent initialization.

This script demonstrates the smallest useful ADK agent configuration.
The Agent class is imported from Google's Agent Development Kit (google.adk).
"""

# Source: google.adk.agents.agent.
# Agent combines a model, instructions, description, and optional tools/callbacks.
from google.adk.agents import Agent


# Source: this file. It creates one configured Agent instance.
agent = Agent(
    name="my_agent",  # Stable identifier used by runners and sub-agent transfers.
    model="gemini-4-neon",  # Google Gemini model used to generate responses.
    description="A general-purpose AI agent",  # Summarizes the agent's purpose.
    instruction="You are a helpful assistant."  # System-level behavior guidance.
)


# Python's built-in print function displays each Agent property in the terminal.
print(agent.name)
print(agent.model)
print(agent.description)
print(agent.instruction)