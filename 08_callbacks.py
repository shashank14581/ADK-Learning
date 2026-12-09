"""
Lesson 8: Callbacks.

Callbacks intercept agent lifecycle points. A before callback can return Content
to stop normal execution, or None to allow it to continue.
"""

# Source: google.adk.agents.agent and google.adk.agents.context.
# Agent registers callbacks; Context exposes the active invocation/session.
from google.adk.agents import Agent, Context

# Source: google-genai. It defines the optional callback return message type.
from google.genai import types


# Source: this file. It runs before the agent through before_agent_callback.
def before_agent_callback(context: Context) -> types.Content | None:
    print("Before agent callback")
    print("Invocation ID:", context.invocation_id)
    print("Session ID:", context.session.id)
    return None


# Source: this file. It runs after the agent through after_agent_callback.
def after_agent_callback(context: Context) -> types.Content | None:
    print("After agent callback")
    return None


# Source: google.adk.agents.Agent. Callback names are passed to the constructor.
agent = Agent(
    name="callback_agent",
    model="gemini-2.5-flash",
    description="Demonstrates agent callbacks",
    instruction="Answer briefly.",
    before_agent_callback=before_agent_callback,
    after_agent_callback=after_agent_callback,
)

print("Before callback:", agent.before_agent_callback is not None)
print("After callback:", agent.after_agent_callback is not None)
