"""
Lesson 5: Tools.

A tool gives an agent a callable capability outside the language model.
This example wraps an ordinary Python function with ADK's FunctionTool class.
"""

# Source: google.adk.agents.agent. Defines the agent that can use the tool.
from google.adk.agents import Agent

# Source: google.adk.tools.function_tool. Wraps a Python callable for ADK.
from google.adk.tools import FunctionTool


# Source: this file. It is an ordinary Python function called by FunctionTool.
# ADK inspects its parameters and docstring to describe the tool to the model.
def get_weather(city: str) -> dict:
    """Return a simple weather report for a city."""
    return {
        "city": city,
        "temperature_celsius": 24,
        "condition": "sunny",
    }


# Source: google.adk.tools.FunctionTool. It converts get_weather into an ADK tool.
weather_tool = FunctionTool(get_weather)

# Source: google.adk.agents.Agent. The tools list makes weather_tool available.
agent = Agent(
    name="weather_agent",
    model="gemini-2.5-flash",
    description="Answers weather questions",
    instruction="Use the weather tool when the user asks about the weather.",
    tools=[weather_tool],
)

# Python built-in print function: verifies the wrapper and direct function behavior.
print("Agent:", agent.name)
print("Tool function:", weather_tool.func.__name__)
print("Tool result:", get_weather("Mumbai"))
