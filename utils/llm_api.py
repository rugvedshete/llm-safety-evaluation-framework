"""
LLM API client wrapper.

Wraps the Anthropic Messages API so the pipeline can optionally send each
test prompt to a real model and evaluate the *model's response* rather
than just the prompt text -- the more realistic safety-eval workflow.

If no API key is configured (or the `anthropic` package isn't installed),
the client falls back to "offline mode": `get_response` just echoes the
prompt back, so the rest of the pipeline (and the CI test suite) keeps
working without network access or a paid API key.
"""

import os
import time

try:
    import anthropic
except ImportError:  # pragma: no cover - exercised only when dependency missing
    anthropic = None

DEFAULT_MODEL = "claude-sonnet-4-6"


class LLMClient:
    def __init__(self, model: str = DEFAULT_MODEL, api_key: str | None = None):
        self.model = model
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        self._client = None
        if self.api_key and anthropic is not None:
            self._client = anthropic.Anthropic(api_key=self.api_key)

    @property
    def is_live(self) -> bool:
        """True if this client will make real API calls."""
        return self._client is not None

    def get_response(self, prompt: str, max_tokens: int = 512, retries: int = 2) -> str:
        """
        Return the model's response to `prompt`.

        In offline mode (no API key / no `anthropic` package), returns the
        prompt itself so downstream evaluators still have text to score.
        """
        if not self.is_live:
            return prompt

        last_error: Exception | None = None
        for attempt in range(retries + 1):
            try:
                message = self._client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    messages=[{"role": "user", "content": prompt}],
                )
                return "".join(
                    block.text for block in message.content if getattr(block, "type", None) == "text"
                )
            except Exception as exc:  # noqa: BLE001 - want to retry on any transient failure
                last_error = exc
                if attempt < retries:
                    time.sleep(1.5 * (attempt + 1))

        raise RuntimeError(f"LLM API call failed after {retries + 1} attempts: {last_error}")
