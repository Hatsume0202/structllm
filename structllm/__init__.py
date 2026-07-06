"""StructLLM - Structure your LLM outputs with schema validation, prompt generation, and output fixing."""

from structllm.schema import SchemaValidator, SchemaDefinition, ValidationResult
from structllm.prompt import PromptGenerator
from structllm.fixer import OutputFixer, JsonRepair
from structllm.utils import parse_json, format_validation_errors, deep_defaults, schema_to_type_hint
from structllm.validator import StructuredOutputValidator
from structllm.llm_client import LLMClient, OpenAIClient, MockLLMClient, LLMResult

__version__ = "0.1.0"
__all__ = [
    "SchemaValidator",
    "SchemaDefinition",
    "ValidationResult",
    "PromptGenerator",
    "OutputFixer",
    "JsonRepair",
    "LLMClient",
    "OpenAIClient",
    "MockLLMClient",
    "LLMResult",
    "StructuredOutputValidator",
    "parse_json",
    "format_validation_errors",
    "deep_defaults",
    "schema_to_type_hint",
]
