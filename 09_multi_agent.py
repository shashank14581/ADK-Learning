"""
Lesson 9: Multi-agent systems.

Sub-agents divide responsibilities, while a coordinator decides which agent
should handle or receive a task.
"""

# Source: google.adk.agents.agent. Agent instances can contain sub_agents.
from google.adk.agents import Agent


# Source: this file. It creates the specialist responsible for research.
research_agent = Agent(
    name="research_agent",
    model="gemini-2.5-flash",
    description="Researches facts and gathers relevant information",
    instruction="Provide concise factual research.",
)

# Source: this file. It creates the specialist responsible for writing.
writing_agent = Agent(
    name="writing_agent",
    model="gemini-2.5-flash",
    description="Writes polished answers",
    instruction="Turn research into a clear response.",
)

# Source: google.adk.agents.Agent with sub_agents. It creates the coordinator.
coordinator = Agent(
    name="coordinator",
    model="gemini-2.5-flash",
    description="Coordinates research and writing agents",
    instruction="Delegate appropriate work to the sub-agents.",
    sub_agents=[research_agent, writing_agent],
)

print("Coordinator:", coordinator.name)
print("Sub-agents:", [sub_agent.name for sub_agent in coordinator.sub_agents])
