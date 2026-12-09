"""
Lesson 10: Workflows.

Workflow agents control execution order. Sequential runs agents in order,
Parallel runs agents together, and Loop repeats sub-agents for a limit.

Note: In google-adk 2.16.0 these classes emit deprecation warnings.
"""

# Source: google.adk.agents.agent and google.adk.agents.
# Agent is a normal LLM agent; workflow classes coordinate child agents.
from google.adk.agents import Agent, SequentialAgent, ParallelAgent, LoopAgent


# Source: this file. Each following Agent is a child task in a workflow.
sequential_collect = Agent(
    name="sequential_collect",
    model="gemini-2.5-flash",
    instruction="Collect the user's requirements.",
)

sequential_plan = Agent(
    name="sequential_plan",
    model="gemini-2.5-flash",
    instruction="Create a concise plan.",
)

parallel_collect = Agent(
    name="parallel_collect",
    model="gemini-2.5-flash",
    instruction="Collect the user's requirements.",
)

parallel_plan = Agent(
    name="parallel_plan",
    model="gemini-2.5-flash",
    instruction="Create a concise plan.",
)

loop_plan = Agent(
    name="loop_plan",
    model="gemini-2.5-flash",
    instruction="Improve the plan until it is complete.",
)

# Source: google.adk.agents.SequentialAgent. Runs sub-agents one after another.
sequential = SequentialAgent(
    name="sequential_workflow",
    sub_agents=[sequential_collect, sequential_plan],
)

# Source: google.adk.agents.ParallelAgent. Starts independent sub-agents together.
parallel = ParallelAgent(
    name="parallel_workflow",
    sub_agents=[parallel_collect, parallel_plan],
)

# Source: google.adk.agents.LoopAgent. Repeats sub-agents up to max_iterations.
loop = LoopAgent(
    name="loop_workflow",
    sub_agents=[loop_plan],
    max_iterations=3,
)

print("Sequential:", sequential.name)
print("Parallel:", parallel.name)
print("Loop:", loop.name, "- max iterations:", loop.max_iterations)
