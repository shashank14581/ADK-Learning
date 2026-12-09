import logging
import re

from google.adk.agents import Context
from google.genai import types

from .tools import lookup_pypi_package


logger = logging.getLogger(__name__)


def before_agent_callback(context: Context) -> types.Content | None:
    context.state["active_invocation_id"] = context.invocation_id
    logger.info(
        "Agent started: name=%s invocation=%s session=%s",
        context.agent_name,
        context.invocation_id,
        context.session.id,
    )

    user_content = context.user_content
    user_text = " ".join(
        part.text for part in (user_content.parts if user_content else []) if part.text
    )
    normalized_text = user_text.casefold()
    capability_questions = (
        "what can you do",
        "what are your capabilities",
        "how can you help",
        "what do you do",
    )
    response_text = None
    if any(question in normalized_text for question in capability_questions):
        response_text = (
            "I can answer questions, analyze or summarize text you share, help "
            "draft and plan, remember preferences during this run, recall relevant "
            "details from earlier sessions, tell the time in UTC or an available "
            "timezone, and check current PyPI package metadata. I do not browse "
            "the general web."
        )
    else:
        package_match = re.search(
            r"\b([a-z0-9][a-z0-9._-]*)\s+(?:package\s+)?on\s+pypi\b",
            normalized_text,
        )
        if package_match:
            package_data = lookup_pypi_package(package_match.group(1))
            if "error" in package_data:
                response_text = package_data["error"]
            else:
                response_text = (
                    f"{package_data['name']} is a PyPI package: "
                    f"{package_data['summary']} Latest version: "
                    f"{package_data['version']}. Requires Python "
                    f"{package_data['requires_python']}. PyPI: "
                    f"{package_data['project_url']}"
                )
                if package_data.get("repository"):
                    response_text += f" Source repository: {package_data['repository']}"
                if package_data.get("homepage"):
                    response_text += f" Homepage: {package_data['homepage']}"

    if response_text is None:
        return None

    context.state["last_completed_invocation_id"] = context.invocation_id
    context.state["active_invocation_id"] = None
    return types.Content(role="model", parts=[types.Part(text=response_text)])


def after_agent_callback(context: Context) -> None:
    context.state["last_completed_invocation_id"] = context.invocation_id
    context.state["active_invocation_id"] = None
    logger.info(
        "Agent completed: name=%s invocation=%s",
        context.agent_name,
        context.invocation_id,
    )