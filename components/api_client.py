from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import httpx

API_BASE_URL = "http://127.0.0.1:8000"
AGENT_ANALYSIS_PATH = "/api/v1/nutrition/agent-analysis"
AGENT_ANALYSIS_STREAM_PATH = "/api/v1/nutrition/agent-analysis/stream"
REQUEST_TIMEOUT_SECONDS = 120.0


@dataclass(frozen=True)
class ApiResult:
    ok: bool
    status_code: int | None
    data: dict[str, Any] | None = None
    error: str | None = None


def agent_analysis_url(api_base_url: str = API_BASE_URL) -> str:
    return f"{api_base_url.rstrip().rstrip('/')}{AGENT_ANALYSIS_PATH}"


def agent_analysis_stream_url(api_base_url: str = API_BASE_URL) -> str:
    return f"{api_base_url.rstrip().rstrip('/')}{AGENT_ANALYSIS_STREAM_PATH}"


def post_agent_analysis(
    payload: dict[str, Any],
    *,
    api_base_url: str = API_BASE_URL,
    timeout_seconds: float = REQUEST_TIMEOUT_SECONDS,
) -> ApiResult:
    url = agent_analysis_url(api_base_url)
    try:
        with httpx.Client(timeout=timeout_seconds) as client:
            response = client.post(url, json=payload)
    except httpx.ConnectError:
        return ApiResult(
            ok=False,
            status_code=None,
            error=f"Could not reach the NutriOS API at {api_base_url}. Start it with: uvicorn nutrios.main:app --reload",
        )
    except httpx.TimeoutException:
        return ApiResult(
            ok=False,
            status_code=None,
            error="The request timed out. The AI crew may still be running; check the API logs and try again.",
        )
    except httpx.HTTPError as exc:
        return ApiResult(ok=False, status_code=None, error=f"HTTP error while calling the API: {exc}")

    try:
        body = response.json()
    except json.JSONDecodeError:
        return ApiResult(
            ok=False,
            status_code=response.status_code,
            error=f"API returned non-JSON response: {response.text[:500]}",
        )

    if response.status_code != 200:
        return ApiResult(
            ok=False,
            status_code=response.status_code,
            data=body if isinstance(body, dict) else None,
            error=f"API returned status {response.status_code}: {body!r}",
        )

    if not isinstance(body, dict):
        return ApiResult(ok=False, status_code=response.status_code, error="API returned an unexpected response shape.")

    return ApiResult(ok=True, status_code=response.status_code, data=body)


def stream_agent_analysis(
    payload: dict[str, Any],
    *,
    api_base_url: str = API_BASE_URL,
    timeout_seconds: float = REQUEST_TIMEOUT_SECONDS,
):
    url = agent_analysis_stream_url(api_base_url)
    with httpx.Client(timeout=timeout_seconds) as client:
        with client.stream("POST", url, json=payload, headers={"Accept": "text/event-stream"}) as response:
            response.raise_for_status()
            event_name = "message"
            data_lines: list[str] = []
            for line in response.iter_lines():
                if line == "":
                    if data_lines:
                        raw_data = "\n".join(data_lines)
                        try:
                            data = json.loads(raw_data)
                        except json.JSONDecodeError:
                            data = {"raw": raw_data}
                        yield {"event": event_name, "data": data}
                    event_name = "message"
                    data_lines = []
                    continue
                if line.startswith("event:"):
                    event_name = line.split(":", 1)[1].strip()
                elif line.startswith("data:"):
                    data_lines.append(line.split(":", 1)[1].strip())
