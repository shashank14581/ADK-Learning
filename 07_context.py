"""
Lesson 7: InvocationContext and ToolContext.

Context objects expose invocation and session data to callbacks and tools.
ToolContext is the tool-facing wrapper for state and event actions.
"""

# Source: google.adk.tools.tool_context.
# ToolContext is supplied to tools that need session or invocation information.
from google.adk.tools import ToolContext


# Source: this file. It demonstrates updating state through ToolContext.
def remember_city(city: str, tool_context: ToolContext) -> dict:
    """Store a city in session state and report the saved value."""
    # Source: ToolContext.state. This dictionary exposes mutable session state.
    tool_context.state["city"] = city
    return {"saved_city": tool_context.state["city"]}


print("ToolContext gives tools access to invocation state and event actions.")
print("Example function:", remember_city.__name__)
print("State parameter:", "tool_context" in remember_city.__annotations__)
