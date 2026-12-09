"""
Lesson 4: Events.

ADK execution produces Event objects. Events carry model output, metadata,
state changes, and control actions for consumers such as clients or runners.
"""

# Source: google.adk.events.event and event_actions.
# Event is a response container; EventActions describes side effects of execution.
from google.adk.events import Event, EventActions

# Source: google-genai. It provides the Content and Part response message types.
from google.genai import types


# Source: google.genai.types. This creates the model-role response content.
response = types.Content(
    role="model",
    parts=[types.Part(text="This text arrived inside an event.")],
)

# Source: google.adk.events.Event. It joins response content with event metadata/actions.
event = Event(
    id="event_01",
    invocationId="invocation_01",
    author="my_agent",
    content=response,
    actions=EventActions(stateDelta={"last_topic": "events"}),
)

# Python built-in print function displays Event fields for teaching purposes.
print("Event:", event)
print("Author:", event.author)
print("Content:", event.content)
print("State delta:", event.actions.state_delta)

# Source: Python language feature. This loops through each Content part in the Event.
for part in event.content.parts:
    if part.text:
        print("Response text:", part.text)
