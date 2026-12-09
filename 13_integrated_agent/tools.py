import json
import re
from datetime import datetime, timezone as datetime_timezone
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from google.adk.tools import ToolContext

from .memory import memory_texts


def remember_preference(name: str, value: str, tool_context: ToolContext) -> dict[str, str]:
    """Save a user preference in this conversation's session state."""
    key = re.sub(r"[^a-z0-9_]+", "_", name.casefold()).strip("_")[:48]
    if not key:
        return {"error": "Provide a preference name containing letters or numbers."}

    state_key = f"preference_{key}"
    tool_context.state[state_key] = value
    return {"saved": state_key, "value": value}


def recall_memories(query: str, tool_context: ToolContext) -> dict[str, list[str]]:
    """Search this user's earlier sessions for relevant details."""
    result = tool_context.search_memory(query)
    return {"memories": memory_texts(result.memories)}


def get_local_time(timezone: str = "UTC") -> dict[str, str]:
    """Return the current time in UTC or an available IANA timezone."""
    try:
        zone = datetime_timezone.utc if timezone.upper() == "UTC" else ZoneInfo(timezone)
    except ZoneInfoNotFoundError:
        return {"error": f"Unknown or unavailable timezone: {timezone}"}
    return {"timezone": timezone, "current_time": datetime.now(zone).isoformat()}


def lookup_pypi_package(package_name: str) -> dict[str, str]:
    """Look up current package metadata from the official PyPI JSON API."""
    package_name = package_name.strip()
    if not package_name:
        return {"error": "Provide a PyPI package name."}

    request = Request(
        f"https://pypi.org/pypi/{quote(package_name, safe='')}/json",
        headers={"Accept": "application/json", "User-Agent": "ADK-Learning/1.0"},
    )
    try:
        with urlopen(request, timeout=8) as response:
            package_data = json.load(response)
    except HTTPError as error:
        if error.code == 404:
            return {"error": f"No package named {package_name!r} was found on PyPI."}
        return {"error": f"PyPI returned HTTP {error.code} for {package_name!r}."}
    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        return {"error": f"PyPI lookup failed: {error}"}

    info = package_data.get("info", {})
    project_urls = info.get("project_urls") or {}
    return {
        "name": info.get("name") or package_name,
        "version": info.get("version") or "unknown",
        "summary": info.get("summary") or "No summary provided.",
        "requires_python": info.get("requires_python") or "Not specified.",
        "project_url": info.get("project_url") or f"https://pypi.org/project/{quote(package_name, safe='')}/",
        "homepage": info.get("home_page") or project_urls.get("Homepage", ""),
        "repository": project_urls.get("Repository", ""),
        "issues": project_urls.get("Issues", ""),
    }