"""The requests that ask a model for the record of one contract, and its repair."""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from string import Template
from typing import Any

from docintel.domain.record import ContractRecord

PROMPT_FOLDER = Path(__file__).parent

# Fixed, so that the same request gives as near the same answer as the model allows.
TEMPERATURE = 0


@dataclass(frozen=True)
class ModelSettings:
    """Which model answers, and the limits it answers within."""

    model: str
    # The longest answer allowed, in tokens. An answer cut off here is flagged.
    max_tokens: int
    # Thinking is turned off: with a schema the provider would not return it.
    reasoning_effort: str


def read_prompt(version: int) -> str:
    """Returns the instructions of one prompt version, with the record's schema in."""
    template = (PROMPT_FOLDER / f"prompt_v{version}.md").read_text(encoding="utf-8")
    schema = json.dumps(ContractRecord.model_json_schema(), indent=1)
    return Template(template).substitute(schema=schema)


def build_request(
    settings: ModelSettings, prompt_version: int, pages: tuple[str, ...]
) -> dict[str, Any]:
    """Builds the request body for one contract, read page by page."""
    return request_for(settings, prompt_version, "\n\n".join(pages))


def build_picture_request(
    settings: ModelSettings, prompt_version: int, pictures: list[str]
) -> dict[str, Any]:
    """Builds the request body for one contract sent as a picture of each page."""
    parts = []
    for picture in pictures:
        parts.append({"type": "image_url", "image_url": {"url": picture}})
    return request_for(settings, prompt_version, parts)


def request_for(
    settings: ModelSettings,
    prompt_version: int,
    contract: str | list[dict[str, Any]],
) -> dict[str, Any]:
    """Builds the request body for one contract, given as text or as pictures.

    The instructions come first and the contract last, so that the part every
    request shares is one prefix, which the provider can reuse.
    """
    return {
        "model": settings.model,
        "messages": [
            {"role": "system", "content": read_prompt(prompt_version)},
            {"role": "user", "content": contract},
        ],
        # The provider holds the output to this schema while it is written.
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "ContractRecord",
                "schema": ContractRecord.model_json_schema(),
            },
        },
        "temperature": TEMPERATURE,
        "max_tokens": settings.max_tokens,
        "reasoning_effort": settings.reasoning_effort,
    }


def build_repair_request(
    request: dict[str, Any], answer: str, prompt_version: int, errors: str
) -> dict[str, Any]:
    """Continues the conversation of a request: its answer, then the errors in it.

    The contract stays in the conversation, because a quote that is not in it
    cannot be corrected without it.
    """
    path = PROMPT_FOLDER / f"repair_v{prompt_version}.md"
    message = Template(path.read_text(encoding="utf-8")).substitute(errors=errors)
    messages = [
        *request["messages"],
        {"role": "assistant", "content": answer},
        {"role": "user", "content": message},
    ]
    return {**request, "messages": messages}


def request_sha256(request: dict[str, Any]) -> str:
    """Gives the request's hash, the key under which its answer is found again.

    The model, the prompt, the contract and every setting are in the request, so
    a change to any of them gives a new key and a new call.
    """
    # Keys sorted, so that the same request always gives the same text.
    text = json.dumps(request, sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()
