"""LLM client abstractions for StructLLM."""
from __future__ import annotations

import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class LLMResult:
    """Result from an LLM generation call."""
    text: str
    structured_data: Optional[Any] = None
    usage: Optional[Dict[str, int]] = None
    model: Optional[str] = None


class LLMClient(ABC):
    """Abstract base class for LLM clients."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        schema: Optional[Dict[str, Any]] = None,
    ) -> LLMResult:
        """Generate text from an LLM.

        Args:
            prompt: The prompt to send to the LLM.
            schema: Optional JSON Schema for structured output.

        Returns:
            An LLMResult with the generated text and optional structured data.
        """
        ...


class MockLLMClient(LLMClient):
    """Mock LLM client for testing purposes.

    Returns predefined responses or generates structured mock data
    based on the provided schema.
    """

    def __init__(
        self,
        responses: Optional[List[str]] = None,
        default_response: str = '{"message": "mock response"}',
    ):
        """Initialize with optional predefined responses.

        Args:
            responses: A list of predefined responses to cycle through.
            default_response: Default response when responses list is exhausted.
        """
        self.responses = responses or []
        self._call_count = 0
        self.default_response = default_response

    def generate(
        self,
        prompt: str,
        schema: Optional[Dict[str, Any]] = None,
    ) -> LLMResult:
        """Return a mock response.

        Args:
            prompt: The prompt (ignored in mock).
            schema: Optional schema for generating structured mock data.

        Returns:
            An LLMResult with mock data.
        """
        if self._call_count < len(self.responses):
            text = self.responses[self._call_count]
        else:
            text = self.default_response
        self._call_count += 1

        structured_data = None
        if schema:
            try:
                data = json.loads(text)
                from structllm.schema import SchemaValidator
                validator = SchemaValidator()
                result = validator.validate(data, schema)
                if result.is_valid:
                    structured_data = data
            except json.JSONDecodeError:
                pass

        return LLMResult(
            text=text,
            structured_data=structured_data,
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            model="mock-model",
        )

    @property
    def call_count(self) -> int:
        """Return the number of times generate has been called."""
        return self._call_count

    def add_response(self, response: str) -> None:
        """Add a response to the response list.

        Args:
            response: A response string to add.
        """
        self.responses.append(response)


class OpenAIClient(LLMClient):
    """LLM client that calls the OpenAI API.

    Requires the openai Python package: pip install openai
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4o",
        temperature: float = 0.1,
        max_tokens: Optional[int] = None,
    ):
        """Initialize the OpenAI client.

        Args:
            api_key: OpenAI API key. If None, reads from OPENAI_API_KEY env var.
            model: Model name to use.
            temperature: Sampling temperature (lower = more deterministic).
            max_tokens: Maximum tokens in the response.
        """
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = None

    def _get_client(self):
        """Lazy-initialize the OpenAI client."""
        if self._client is None:
            try:
                from openai import OpenAI
            except ImportError:
                raise ImportError(
                    "The openai package is required to use OpenAIClient. "
                    "Install it with: pip install openai"
                )
            self._client = OpenAI(api_key=self.api_key)
        return self._client

    def generate(
        self,
        prompt: str,
        schema: Optional[Dict[str, Any]] = None,
    ) -> LLMResult:
        """Generate text using the OpenAI API.

        Args:
            prompt: The prompt to send.
            schema: Optional JSON Schema. If provided, uses response_format.

        Returns:
            An LLMResult with the generated content.
        """
        client = self._get_client()

        kwargs: Dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": self.temperature,
        }

        if self.max_tokens is not None:
            kwargs["max_tokens"] = self.max_tokens

        if schema is not None:
            kwargs["response_format"] = {
                "type": "json_schema",
                "json_schema": {
                    "name": "structured_output",
                    "schema": schema,
                    "strict": True,
                },
            }

        response = client.chat.completions.create(**kwargs)
        message = response.choices[0].message

        text = message.content or ""
        structured_data = None
        if schema and text:
            try:
                structured_data = json.loads(text)
            except json.JSONDecodeError:
                pass

        usage_dict = None
        if response.usage:
            usage_dict = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            }

        return LLMResult(
            text=text,
            structured_data=structured_data,
            usage=usage_dict,
            model=self.model,
        )
